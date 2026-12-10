---
name: fix-the-cause
description: "Apply to a bug, an incident, or reviewing someone's fix. Fix the first place things went wrong; a guard that hides the symptom is not a fix."
disable-model-invocation: true
---

# Fix the cause

- Find the first place things went wrong and fix it there. A guard, retry, timeout or cap that hides the symptom is not a fix unless the state it handles is legitimate.
- Ask why the symptom exists before judging a change that removes it.
- A change made because of an incident or alert fixes that incident's cause in the same change, not in a follow-up.
- Reviewing someone's fix: restate the problem it solves, then check that it is the real problem.
- If the cause is outside the change's reach, say so and name where it lives.
