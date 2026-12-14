#!/usr/bin/env python3
"""Review one PR: understand, four finders, three voting verifiers, a gate.

  review.py --repo mf-experiments-backend --pr 1601 [--owner marketfeed] [--sha SHA]
            [--context FILE] [--prior RUN_DIR] [--pipeline DIR] [--out DIR]

Writes run.json and report.md to a new run dir and prints its path last.
"""
import argparse, concurrent.futures as cf, glob, hashlib, json, os, pathlib, subprocess, sys, time

SKILL = pathlib.Path(__file__).resolve().parent.parent
PIPELINE = SKILL / "pipeline"
DATA = pathlib.Path(os.environ.get("REVIEW_DATA", pathlib.Path.home() / ".local/share/loadout-review"))
REPOS_DIR = pathlib.Path(os.environ.get("REVIEW_REPOS_DIR", pathlib.Path.home() / "dev/work"))
RELATED = ["mf-experiments-backend", "bt-context-graph", "marketfeed-app", "mobile-webview-support"]
FINDERS = ["live", "goal", "consumers", "shape"]
VOTES = 3
READ_ONLY = ["Read", "Grep", "Glob", "Bash(git diff:*)", "Bash(git show:*)", "Bash(git log:*)",
             "Bash(git blame:*)", "Bash(rg:*)", "Bash(ls:*)", "Bash(wc:*)"]

def obj(props, required=None):
    return {"type": "object", "properties": props, "required": required or list(props)}
S, SN = {"type": "string"}, {"type": ["string", "null"]}
def arr(item): return {"type": "array", "items": item}

UNDERSTAND = obj({"problem": S, "why_chain": arr(S), "premise": S, "invariants": arr(S),
                  "live_conditions": arr(S), "approach": S})
CANDIDATES = obj({"candidates": arr(obj({"where": SN, "title": S, "claim": S, "trace": S}))})
VERIFY = obj({"results": arr(obj({"i": {"type": "integer"},
              "status": {"enum": ["confirmed", "refuted", "unreachable", "pre-existing", "unclear"]},
              "evidence": S})),
              "prior": arr(obj({"id": S, "still_present": {"type": "boolean"}, "evidence": S}))})
GATE = obj({"findings": arr(obj({"severity": {"enum": ["important", "pre-existing"]}, "where": SN,
              "title": S, "body": S, "from": arr({"type": "integer"})})),
            "decisions": arr(obj({"i": {"type": "integer"}, "keep": {"type": "boolean"}, "reason": S}))})

def sh(*args, cwd=None, check=True):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"{' '.join(map(str, args))}: {r.stderr.strip()[-1500:]}")
    return r.stdout.strip()

def mf_principles():
    found = sorted(glob.glob(str(pathlib.Path.home() / ".claude/plugins/cache/*/mf-principles/*/")))
    return found[-1] if found else None

def pipeline_hash(pipeline):
    h = hashlib.sha1()
    for f in sorted(pathlib.Path(pipeline).glob("*.md")):
        h.update(f.name.encode()); h.update(f.read_bytes())
    return h.hexdigest()[:10]

def claude(stage, prompt, cwd, schema, pipeline, extra_dirs=(), skills=False):
    system = (pathlib.Path(pipeline) / "common.md").read_text() + "\n" + (pathlib.Path(pipeline) / f"{stage}.md").read_text()
    args = ["claude", "-p", prompt, "--output-format", "json", "--json-schema", json.dumps(schema),
            "--append-system-prompt", system, "--setting-sources", "project,local", "--strict-mcp-config",
            "--no-session-persistence", "--model", "opus", "--effort", "high", "--max-budget-usd", "8",
            "--allowedTools", *READ_ONLY]
    if not skills:
        args.append("--disable-slash-commands")
    plugin = mf_principles()
    if plugin:
        args += ["--plugin-dir", plugin]
    for d in extra_dirs:
        args += ["--add-dir", str(d)]
    run = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=3600)
    if run.returncode != 0:
        raise RuntimeError(f"{stage}: {(run.stderr or run.stdout)[-2000:]}")
    out = json.loads(run.stdout)
    result = out.get("structured_output") or json.loads(out["result"])
    return result, {"stage": stage, "cost_usd": out.get("total_cost_usd") or 0, "turns": out.get("num_turns"),
                    "ms": out.get("duration_ms")}

def worktree(clone, sha):
    path = DATA / "worktrees" / f"{clone.name}-{sha[:12]}"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        sh("git", "-C", str(clone), "worktree", "add", "--detach", str(path), sha)
    return path

