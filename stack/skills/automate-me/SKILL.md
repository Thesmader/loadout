---
name: automate-me
description: "Use for \"automate me\", \"create/update/refresh my -mode skill\", \"turn/capture my preferences or working style into a skill\", or wanting agents to follow how the user works. Drafts or revises a personal -mode skill via skill-creator + unslop, mining recent Claude Code transcripts for evidence."
disable-model-invocation: true
---

# Automate me

A guided flow for turning the user's working conventions into a skill agents will follow. The output is one `-mode` skill tailored to them (e.g. `jay-mode`, `priya-mode`).

Adapted for Claude Code from cursor/plugins `pstack/skills/automate-me`. It sequences an inline mining pass (step 1), the `anthropic-skills:skill-creator` skill (authoring) and the `unslop` skill (prose discipline). It doesn't replace them.

## Flow

### 0. Check for an existing skill

Look for `~/.claude/skills/*-mode/SKILL.md` and, in the current repo, `.claude/skills/**/*-mode/SKILL.md`. Mode skills can live in a personal category directory (`.claude/skills/<handle>/`), not only at the top level. If one exists, confirm intent with `AskUserQuestion` (unless they already said "update my skill" or similar):

- Update the existing skill (default for repeat runs)
- Start fresh (rare, ask why before doing it)

Update mode changes the rest of the flow:
- Step 1 mines only history since the skill was last edited (`git log -1 --format=%cI <path>` in a repo, else the file's mtime).
- Step 2 asks what's changed or missing, not what to capture from zero.
- Step 4 edits the existing file in place. Preserve sections the user hasn't contradicted. Revise ones with new evidence. Add new sections only for genuinely new rules.

### 1. Mine their history

Claude Code stores transcripts at `~/.claude/projects/<slug>/<session-id>.jsonl`, where the slug is the session's working directory with `/` and `.` replaced by `-`. Don't glob across all of `~/.claude/projects/`. That reads private chats from unrelated projects.

Scope first. List the project directories with their last-modified dates (`ls -lt ~/.claude/projects | head -40`) and ask the user with `AskUserQuestion` which ones to mine. Default to the current workspace's directory. Skip throwaway directories (temp dirs, eval worktrees, `-private-tmp`).

Extract the user's own messages with `scripts/extract-prompts.sh <transcript-dir> [since] [until]` (dates as `YYYY-MM-DD`). It prints each session's typed prompts with timestamps and drops tool results, meta lines, slash-command noise and subagent turns. The user's corrections ("no", "don't", "stop", "I said", short re-asks) are the densest signal. Open the full `.jsonl` around a prompt only when the assistant turn it reacts to is needed to read it.

Survey the last 2-4 weeks, split into 3 date slices so each has enough material. Mine each slice in a parallel subagent (`Agent` tool, all calls in one message). Mining is reading and pattern-matching, so give the subagents `model: "sonnet"` unless the user prefers otherwise. Each subagent gets the transcript dirs and its date range, runs the extractor, looks for the signals below, and returns a short structured list of patterns with evidence pointers (session id + timestamp + a short quote). Default signals worth hunting:

- Response preferences (length, tone, format, "dumb it down" corrections)
- Delegation habits (subagents, models, specialized workflows, parallelism)
- Verification posture (what "done" means, unit tests vs live repro, reviewers)
- Code and prose discipline (style, principles cited, lint/format tools)
- Process conventions (worktrees, commits, PRs, review/merge tooling, tickets/cards)
- Tool habits (MCP servers, CLIs, which systems they check first)
- Meta preferences (fixing skills mid-task, proposing new ones)

Cross-check across slices before elevating a signal. Patterns seen in 2+ slices are high-confidence. Lone signals are weak and usually get dropped.

Also read the user's existing instructions (`~/.claude/CLAUDE.md`, the repo's `CLAUDE.md`/`AGENTS.md`, plugin SessionStart context). A rule already written there doesn't belong in the mode skill. Reference it instead.

### 2. Ask the user directly

Mining misses intent that hasn't come up yet. Use the `AskUserQuestion` tool (structured multi-choice) rather than asking the user to type from scratch.

