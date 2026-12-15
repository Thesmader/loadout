---
name: review
description: "Apply when reviewing a PR, a branch, a plan or a doc, or someone's fix."
disable-model-invocation: true
---

# Review

Review a PR, a branch, a plan or a doc so the user can act on it in one read. Do the reading, checking and judging yourself, and bring the user only what needs a person. Nothing goes on the PR or the card until the user says so.

## 1. Gather

- The PR description, the commits, the card and everything they link: the incident, the alert, earlier PRs and the questions those left open.
- The repo's `REVIEW.md`, and the `AGENTS.md` (or `CLAUDE.md`) at the root and above each changed file.
- The diff and the code around it. Note the head commit you review.
- On a re-review: what changed since the last review, what the author replied, and which findings the user dropped and why. Don't raise a dropped finding again unless the new code changes it.

## 2. Brief

- **Why:** the problem in a few lines. For an incident or an alert, the real numbers.
- **What changes:** behaviour, not files. What happens now, when and for whom. Name the triggers, thresholds, limits, defaults and flags. Define the PR's own terms in plain words, and say when a term doesn't mean what it says.
- **Decided elsewhere:** a design the PR relies on that another PR, card or doc decided. Say where it lives and the reason on record, or that there is none.
- **In production:** what must hold for it to work: config and secrets, deploy order, switches, old app builds, data already stored, vendor behaviour, volume.
- **Tested:** what tests and CI check, and what nothing checks.

## 3. Premise

Does the change solve the problem it names? Say plainly if the answer is no, or only in part.

- **A fix:** work out the chain of causes (fix-the-cause), then replay the problem with the change applied. If the cause is somewhere else, such as another repo, say where.
- **A feature:** walk its main scenario through the new code from start to end.
- **Either:** anything it changes that nobody asked for, above all what a customer sees. That is a question for the user, not a finding.

## 4. Look, in fresh agents

Start one agent per lens at the same time. Give each the diff, the checkout at the head, the brief, the premise and the repo's rules, but not this conversation, so it reads the code with fresh eyes. Each returns at most 8 candidates, the strongest first, each with `file:line` and the trace that shows it.

- **Correctness, always.** Does the change reach its goal everywhere it has to: every caller, every path, every copy of the cause, other repos? How does it fail once live: deploy order, partial deploys, old clients, switches on and off, retries, concurrency, timeouts, errors that are only logged, data in the old shape, writes left half-applied? Who relies on what changed, and do they still get what they expect?
- **Design, always.** The design rule, including its blockers.
- **Security, when the change touches the surface listed in `security.md`.** Otherwise say in one line what you looked at.

Every lens:
- Prefer no finding to a weak one. A finding touches the changed lines, or is a place the PR's goal has to reach and doesn't.
- Don't report what the PR breaks on purpose when its scope is contained, unless the author seems unaware of the impact.
- Finish the research: if the answer is in code you can read (another repo, a library, a caller), read it.
- Read the bots' and other reviewers' comments only after the lenses finish, then check theirs like your own.

## 5. Check, in one fresh agent

Give one fresh agent every candidate's claim and location, without the reasoning behind it. For each, it settles:

- Does it hold? A code comment, card line or PR note the claim rests on is a claim too: check it.
- Can today's code, config or traffic reach it?
- Was it there before the PR, and does the PR make it worse?
- How sure: (1) said so, (2) pointed at the line, (3) showed the bad case can or can't happen, (4) ran it, (5) reproduced it in the app. Find the one fact the claim rests on and take it as far down this list as is cheap.

Drop what doesn't hold or can't be reached.

## 6. Rate, and pick what needs the user

Merge findings with the same root. Rate each:
- **must-flag:** a defect someone would feel (customers, money, data, security, operations), the PR not reaching its goal, or a design blocker. On a cleanup or removal PR, code whose only users it deleted is a must-flag: list it all from a search at the head. What a sibling repo keeps goes on the card as an ask for the cleanup's owner;
- **design note:** a concretely simpler shape that isn't a blocker;
- **found while reviewing:** it was there before the PR, and it would be must-flag.

Drop the rest: nits, style, naming, comments, anything lint or CI catches, cases nothing reaches today, and anything that can't change the code, a rating or whether it can merge. Don't inflate a rating; if you're unsure of one, say so. For each finding, ask why the mistake was possible, prefer the fix that removes the whole class, and name the other places it fixes.

**Needs the user**, and goes first:
- the premise fails, or the fix patches a symptom;
- product behaviour nobody has decided;
- a must-flag about money, what a customer sees, data removal, PII, security, migrations or deploys;
- a must-flag the check couldn't settle;
- a new table, service or pattern.

## 7. Report

One message, in this order:
1. In a line: what must be fixed before merge, or that nothing must.
2. What needs you: each item with the question, your own answer and why.
3. The brief and the premise.
4. Findings, numbered, most important first: what is wrong and where; who feels it and how often; the evidence and how sure (1–5); the fix; the rating. Say how many candidates were dropped.
5. Checks worth running: what each would settle, what it costs, and which answer would change what. Look for the answer in this session and on the card first. Run one when the user says yes.

If more than 7 findings survive the check, that is a sign in itself: the PR may be too big or its approach wrong. Don't trim them. Before the report, tell the user how many there are and what they have in common, and ask how to go on.

The user answers by number (ok, drop, or a question). For a question, trace the flow, answer it, and rate the finding again.

## 8. Post

When the user says to post, check the PR's head is still the commit you reviewed; if it moved, read the new commits first. Write a comment for each finding they kept: what is wrong, the proof, and what to do, following https://github.com/t3dotgg/tstack/blob/main/skills/leaving-pr-comments/SKILL.md. Then post. Show the text first only if the user asks. Approve or request changes only when the user says so: a clean review doesn't mean approve.

## Plans and docs

- **A plan:** the brief is the problem and the proposal. The premise: does it fix the cause, or reach the goal? Then look at what it leaves out, product calls nobody has made (questions, not findings), the rollout and how to undo it, a simpler shape (the design rule), and data and security impact (`security.md`). Check and report as above.
- **A doc:** who reads it and what they will do with it; whether each claim matches the code (run the commands it gives); what is stale or missing; whether it is plain to its reader.

## 9. Learn

When the review is finished, note each time the user had to ask something the brief should have said, changed a rating, dropped a finding, or asked for a check you didn't offer. Add it to `lessons.md` as a pattern (the format is at the top of that file), or raise the confidence of the pattern it matches. When a pattern turns strong, propose the line it becomes in this file and delete it from `lessons.md`. Prefer changing a line to adding one. A lesson about one repo goes to that repo's `REVIEW.md`, as a proposal to the user. Change this file only once the user approves, one commit per change.
