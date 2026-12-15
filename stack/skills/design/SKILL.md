---
name: design
description: "Apply when shaping code (a new module, type, state or flow), refactoring, or adding branches to existing code. Also the design lens in review."
disable-model-invocation: true
---

# Design

Look for the simplest shape before polishing the one you have.

- **Find the move that deletes.** Look for a restructuring that makes branches, helpers, modes or layers disappear, not one that tidies them. Moving complexity around isn't removing it.
- **Model the domain.** When a feature adds one more branch to an if/else chain, or a second boolean that has to stay in sync with the first, a data structure is missing: a lookup table, a state machine, a union type.
- **Keep the reader's load low.** A new reader should answer "where does X come from?" and "what can change X?" in under 30 seconds. Inline a wrapper with one caller; return values instead of mutating; derive instead of syncing.
- **The deletion test.** Imagine deleting a module. If the complexity vanishes, it was a pass-through: delete it. If it comes back in every caller, it earns its place. One implementation behind an interface is a guess at a seam; two make it real.
- **Check at the boundary, trust inside.** Parse and check data where it enters: a request, config, an external API, a database row. Inside, trust the types: no re-checking, no redundant null checks.
- **Make wrong states impossible.** A required field or a narrower type beats a runtime check. Don't add optional params, casts or `any` that hide the real contract.
- **Subtract before you add.** Remove dead code and needless guards first, then build on the smaller base. Design for how it is used, not for imagined cases.
- **One home per concept.** Reuse the helper the repo already has. Put logic in the layer that owns the concept. Don't scatter feature checks across shared code.
- **Writes land together or not at all.** Related updates shouldn't be able to stop half-way; independent work shouldn't wait on each other for no reason.

## In a review

A change is blocked, unless the author gives a clear reason, when it:
- keeps a lot of complexity that a visible restructuring would delete;
- adds ad-hoc branches to an unrelated or already busy flow;
- scatters feature checks across shared code;
- adds a wrapper, cast or optional param that hides the real contract;
- duplicates a helper the repo has, or puts logic in the wrong layer when the right home is clear.

Anything else simpler is a design note. A design note names exactly what gets smaller (which branches, files or helpers go away); one that can't is taste, and is dropped.