def pr_meta(owner, repo, pr, sha=None):
    """PR facts from GitHub, with the head and merge base present in the local clone."""
    clone = REPOS_DIR / repo
    if not (clone / ".git").exists():
        raise SystemExit(f"No clone of {repo} at {clone}. Set REVIEW_REPOS_DIR.")
    m = json.loads(sh("gh", "pr", "view", str(pr), "-R", f"{owner}/{repo}", "--json",
                      "title,body,baseRefName,headRefOid,commits,url,author"))
    head = sha or m["headRefOid"]
    sh("git", "-C", str(clone), "fetch", "-q", "origin", m["baseRefName"], f"pull/{pr}/head")
    if subprocess.run(["git", "-C", str(clone), "cat-file", "-e", f"{head}^{{commit}}"]).returncode != 0:
        raise SystemExit(f"{head} is not in {clone} (force-pushed away?).")
    base = sh("git", "-C", str(clone), "merge-base", f"origin/{m['baseRefName']}", head)
    commits = [c for c in m["commits"]]
    return {"owner": owner, "repo": repo, "pr": pr, "url": m["url"], "title": m["title"], "body": m["body"] or "",
            "author": (m.get("author") or {}).get("login"), "head": head, "base": base,
            "commits": [f"{c['oid'][:10]} {c['messageHeadline']}" for c in commits]}

def related_dirs(repo):
    return [REPOS_DIR / r for r in RELATED if r != repo and (REPOS_DIR / r).exists()]

def context_block(meta, context, related, with_body=True):
    parts = [f"Pull request {meta['owner']}/{meta['repo']}#{meta['pr']}: {meta['title']}",
             f"HEAD is {meta['head']}. BASE is {meta['base']}."]
    if with_body and meta["body"].strip():
        parts.append("Description:\n" + meta["body"].strip())
    parts.append("Commits:\n" + "\n".join(f"- {c}" for c in meta["commits"]))
    if context.strip():
        parts.append("CONTEXT:\n" + context.strip())
    if related:
        parts.append("RELATED repos (read-only, as cloned locally; they may lag their main branch):\n" +
                     "\n".join(f"- {d}" for d in related))
    return "\n\n".join(parts)

def prior_block(prior):
    if not prior:
        return ""
    fb = prior.get("feedback", {}).get("findings", {})
    lines = [f"PRIOR review (round {prior['round']}, at {prior['meta']['head']}). The new range is "
             f"{prior['meta']['head']}..HEAD; if git can't connect them, review the whole PR."]
    for f in prior["findings"]:
        ans = fb.get(f["id"], {})
        note = f" The user answered: {ans.get('verdict')}{' - ' + ans['note'] if ans.get('note') else ''}." if ans else ""
        lines.append(f"- {f['id']} [{f['severity']}] {f['where']}: {f['title']}.{note}")
    return "\n".join(lines)

