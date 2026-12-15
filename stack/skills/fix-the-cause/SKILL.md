---
name: fix-the-cause
description: "Apply to a bug, an incident, or reviewing someone's fix."
disable-model-invocation: true
---

# Fix the cause

- See the failure happen first: reproduce it, or find it in logs or data.
- Ask why it happened, answer from evidence, then ask why again. Stop only when the answer is a decision in code or config that was wrong.
- The cause explains everything you observed. A timing, a count or a repeat you can't explain means you haven't found it yet.
- A guard, retry, timeout or cap hides a symptom. Use one only where the state it handles is legitimate, and never in place of the cause.
- Reviewing someone's fix: work out the chain yourself, then check the change ends it.
- Fix the pattern: find every place that makes the same wrong decision.
- If the cause lives somewhere else (another repo, another team), it is still part of the fix. Say where it is.
