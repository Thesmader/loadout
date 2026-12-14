# loadout

My rules and skills for coding agents.

## Layout

- `stack/always-on.md`: loaded at the start of every session. Standing instructions, then an index of the rules and when each applies.
- `stack/skills/pace`, `stack/skills/fix-the-cause`, `stack/skills/keep-scope`: one skill per rule. The agent reads a rule when its index entry applies. You can also call one by name, for example `/pace`.
- `stack/skills/review-pr`: `/review-pr` runs a PR review that you drive: a brief, the premise, questions and checks, numbered findings, then the comments you choose to post. At the end it records what you had to ask or overrule in `lessons.md`, and proposes an edit to the skill once a lesson repeats.
- `stack/skills/review`: `/review` runs an automatic PR review (finders, voting verifiers, a gate). You answer each finding in a word; `scripts/improve.py` replays answered reviews and keeps a change to the pipeline only when the score improves. See its SKILL.md.
- `stack/skills/refit`: `/refit` reads recent sessions and proposes changes to the rules. Run it from this repo.

## Setup

Claude Code:

1. Add `@<path to this repo>/stack/always-on.md` as the last line of `~/.claude/CLAUDE.md`.
2. Link the skills: `for d in stack/skills/*/; do ln -sfn "$PWD/${d%/}" ~/.claude/skills/; done`

`always-on.md` holds this repo's absolute path. Update it if you move the repo.

## Changing a rule

Run `/refit`, or edit by hand. A rule's trigger is in two places: the skill's `description` and its entry in `always-on.md`. Change both.
