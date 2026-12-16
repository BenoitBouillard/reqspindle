# M3.6 — implementation acceptance and integration authorization (G3)

**Date:** 2026-12-16  
**Decision authority:** project owner

## Owner decision

The owner was asked, about the [G3 acceptance request](m3-6-g3-acceptance-request.md):

> Do you accept `48dca14` at G3, with the listed limitations and without further independent review, and authorize its integration into `main`?

The owner replied:

> Accept and integrate

## Accepted candidate

| Item | Value |
| --- | --- |
| Accepted candidate | `48dca143dce0d03da910fd8fdbe14ba235ad298a` (tree `7a0f79f7b86b2f35957587bba7428ac69ffaf079`) |
| Product implementation | `2c8531e9d24a7c1970678188163eb9f9b2309510` |
| Reviewed request and records | `0d983cef91b44107009c7abdfabcaab3efa643e5`; after the candidate, only the two G3 records and the content-neutral history join |
| Main before integration | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |

## Scope of the decision

- M3.6 Lots A and B, the catalogue row tint, the RSP-REQ-091 amendment with RSP-TST-060 and RSP-TST-132, and `scripts/portal.sh` with its documentation. Requirement and test IDs are those of the [implementation record](../verification/m3-6-implementation.md) and the [amendment](m3-6-f04-owner-amendment.md).
- Acceptance includes the reuse of earlier verification evidence.
- Accepted limitations and residual risks: the RSP-TST-332 manual procedure and `m5-smoke.mjs` not executed; macOS Chrome only; the narrow-screen prose column trade-off; the previously accepted same-origin Mermaid image retrieval; the two portal script observations.
- No independent review of the final F-04 validation or of the portal script is required.
- The Test executions default presentation remains the [accepted temporary deviation](m3-6-f04-disposition.md) from RSP-REQ-091 and RSP-TST-132, to be closed in M7.
- Integration of the candidate and its records into `main` is authorized.

No artifact lifecycle status changes with this decision. It authorizes no release, version change or official publication.
