# M3.8 — Independent G2 closure and owner implementation authorization

Date: 2026-12-18. Owner: Benoit Bouillard.

## Reviewed scope and evidence

| Item | Value |
| --- | --- |
| Milestone | M3.8 — Live Local Portal and Safe Regeneration |
| Branch | `work-m3.8` |
| G1-approved baseline | `af33cddf68f2f444e6e4a62675ab3eb51216a67e` |
| Initially reviewed G2 candidate | `f9777fff5c3e256d2571299bbd3d189da84733d6` |
| Corrected and independently reviewed G2 candidate | `28cb1f5f4996e004b62e6e9aca4663b5335f33e4` |
| G1 approval | [Owner specification approval](m3-8-g1-approval.md) |
| Design and correction | [G2 readiness assessment](m3-8-g2-readiness.md), including F-01 disposition |
| Functional decisions | [M3.8 D01–D04](../planning/m3-8-decisions.md) |
| Final independent G2 verdict | **READY_FOR_G2** — zero blocking findings |

The initial independent G2 review returned NOT_READY_FOR_G2 on F-01 (REQ-090, TST-059, RSK-007): the existing staged-inventory verifier could accept an unrelated file if a self-described manifest contained matching inventory data. A disposable check using v0.5.2 corroborated the inspection of the relevant, identical verifier source. The corrected candidate changes only the G2 readiness record. The reviewer independently checked the remote branch, the candidate and the correction, and closed F-01 at design level. Existing-tree admission now requires independently deriving the recognized output path population, matching it exactly to the manifest and pinned tree, and rejecting unrecognized paths even if inventoried. TST-059 implementation must include the self-inventoried sentinel and a syntactically valid generated route without its corresponding artifact.

The closure review retained the approved D01–D04 decisions, the existing requirements and acceptance definitions, and the previous exact-revision validation evidence: ReqSpindle v0.5.6 at the G1-approved baseline, actual configuration 0.5, 51 files, 643 artifacts, zero diagnostic identities, valid integrity, compliant policies, complete evaluation and 268/268 assessed direct test definition coverage. No repeat validation was necessary for the documentation-only G2 correction. No implementation acceptance test was executed or claimed to pass.

## Explicit owner decisions

Following the independent closure review identifying the corrected candidate and READY_FOR_G2 verdict, the owner replied in the M3.8 ChatGPT review conversation:

> J'approuve G2

The reviewer acknowledged approval of the design and explicitly asked whether the owner also authorized starting implementation, so both decisions could be recorded in Git. The owner replied:

> oui

These attributable statements approve the G2 design at the identified revision and explicitly authorize implementation of M3.8 on `work-m3.8` within the G1-approved scope and corrected G2 approach.

## Authorized implementation and retained verification

- Implement safe portal replacement and activation under REQ-090, including the F-01 admission correction, destination/source confinement, identity rechecks, overlap-aware concurrency protection, controlled rollback and restoration-failure reporting. Preserve existing build diagnostics and publication gates, including the retained TST-059, TST-233, TST-283 and applicable regression obligations.
- Implement the optional loopback live preview under REQ-356, including confined monitoring, coalescing, serialized regeneration, diagnostic-only output, stale/unavailable states and browser generation consistency. Verify TST-334/335 and applicable static-hosting, accessibility, navigation, presentation-preference and publication regressions.
- Retain the G2 review's implementation obligations: protect referenced documents and resources, verify staging and same-filesystem activation without source or provenance contamination, test input/configuration/source availability and provenance changes without idle loops, and test HTTP confinement and refresh after bootstrap failures, removed routes and generation transitions.
- Keep the solution proportionate: reuse the existing build pipeline and supported static output; do not activate deferred REQ-109/110, add a project ownership protocol, persistent transaction recovery, incremental generation or unrelated functionality. Routine implementation details may be resolved within the approved design.

No additional artifact lifecycle transition, acceptance of unverified residual risk, relaxation of acceptance criteria or unrelated change is authorized. The independent G3 implementation review and explicit owner acceptance/integration decision remain required after applicable verification. G2 does not authorize integration into main, release, or official publication.
