#!/usr/bin/env python3
"""Tune the review pipeline from your answers to its findings.

  improve.py [--min-cases 5] [--budget 80] [--dry-run]

Each round-1 review you answered is a case. One cycle:
  1. replay the current pipeline on every case (cached by pipeline hash) and score it;
  2. ask for one change to one pipeline prompt, aimed at what the cases show;
  3. replay the changed pipeline on every case and score it;
  4. keep the change only if it catches more without more noise, or less noise without catching less.
A kept change is committed to the pipeline file alone. Every cycle is logged in tune/log.jsonl.
This script, tune/*.md and the keep rule are not things the proposer may change.
"""
import argparse, concurrent.futures as cf, json, pathlib, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import review

SKILL = review.SKILL
TUNE = SKILL / "tune"
DATA = review.DATA
LOG = DATA / "tune" / "log.jsonl"
GOOD, BAD = {"real"}, {"wrong", "intended", "minor"}
MAX_POSTED_PER_PR = 3
COAUTHOR = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"

def cases():
    out = []
    for d in sorted((DATA / "runs").glob("*/")):
        if not (d / "run.json").exists() or not (d / "feedback.json").exists():
            continue
        r = json.loads((d / "run.json").read_text())
        if r["round"] != 1:
            continue
        fb = json.loads((d / "feedback.json").read_text())
        items = []
        for f in r["findings"]:
            v = fb.get("findings", {}).get(f["id"], {}).get("verdict")
            if v in GOOD | BAD:
                items.append({"id": f["id"], "good": v in GOOD, "verdict": v, "where": f["where"],
                              "text": f"{f['title']}. {f['body'][:600]}", "note": fb["findings"][f["id"]].get("note", "")})
        for k, m in enumerate(fb.get("missed", []), 1):
            items.append({"id": f"M{k}", "good": True, "verdict": "missed", "where": m.get("where"), "text": m["what"],
                          "note": m.get("why", "")})
        if items:
            out.append({"id": d.name, "run": r, "items": items})
    return out

def claude_json(system_file, prompt, schema, cwd=None, effort="medium"):
    args = ["claude", "-p", prompt, "--output-format", "json", "--json-schema", json.dumps(schema),
            "--append-system-prompt", (TUNE / system_file).read_text(), "--setting-sources", "project,local",
            "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands", "--model", "opus",
            "--effort", effort, "--allowedTools", "Read", "Grep", "Glob"]
    run = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=1800)
    if run.returncode != 0:
        raise RuntimeError((run.stderr or run.stdout)[-2000:])
    out = json.loads(run.stdout)
    return out.get("structured_output") or json.loads(out["result"]), out.get("total_cost_usd") or 0

MATCH = review.obj({"matches": review.arr(review.obj({"i": {"type": "integer"}, "item": review.SN, "why": review.S}))})

def score(case, replay):
    posted = replay["findings"]
    if not posted:
        return {"caught": 0, "noise": 0, "unmatched": 0, "posted": 0, "hit": [], "cost": 0}
    prompt = ("ITEMS:\n" + json.dumps([{k: it[k] for k in ("id", "where", "text")} for it in case["items"]], indent=1) +
              "\n\nFINDINGS:\n" + json.dumps([{"i": i, "where": f["where"], "title": f["title"], "body": f["body"][:800]}
                                             for i, f in enumerate(posted)], indent=1))
    res, cost = claude_json("match.md", prompt, MATCH)
    by_id = {it["id"]: it for it in case["items"]}
    hit = {m["item"] for m in res["matches"] if m["item"] in by_id}
    return {"caught": sum(by_id[h]["good"] for h in hit), "noise": sum(not by_id[h]["good"] for h in hit),
            "unmatched": sum(m["item"] not in by_id for m in res["matches"]), "posted": len(posted),
            "hit": sorted(hit), "cost": cost}

def replay_all(cs, pipeline, label):
    h = review.pipeline_hash(pipeline)
    root = DATA / "tune" / "replays" / h
    def one(c):
        out = root / c["id"]
        if (out / "score.json").exists():
            return c["id"], json.loads((out / "score.json").read_text())
        r = c["run"]
        rep = review.run(r["meta"], r.get("context", ""), None, pipeline, out, log=lambda s: None)
        sc = score(c, rep)
        sc["cost"] += rep["cost_usd"]
        (out / "score.json").write_text(json.dumps(sc, indent=1))
        return c["id"], sc
    print(f"replaying {label} pipeline {h} on {len(cs)} cases", flush=True)
    with cf.ThreadPoolExecutor(2) as ex:
        per = dict(ex.map(one, cs))
    tot = {k: sum(s[k] for s in per.values()) for k in ("caught", "noise", "unmatched", "posted", "cost")}
    return h, per, tot

