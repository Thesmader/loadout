# loadout

The user's personal agent stack. Small on purpose: a rule is added only when the same correction shows up twice. The rules are plain Markdown with no tool names, so any coding agent can read them.

- `stack/always-on.md`: read at the start of every session. Holds the plain-language line and the triggers that point to the rules.
- `stack/rules/`: one short file per rule, read only when its trigger fires.
- `stack/skills/refit`: `/refit` mines recent sessions and proposes edits to the rules. Changes land as commits here.
- `stack/skills/automate-me`: `/automate-me`, adapted from pstack. Its `scripts/extract-prompts.sh` pulls the user's own prompts out of session transcripts; `refit` uses it.

## Wiring

Each agent needs `always-on.md` loaded every session and the skills where it looks for them.

- Claude Code: `~/.claude/CLAUDE.md` ends with `@<repo>/stack/always-on.md`; both skills are symlinked into `~/.claude/skills/`.

Add a line here when another agent is wired up.

Rules that hold up over several refits are candidates for the team's mf-principles plugin.
