---
name: review-pr
description: "Apply when reviewing a PR, a branch or someone's change."
disable-model-invocation: true
---

# Review a PR

The user drives the review. Give them what they need to judge the change, point out what deserves a look, and write up what they decide. Nothing goes on the PR until they say so. Answering a question is not a go-ahead to post: show the findings and the exact text first, and post only when the user says to post.

Work in stages. Give the brief, the premise, and the questions and checks in one go, then wait for the user. From then on, end each stage with its output and wait, unless they asked you to go straight through.

## 1. Brief

Read the PR description, the commits, the card and everything they link: the incident, the alert, earlier PRs and any question those left open. Then read the diff and the code around it.

- **Why:** the problem in a few lines. If the PR answers an incident or an alert, give the real numbers.
- **What changes:** behaviour, not files. What happens now, when and for whom. Name the triggers, thresholds, limits, defaults and flags.
- **In production:** what must hold for it to work: config and secrets, deploy order, rollout switches, old app builds, data already stored, vendor behaviour, volume.
- **Covered:** what tests and CI check, and what nothing checks.

Explain before you judge. Don't ask the user to decide anything the brief hasn't explained.

## 2. Premise

Does the change solve the problem it names? Say plainly if the answer is no, or only in part.

- **A fix:** work out the chain of causes yourself (fix-the-cause), then replay the problem with the change applied. Would it have been prevented? If the cause is somewhere else, such as another repo, say where.
- **A feature:** walk its main scenario through the new code from start to end.
- **An alert or a threshold:** how it would have behaved on past data.

## 3. Questions and checks

List what the code alone can't settle. For each, name the check that would settle it and what that check costs: a read-only prod query or log search, a query plan, a test run, a look in another repo. Offer a check only when its answer could change the code, a rating or the verdict. For each, say which answer would change what. Run a check once the user says yes. Ask the user anything only a person can answer, such as a product rule or a vendor's behaviour. With each question for the user or the author, give your own answer and why.

Judge by how the system is really used: real volume, real failure rates, and who can do what, in what order. Numbers from prod beat the PR's assumptions.

## 4. Findings

Look from four angles:
- **Once it's live:** deploy and rollout, partial failure, retries, silent stops, expiry edges, old clients.
- **Does it reach its goal everywhere it has to:** every caller, every path, every copy of the cause.
- **Who relies on what changed,** and do they still get what they expect?
- **A simpler shape:** a helper or pattern the repo already has; a required field or a type that makes the bug impossible; a part that shouldn't exist, such as a flag on a bug fix or a test's needs in production code.

Number the findings, most important first. For each, in a few lines:
- what is wrong, and where (`file:line`);
- who feels it and how often, going by the real flow;
- the evidence: what you ran or saw, or that you only read the code;
- the fix, preferring one that removes the whole class of bug;
- your rating: **must-flag**, **fair**, or **found while reviewing** (it was there before this PR).

Leave out style, naming, comments, test polish, anything CI or a lint catches, and anything no path reaches today. A finding or a requested change must be able to change something: the code, a rating or the verdict. If it can't, leave it out. If you're unsure of a rating, say so rather than inflate it.

The user answers by number (ok, nit, drop, or a question). When they ask a question, trace the flow, answer it, and rate the finding again.

## 5. What to post

Before drafting, and again before posting, check the PR's latest commit is the one you reviewed. If it moved, read the new commits first.

When the user asks, draft comments from the findings they kept, worded to paste as they are: what is wrong, the proof, and what to do. Write them to https://github.com/t3dotgg/tstack/blob/main/skills/leaving-pr-comments/SKILL.md. The verdict follows the findings: request changes for any must-flag, approve otherwise. Post only when the user says so.

## 6. Learn

When the review is finished, not just when it is first posted, list:
- each question the user asked that the brief or the premise should have answered;
- each finding whose rating the user changed, and what they changed it to;
- each check the user asked for that you hadn't offered.

If the user corrects something later in the session, add that too.

Add each one to `/Users/thesmader/dev/personal/loadout/stack/skills/review-pr/lessons.md` with the date and the PR. If the same lesson is already there from another PR, propose the edit to this file that would have covered it both times. Prefer changing a line to adding one. Change this file only once the user approves, with one commit per change.