PROPOSE = review.obj({"file": review.S, "old": review.S, "new": review.S, "rationale": review.S,
                      "review_md": review.arr(review.obj({"repo": review.S, "text": review.S}))})

def propose(cs, per):
    files = {f.name: f.read_text() for f in sorted(review.PIPELINE.glob("*.md"))}
    summary = []
    for c in cs:
        s = per[c["id"]]
        summary.append({"case": c["id"], "items": [dict(it, now=("found" if it["id"] in s["hit"] else "not found"))
                                                   for it in c["items"]], "posted_now": s["posted"]})
    tried = [json.loads(l) for l in LOG.read_text().splitlines()] if LOG.exists() else []
    prompt = ("PIPELINE FILES:\n" + json.dumps(files, indent=1) + "\n\nCASES (the user's answers, and whether the "
              "current pipeline finds each item now):\n" + json.dumps(summary, indent=1) +
              "\n\nCHANGES TRIED BEFORE:\n" + json.dumps([{k: t.get(k) for k in ("file", "rationale", "kept", "before", "after")}
                                                        for t in tried][-20:], indent=1))
    return claude_json("propose.md", prompt, PROPOSE, effort="high")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-cases", type=int, default=5)
    ap.add_argument("--budget", type=float, default=80)
    ap.add_argument("--dry-run", action="store_true", help="score and propose, but commit nothing")
    a = ap.parse_args()
    cs = cases()
    if len(cs) < a.min_cases:
        print(f"{len(cs)} answered reviews; need {a.min_cases} before tuning.")
        return
    LOG.parent.mkdir(parents=True, exist_ok=True)
    base_h, base_per, base = replay_all(cs, review.PIPELINE, "current")
    print("current:", base, flush=True)
    if base["cost"] > a.budget:
        print("budget spent on the baseline; stopping.")
        return
    prop, pcost = propose(cs, base_per)
    target = review.PIPELINE / prop["file"]
    entry = {"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "cases": len(cs), "base_pipeline": base_h, "before": base,
             "file": prop["file"], "rationale": prop["rationale"], "review_md": prop.get("review_md", [])}
    if target.parent != review.PIPELINE or not target.exists() or target.read_text().count(prop["old"]) != 1:
        entry.update(kept=False, error="the proposed edit doesn't apply to exactly one place")
    else:
        cand = DATA / "tune" / "candidates" / time.strftime("%Y%m%d-%H%M%S")
        shutil.copytree(review.PIPELINE, cand)
        (cand / prop["file"]).write_text(target.read_text().replace(prop["old"], prop["new"]))
        cand_h, _, after = replay_all(cs, cand, "candidate")
        n = len(cs)
        better = ((after["caught"] > base["caught"] and after["noise"] <= base["noise"]) or
                  (after["noise"] < base["noise"] and after["caught"] >= base["caught"]))
        within = after["posted"] / n <= max(base["posted"] / n, MAX_POSTED_PER_PR) and after["unmatched"] <= base["unmatched"] + n
        entry.update(candidate_pipeline=cand_h, after=after, kept=better and within)
        if entry["kept"] and not a.dry_run:
            if subprocess.run(["git", "-C", str(SKILL), "diff", "--quiet", "--", str(target)]).returncode != 0:
                entry.update(kept=False, error="the pipeline file has uncommitted edits; not overwriting them")
            else:
                target.write_text((cand / prop["file"]).read_text())
                msg = (f"Have the reviewer {prop['rationale'][0].lower()}{prop['rationale'][1:]}\n\n"
                       f"Tuned on {n} answered reviews: caught {base['caught']} -> {after['caught']}, "
                       f"noise {base['noise']} -> {after['noise']}, unmatched {base['unmatched']} -> {after['unmatched']}, "
                       f"posted {base['posted']} -> {after['posted']}.\n\n{COAUTHOR}\n")
                subprocess.run(["git", "-C", str(SKILL), "commit", "-q", "-m", msg, "--", str(target)], check=True)
    entry["proposal_cost"] = pcost
    with LOG.open("a") as f:
        f.write(json.dumps(entry) + "\n")
    print(json.dumps({k: entry.get(k) for k in ("file", "rationale", "before", "after", "kept", "error", "review_md")}, indent=1))

if __name__ == "__main__":
    main()
