# M4 historical test retirement verification

The owner accepted the M4 implementation at `81c114c73522dfdec5371efd4b912522c50515cd` and authorized retirement of RSP-TST-009/013/015 at `62d572489fd76fb9f23d65249977bb26a20ee80d`. The latter revision is the pre-transition baseline. Commit `4ed076a75ed0dd228d1dc77b9d1df2e41b1230aa` changes the three authorized records from approved to obsolete. The source diff changes exactly those status fields. Complete definitions, typed relationships and historical evidence are preserved. [Implementation acceptance](../reviews/m4-implementation-acceptance.md) · [Retirement approval](../reviews/m4-historical-test-retirement-approval.md)

Before applying the transition, the accepted executable reproduced the reviewed set of 199 approved requirement identities and their exact eligible links. There were no incoming typed edges to any predecessor. The successor definitions RSP-TST-238/239/240 and all their authored links were unchanged and each successor retained its approved status. The independent assertion-level and incoming-link assessments therefore remain applicable. [Independent assessment](../reviews/m4-implementation-review-round-1.md#historical-successors-and-separate-retirement-readiness)

## Observed validation and coverage

Used ReqSpindle 0.4.0rc1 from the accepted `b5b96907b11fb2dc5dc8e8e4148abc4059146923` freeze, installed from the wheel with the accepted SHA-256 `0a890c45396901ee77b3421e3492790bed93b6f0768d76de9cf51ba7c411769f`. On Cloud Linux, ran `reqspindle validate --project <checkout> --format json` and `reqspindle traceability --project <checkout> --format json` (the default requirement-to-test matrix) in an ordinary clean checkout at each revision. All four commands exited 0. Both validation reports showed valid integrity, complete evaluation and diagnostics, and compliant policy results.

| Observation | Before | After |
| --- | ---: | ---: |
| Selected artifact files | 31 | 31 |
| Artifact IDs | 503 | 503 |
| Typed edges | 1,490 | 1,490 |
| Approved tests | 123 | 120 |
| Directly covered approved requirements | 199/199 | 199/199 |
| Errors, warnings and informational diagnostics | 0 each | 0 each |
| Waiver declarations and waived diagnostics | 0 each | 0 each |

Compared the complete normalized graphs, including typed edges and reverse references, and verified equality after accounting for the three status fields. The complete unfiltered exports agreed with the respective graph-derived test targets and eligibility for every requirement. The same 199 approved identities remained covered. Eight eligible test lists changed, each losing only the authorized predecessor links. The other 191 approved requirements retained their exact lists.

| Approved requirement | Eligible tests before | Eligible tests after |
| --- | --- | --- |
| RSP-REQ-001 | RSP-TST-001, RSP-TST-009, RSP-TST-238 | RSP-TST-001, RSP-TST-238 |
| RSP-REQ-005 | RSP-TST-004, RSP-TST-012, RSP-TST-013, RSP-TST-239 | RSP-TST-004, RSP-TST-012, RSP-TST-239 |
| RSP-REQ-007 | RSP-TST-006, RSP-TST-013, RSP-TST-239 | RSP-TST-006, RSP-TST-239 |
| RSP-REQ-008 | RSP-TST-005, RSP-TST-009, RSP-TST-010, RSP-TST-016, RSP-TST-238 | RSP-TST-005, RSP-TST-010, RSP-TST-016, RSP-TST-238 |
| RSP-REQ-009 | RSP-TST-009, RSP-TST-011, RSP-TST-015, RSP-TST-016, RSP-TST-017, RSP-TST-238, RSP-TST-240 | RSP-TST-011, RSP-TST-016, RSP-TST-017, RSP-TST-238, RSP-TST-240 |
| RSP-REQ-010 | RSP-TST-007, RSP-TST-009, RSP-TST-013, RSP-TST-238, RSP-TST-239 | RSP-TST-007, RSP-TST-238, RSP-TST-239 |
| RSP-REQ-042 | RSP-TST-015, RSP-TST-240 | RSP-TST-240 |
| RSP-REQ-043 | RSP-TST-013, RSP-TST-017, RSP-TST-018, RSP-TST-239 | RSP-TST-017, RSP-TST-018, RSP-TST-239 |

RSP-REQ-042 retains RSP-TST-240 as its sole eligible test. Its historical link to obsolete RSP-TST-015 remains in the graph and export. All 16 effective policy settings and the per-requirement coverage policy outcomes are identical before and after. The D11 coverage rule retains effective error severity for approved requirements, with status origin and explicit context bypass. Both diagnostic identity sets are empty.

| Output SHA-256 | Before | After |
| --- | --- | --- |
| Validation report | `d3335ef575195dde0312d18281a41990ec2987edfbeded5edad4952c9770c7bd` | `d0d00945110a99766e3fd60b43f5b1c6302337c811c867dd8700b5a0d5b2c784` |
| Unfiltered export | `a31b1c27f8283a91407529eb378014e7164219370d8e9cc871eb3893476a6428` | `fb18ae1e7db76f6e8c4575128dd3abdc2a1f809bcc2c4d0a2700b65d872e1cc3` |

This transition verifies structural coverage. The approved proportionality policy and unchanged product inputs support reuse of the applicable product regression and successor execution evidence. The engineering baseline is ready for separate integration and release authorization.
