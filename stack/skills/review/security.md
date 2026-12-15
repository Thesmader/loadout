# Security lens

## When

Run it when the change touches a place where someone outside can send data or act, or a control that guards one:
routes and middleware, auth and sessions, permission and ownership checks, webhooks and callbacks, file uploads, outbound calls built from input, SQL or commands built from strings, secrets, env and CI or deploy config, and logs, events or responses that carry customer data. A removed control counts as much as added code.

Otherwise skip it and say in one line what you looked at.

## A finding needs all five

1. **Entry point:** where someone can send data or act.
2. **Who:** what they control, and what access they need.
3. **Path:** how that input reaches the operation.
4. **What fails:** which guarantee breaks: authentication, authorization, isolation, integrity or secrecy.
5. **Impact:** what they can actually read, change, run or disrupt.

Missing one means no finding. Don't invent deploy conditions, vendor behaviour or attacker abilities.

## A control counts only when it

- runs on this path, before the sensitive operation;
- covers every branch and stops on rejection;
- refuses when its secret, config or dependency is missing, empty or failing;
- checks the same identity, object or value that is used afterwards, against a trusted source such as the verified session;
- actually stops the traced attack.

Its name, a comment near it, the PR description or a suppression marker is not evidence. Absent from one function is not absent from the path.

## Where to look

- Removed controls, as closely as added code.
- Route registration and middleware, and what sibling handlers enforce. A route registered outside the protected group is a finding if its siblings are protected.
- Stored input that something processes later.
- The definition of anything logged, serialized or returned: which fields leave the process.
- Failure paths, other branches, concurrency and partial writes.
- In CI, anyone who can push a branch or open a PR is a possible attacker against jobs that hold credentials.

## Kinds to keep in mind

Auth bypass and weakened limits on guessing OTPs or tokens; missing authorization and access to another customer's records; injection; path traversal; outbound calls to a destination the attacker picks; XSS, CSRF and open redirects; missing signature or replay checks; secrets or customer data leaking through responses, logs, artifacts or bundles; races that skip a control; a few requests that cause outsized work, fan-out or paid calls.

## Don't report

- What was there before and the change doesn't touch.
- A dependency CVE from its version number alone.
- Missing hardening with no concrete consequence.
- An attack that needs as much access as it gains, including intended admin behaviour.
- Chains that need several unproven assumptions.

## Writing it

One finding per failed control. A finding that meets the five is must-flag. Never write a secret's value; say what kind it is and where.