Shape: one or two questions per round, up to 4 options each, `multiSelect: true` for category questions. Start broad ("Which areas matter most?"), then follow up on selected areas with specific options. After the structured rounds, one free-form chat question catches anything the options missed.

Don't dump 20 questions.

### 3. Cluster findings

Group the combined signals into sections. Common ones (use only what applies):

- **Response style**: length, tone, format.
- **Autonomy**: how much to do without asking, MCP tool use.
- **Understand first**: which skills to reach for when scoping or investigating a change.
- **Subagents**: default, parallelism, model-to-task, specialized workflows.
- **Prose / code discipline**: principles, lint tools, style guides.
- **Review and verify**: repro posture, verification skills, live-testing tools.
- **Process**: git worktrees, commits, PRs, review/merge tooling.
- **Skills**: skill-authoring habits, fix-the-skill-first, proposing new skills.

The upstream `poteto-mode` skill shows the shape: `gh api repos/cursor/plugins/contents/pstack/skills/poteto-mode/SKILL.md -H "Accept: application/vnd.github.raw"`. Read it for granularity. Don't copy its content. The user's rules are not the same as poteto-mode's.

### 4. Draft the skill

Load `anthropic-skills:skill-creator` for authoring. Skip its eval/benchmark loop (see Evaluation). Placement:

- Path: preserve an existing mode skill's location. For a new mode, default to `~/.claude/skills/<handle>-mode/SKILL.md` so it applies in every project. Use the repo's `.claude/skills/<handle>-mode/` only if the user wants it scoped to one repo.
- Handle: ask the user. Don't infer it from their name or email.
- Frontmatter `description`: trigger on their handle + `/<handle>-mode` + "work in their style", not on generic keywords like "write code" or "review PR".
- Frontmatter formatting: keep `description` as one YAML scalar. Quote it or use `description: >-` with indented continuation lines when punctuation or wrapping requires it.
- Frontmatter `disable-model-invocation: true` by default, so it loads only via `/<handle>-mode`. Opt out only if the user explicitly wants it on every turn. Then suggest a pointer line in `~/.claude/CLAUDE.md` instead, since that is what loads every session.

### 5. Iterate on prose

Apply the `unslop` skill and skill-creator's writing guidelines to every line.

Show the draft to the user and take feedback. Expect multiple iterations. Cut ruthlessly. A mode skill is not a manual.

### 6. Land it

For `~/.claude/skills/`, write the file and confirm `/<handle>-mode` shows up in a new session. If the skill lives in a git repo (a project skill, or a dotfiles repo the user syncs `~/.claude` from), work in a worktree off main, commit and open a PR. Don't push to main directly.

## Guardrails

- **Don't overfit to one conversation.** A preference stated once and contradicted another time is noise. Require multiple instances before codifying it.
- **Don't be clever.** Restating other skills' contents, inventing metaphors, or writing "poetic" prose for an agent reader is cost without benefit. Keep it operational.
- **Reference, don't inline.** Other skills the user relies on should appear as skill names or path references, not pasted excerpts. Same for principle docs and CLAUDE.md rules.
- **Keep sections minimal.** Only add a section if the user has a specific, non-default rule there. "Communicate clearly" is not a section. "Short paragraphs. Tables when comparing options. Bullets only when items are genuinely parallel." is.
- **Name conventions generic.** Use "the user" or "the human" in imperatives, not the author's first name.
- **Don't force symmetry.** If a user has no process rules worth writing down, skip the Process section entirely.
- **Keep transcript content local.** Quotes from transcripts go into the conversation and the skill draft only. Never paste them into external services.

## Evaluation

A `-mode` skill is subjective output. A skill-creator-style test/iterate benchmark loop isn't useful here. Vibe-check with the user: does it read like them? Did it miss anything? Then ship.

Run a description-optimization loop only if the skill's trigger accuracy turns out to be a problem in practice.

## When not to use

- User wants a task-specific skill (not working conventions): `skill-creator` alone, no mining required.
- User wants to capture one narrow workflow (e.g. "how I write commit messages"). That's a regular skill, not a mode skill.
