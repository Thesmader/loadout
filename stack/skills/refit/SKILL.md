---
name: refit
description: "Refit the user's loadout rules from their recent agent sessions: find corrections, check which rules fired or were overridden, and propose edits. Use for /refit."
disable-model-invocation: true
---

# Refit

Run from the root of the loadout repo. If `stack/always-on.md` is not in the current directory, stop and ask the user to start the session there. Every path below is relative to that root.

The stack is `stack/always-on.md` (loaded by each agent; see the README's Wiring section) and the rule skills: every skill in `stack/skills/` except this one. A new rule is a new skill there, listed in the Rules section of `always-on.md`, with its trigger in the `description`. Git history is the record of every change.

## Steps

1. **Window.** Since the last commit touching `stack/` (`git log -1 --format=%cs -- stack`), or the last 14 days if there is none.
2. **Sessions.** List the session transcript dirs with sessions in the window, for each agent the user works in (Claude Code keeps them in `~/.claude/projects/`). Skip throwaway ones (eval worktrees, tmp dirs). Show the list in one line and go on unless the user objects.
3. **Mine.** Extract the user's prompts with `stack/skills/refit/scripts/extract-prompts.sh <dir> <since>`. Split into slices of about 150 KB and give each to a subagent with the current rule files. Each returns:
   - corrections: what the agent did, what the user said, session id and time;
   - for each rule: sessions where it should have fired, whether it was followed, and where the user overrode it.
   Open a full transcript only to read the turn a correction reacts to.
4. **Decide.**
   - A new lesson needs 2 or more sessions. One-offs are listed, not added.
   - A rule that a permission, hook, lint or test could enforce moves there. Propose that change instead of prose.
   - A rule that never came up, or that the user kept overriding, is proposed for deletion or rewrite.
   - Prefer editing or deleting a line to adding one. Keep rules short and free of tool names. When a trigger changes, change it in both the skill's `description` and its `always-on.md` entry.
5. **Propose.** Show a short table (change, why, evidence) and the diff. Change nothing yet.
6. **Apply** after the user approves: edit the files, then commit only `stack/` with a message that names the source sessions (dir suffix, session id prefix, date).

Rules that hold up over several refits are candidates for the team's mf-principles plugin. Mention them; don't move them.
