# M3.6 — Combined G1/G2 owner approval and implementation authorization

Date: 2026-12-16.

Owner: Benoit Bouillard. In the ChatGPT conversation, immediately following the scoped combined G1/G2 approval request for the candidate below, the owner replied:

> j'approuve

This is an attributable, unambiguous approval of the preceding request under [the engineering approval process](../engineering-process.md), sections 1, 2 and 5.

## Approved identity

| Item | Value |
| --- | --- |
| Milestone | M3.6 — Portal Reading and Navigation Usability |
| Branch | `work-m3.6` |
| Reviewed and approved proposal revision | `3c363a8f812795ebc519171716618be60cee0381` |
| Reviewed tree | `60a10a8c6c9c9ab97d3bc9dc52f1049264447811` |
| Reconciled baseline | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |
| Independent closure review | [READY_FOR_G1_G2](m3-6-independent-g1-g2-closure-review.md), 0 blockers |
| Specification | [Exact patch](../planning/m3-6-specification.patch), SHA-256 `599a64f8e0ed9db28c65225dd5ec9691967258b09987b852f23c19227b41ee78` |
| Validation | [Specification validation evidence](../verification/m3-6-specification-validation.md) |
| Design and verification scope | [Implementation plan — Lots A and B](../planning/m3-6-implementation-plan.md) |

## G1 — Specification approval

The owner approves the exact proposed changes and the following lifecycle transitions. The canonical changes and transitions have not yet been applied by this record.

| Artifacts | Authorized transition / approval |
| --- | --- |
| RSP-REQ-355, RSP-TST-333 | draft → approved on application of the approved specification |
| RSP-REQ-119, 153, 159, 161, 164, 167, 170, 181, 185, 349, 352 | approved; renewed approval of amended text |
| RSP-TST-038, 123, 124, 128, 129, 132, 135, 137, 140, 142, 146, 327, 329 | approved; renewed approval of amended text |

All other artifact statuses and existing relationships remain unchanged. The new artifacts and relationships are those defined by the patch.

## G2 — Design approval and implementation authorization

The owner approves the [decision record](../planning/m3-6-decisions.md), D01–D09 and A1–A5, including the A5 interpretation: a non-leading title heading stays in its authored position and in Contents; suppress redundancy only for a genuine leading title heading. A2's generic table renderer approach is approved; the F-04 correction has been closed. A3 (collapsible large relationship groups), A4 (Search and Traceability controls styling), and D08 (padding change) are deferred. No extra prose width limit or dedicated reading mode. The proposed architecture amendments to `docs/architecture/m3-4-documents.md` and `docs/architecture/m3-portal.md` are approved.

The owner authorizes application of the reviewed specification patch, the listed status transitions, implementation and verification of Lots A and B on `work-m3.6`, within the approved plan. Record actual transitions, resulting revisions, verification outcomes, deviations and remaining risks. The known narrow-screen table trade-off and the validation/feasibility limitations are documented in the reviewed proposal. The independent review did not rerun the tool validation or browser experiments. No additional unverified product behavior is accepted by this specification/design approval. Preserve all retained verification obligations, including TST-136; if an approved obligation is not met, record and resolve or seek explicit disposition before G3.

No unrelated normative or architectural change, G3 acceptance, integration into `main`, release or publication is authorized. Independent implementation review and an explicit G3 owner decision remain necessary. Release and publication require separate applicable authorization.
