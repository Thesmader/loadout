# loadout

The user's personal agent stack. Small on purpose: a rule is added only when the same correction shows up twice. The rules are plain Markdown with no tool names, so any coding agent can read them.

- `stack/always-on.md`: read at the start of every session. Holds the standing lines (plain language, see it for real, leave product calls open) and an index of the rules with when each applies.
- `stack/skills/<rule>/`: one skill per rule (`pace`, `fix-the-cause`, `keep-scope`). Read in full when its entry applies, or call it by name, for example `/pace`.
- `stack/skills/refit`: `/refit` mines recent sessions and proposes edits to the rules. Run it from this repo. Changes land as commits here.

## Wiring

Each agent needs `always-on.md` loaded every session and the skills where it looks for them.

- Claude Code: `~/.claude/CLAUDE.md` ends with `@<repo>/stack/always-on.md`; each folder in `stack/skills/` is symlinked into `~/.claude/skills/`.

Add a line here when another agent is wired up.

Rules that hold up over several refits are candidates for the team's mf-principles plugin.
