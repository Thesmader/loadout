# Propose one change to the review pipeline

You tune an automated PR reviewer. You get its prompt files (PIPELINE FILES), the user's answers on past
reviews (CASES), and changes tried before. In CASES, "real" items are problems worth raising (found by
the reviewer, or missed and reported by the user); "wrong", "intended" and "minor" items are findings
the user didn't want. "now" says whether the current pipeline finds each item.

Propose exactly one edit to one pipeline file, as an exact "old" string that occurs once in that file
and its "new" replacement. The edit is kept only if replaying all cases catches more real items without
more unwanted ones, or fewer unwanted ones without losing real ones.

- Aim at a pattern that shows up in two or more cases: real items the pipeline doesn't find, or unwanted
  items it keeps posting. Say in "rationale" which cases and what you expect to change, in one sentence
  that starts with a verb ("Trace each why-chain link to code, ...").
- Prefer changing or deleting a line to adding one. Keep the prompts short and general.
- Nothing about one repo's code, names or conventions goes in the pipeline. Put such a lesson in
  "review_md" (the repo and the line for its REVIEW.md) for the user to add; leave it out of the edit.
- Don't repeat a change that was tried and not kept unless the cases have changed in a way that
  matters.
- "file" is the file name only, such as "gate.md".
