# review: decisions

Goal: a PR reviewer the user runs and controls, that gets better from the user's answers, the way the
Claude Code team tunes theirs (finders, voting verifiers, evals from real use, keep a change only when
the score moves).

## Decided (2026-12-11)

- Separate from review-pr, which stays the hand-driven review.
- Historical labels and the loadout-trial eval set are not used. Cases come only from answered reviews.
- Pipeline from loadout-trial v3.3 (understand, four finders, verify, gate), with three verifiers voting
  instead of one, and REVIEW.md / AGENTS.md read by every stage.
- Shown: important findings and important pre-existing ones. No nits.
- Answers use the post's four outcomes: real, wrong, intended, minor; plus "missed".
- The tuner may change only `pipeline/*.md`. Scoring and the keep rule are out of its reach.
- Data (PR text, findings, answers) lives in ~/.local/share/loadout-review, not in this repo.

## Open

- Whether improve.py commits kept changes by itself (current default) or waits for a yes.
- When it runs: by hand, or nightly once there are 5 answered reviews; and the budget per cycle.
- Re-reviews are not cases yet: replaying one needs its whole chain.