def run(meta, context="", prior=None, pipeline=PIPELINE, out=None, log=print):
    t0 = time.time()
    clone = REPOS_DIR / meta["repo"]
    head_wt, base_wt = worktree(clone, meta["head"]), worktree(clone, meta["base"])
    related = related_dirs(meta["repo"])
    costs = []
    rnd = (prior["round"] + 1) if prior else 1
    pblock = prior_block(prior)

    log("understand")
    u, c = claude("understand", context_block(meta, context, related, with_body=False), base_wt, UNDERSTAND,
                  pipeline, related, skills=True)
    costs.append(c)
    shared = context_block(meta, context, related) + "\n\nUNDERSTANDING:\n" + json.dumps(u, indent=1)
    if pblock:
        shared += "\n\n" + pblock

    log("finders")
    with cf.ThreadPoolExecutor(len(FINDERS)) as ex:
        futs = {ex.submit(claude, f"find-{f}", shared, head_wt, CANDIDATES, pipeline, related): f for f in FINDERS}
        found = {futs[x]: x.result() for x in cf.as_completed(futs)}
    candidates = []
    for f in FINDERS:
        res, c = found[f]
        costs.append(c)
        candidates += [dict(x, lens=f) for x in res["candidates"]]
    for i, x in enumerate(candidates):
        x["i"] = i

    confirmed, pre, votes, prior_status = [], [], {}, {}
    if candidates or prior:
        log(f"verify {len(candidates)} candidates x{VOTES}")
        vprompt = shared + "\n\nCANDIDATES:\n" + json.dumps(candidates, indent=1)
        with cf.ThreadPoolExecutor(VOTES) as ex:
            vres = list(ex.map(lambda _: claude("verify", vprompt, head_wt, VERIFY, pipeline, related), range(VOTES)))
        for res, c in vres:
            costs.append(c)
            for r in res["results"]:
                votes.setdefault(r["i"], []).append(r)
            for p in res.get("prior", []):
                prior_status.setdefault(p["id"], []).append(p)
        for x in candidates:
            vs = votes.get(x["i"], [])
            n = lambda s: sum(v["status"] == s for v in vs)
            x["votes"] = [v["status"] for v in vs]
            x["evidence"] = [v["evidence"] for v in vs]
            if n("confirmed") * 2 > VOTES:
                confirmed.append(x)
            elif n("pre-existing") * 2 > VOTES or (n("pre-existing") + n("confirmed")) * 2 > VOTES and n("pre-existing"):
                pre.append(x)

    findings, decisions = [], []
    if confirmed or pre:
        log(f"gate {len(confirmed)} confirmed, {len(pre)} pre-existing")
        gprompt = (shared + "\n\nCONFIRMED:\n" + json.dumps(confirmed, indent=1) +
                   "\n\nPRE-EXISTING:\n" + json.dumps(pre, indent=1))
        g, c = claude("gate", gprompt, head_wt, GATE, pipeline, related)
        costs.append(c)
        findings, decisions = g["findings"], g["decisions"]
    findings.sort(key=lambda f: f["severity"] != "important")
    for k, f in enumerate(findings, 1):
        f["id"] = f"F{k}"

    prior_out = []
    for f in (prior or {}).get("findings", []):
        vs = prior_status.get(f["id"], [])
        still = sum(v["still_present"] for v in vs) * 2 > len(vs) if vs else None
        prior_out.append({"id": f["id"], "title": f["title"], "still_present": still,
                          "evidence": [v["evidence"] for v in vs]})

    result = {"meta": meta, "context": context, "round": rnd, "pipeline": pipeline_hash(pipeline),
              "prior_run": prior.get("dir") if prior else None, "understanding": u, "candidates": candidates,
              "decisions": decisions, "findings": findings, "prior_findings": prior_out,
              "cost_usd": round(sum(c["cost_usd"] for c in costs), 2), "minutes": round((time.time() - t0) / 60, 1),
              "stages": costs, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if out:
        out = pathlib.Path(out)
        out.mkdir(parents=True, exist_ok=True)
        result["dir"] = str(out)
        (out / "run.json").write_text(json.dumps(result, indent=1))
        (out / "report.md").write_text(report(result))
    return result

def report(r):
    m = r["meta"]
    imp = [f for f in r["findings"] if f["severity"] == "important"]
    pre = [f for f in r["findings"] if f["severity"] == "pre-existing"]
    lines = [f"# {m['repo']}#{m['pr']} at {m['head'][:8]} (round {r['round']})", ""]
    lines.append(f"**{len(imp)} to fix.**" if imp else "**Nothing to fix.**")
    lines.append("")
    for f in imp:
        lines += [f"**{f['id']}. {f['title']}** ({f['where'] or 'no single line'})", "", f["body"], ""]
    if pre:
        lines += ["Already there before this PR, worth knowing:"]
        lines += [f"- {f['id']}. {f['title']} ({f['where'] or 'no single line'})" for f in pre]
        lines.append("")
    if r["prior_findings"]:
        lines.append("Earlier findings:")
        for p in r["prior_findings"]:
            state = {True: "still open", False: "fixed", None: "not checked"}[p["still_present"]]
            lines.append(f"- {p['id']} {p['title']}: {state}")
        lines.append("")
    if r["round"] >= 4 and imp:
        lines += ["This is round 4 or later and problems remain. Step back: is the approach the problem?", ""]
    dropped = len(r["candidates"]) - len([d for d in r["decisions"] if d["keep"]])
    lines.append(f"_{len(r['candidates'])} candidates, {dropped} dropped by the verifiers or the gate. "
                 f"${r['cost_usd']}, {r['minutes']} min, pipeline {r['pipeline']}._")
    return "\n".join(lines) + "\n"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", default="marketfeed")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--pr", type=int, required=True)
    ap.add_argument("--sha")
    ap.add_argument("--context", help="file with the card or other context")
    ap.add_argument("--prior", help="run dir of the previous review of this PR")
    ap.add_argument("--pipeline", default=str(PIPELINE))
    ap.add_argument("--out")
    a = ap.parse_args()
    meta = pr_meta(a.owner, a.repo, a.pr, a.sha)
    prior = json.loads((pathlib.Path(a.prior) / "run.json").read_text()) if a.prior else None
    if prior and (pathlib.Path(a.prior) / "feedback.json").exists():
        prior["feedback"] = json.loads((pathlib.Path(a.prior) / "feedback.json").read_text())
    context = pathlib.Path(a.context).read_text() if a.context else ""
    out = a.out or DATA / "runs" / f"{a.repo}-{a.pr}-{meta['head'][:8]}-{time.strftime('%Y%m%d-%H%M%S')}"
    run(meta, context, prior, a.pipeline, out, log=lambda s: print(s, flush=True))
    print(out)

if __name__ == "__main__":
    main()
