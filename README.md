# loadout

My rules and skills for coding agents.

## Layout

- `stack/always-on.md`: loaded at the start of every session. Standing instructions, then an index of the rules and when each applies.
- `stack/skills/pace`, `stack/skills/fix-the-cause`, `stack/skills/keep-scope`: one skill per rule. The agent reads a rule when its index entry applies. You can also call one by name, for example `/pace`.
- `stack/skills/review`: `/review` reviews a PR, a branch, a plan or a doc. It writes a brief and checks the premise, looks through correctness, design and security lenses in fresh agents, has another fresh agent check each finding, and brings you what needs you and the findings that survive. If more than 7 survive, it asks you how to go on before reporting. Nothing is posted until you say so. Corrections go to `lessons.md` as patterns, and a pattern that keeps coming back becomes a line in the skill.
- `stack/skills/design`: design principles, used when shaping code and as the design lens in `/review`.
- `stack/skills/refit`: `/refit` reads recent sessions and proposes changes to the rules. Run it from this repo.

## Setup

Claude Code:

1. Add `@<path to this repo>/stack/always-on.md` as the last line of `~/.claude/CLAUDE.md`.
2. Link the skills: `for d in stack/skills/*/; do ln -sfn "$PWD/${d%/}" ~/.claude/skills/; done`

`always-on.md` holds this repo's absolute path. Update it if you move the repo.

## Changing a rule

Run `/refit`, or edit by hand. A rule's trigger is in two places: the skill's `description` and its entry in `always-on.md`. Change both.
