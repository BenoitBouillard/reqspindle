# M3.7 — Combined G1/G2 owner approval and implementation authorization

Date: 2026-12-17. Owner: Benoit Bouillard.

In the M3.7 ChatGPT conversation, immediately following the scoped combined G1/G2 approval request identifying the reviewed candidate, independent review, amendments, four decisions, verification obligations and exclusions, the owner replied:

> j'approuve

This approves the identified G1/G2 scope and explicitly authorizes implementation under the [engineering approval process](../engineering-process.md).

## Approved identity and evidence

| Item | Value |
| --- | --- |
| Milestone | M3.7 — Portal Usability and Printing (target v0.5.5) |
| Branch | `work-m3.7` |
| Reviewed candidate | `7beb18042183d3444693b15b39e184a7589487cc` |
| Reviewed tree | `b8d31a315ee260242e43bf0cfe9064a8d8f02d6c` |
| Baseline | `77d4731670a3f11ba2c589b6e205317e8bbf55af` (delivered v0.5.4) |
| Independent review | [READY_FOR_G1_G2](m3-7-independent-g1-g2-review.md), 0 blockers; review commit `03d550fb03c17d2911af97aebea4b31098846feb` |
| Deterministic validation | [Evidence](../verification/m3-7-specification-validation.md), `4df32de7210a9c105551c4fb68a9fde2b8215ae9`; 638 artifacts, unchanged traceability and diagnostic identities, 267/267 assessed requirements covered by definition |
| Specification | [Exact patch](../planning/m3-7-specification.patch), SHA-256 `1d68a7d99c17072d82b3bf1f8f5cfe8fd44c87c93e724dc0dccccd5c9c39e955` |
| Decisions and design | [D01–D04 and verification scope](../planning/m3-7-decisions.md); [F-01 owner disposition](m3-7-f01-disposition.md) |

## G1 — Specification approval

The owner approves the exact proposed changes:

| Artifact | Authorized action |
| --- | --- |
| RSP-REQ-167 | Renewed human approval of the amended description; retain `approved` status. |
| RSP-TST-135 | Renewed human approval of the amended steps and expected outcomes; retain `approved` status and existing `verifies` relation. |

No new artifacts or IDs, no other requirement or acceptance definition amendments, and no unrelated lifecycle or relationship changes are authorized. Native printing remains a presentation improvement under the existing requirements, as decided in F-01. The canonical artifact revisions have not yet been applied by this record.

## G2 — Design approval and implementation authorization

The owner approves D01–D04 and the bounded design and verification approach in the decision record. The owner authorizes application of the exact reviewed patch, implementation and verification of the four improvements on `work-m3.7`: catalogue diagnostic indicators, individual Combine filters selection removal, native Print / PDF and print-only presentation, and omission of the complete-empty diagnostics section with its plain header summary and stable fragment.

Respect the retained constraints and F-02/F-03 implementation details in the independent review. Fulfill V-01 through V-06, including the applicable baseline regression obligations, using the existing verification and AI execution policies. Record actual resulting artifact revisions, verification outcomes, deviations and limitations. The independent review reused deterministic specification validation; no product test, browser test or print verification is claimed to pass at this gate. No implementation deviations or unknown residual risks are accepted by this approval.

This approval authorizes no unrelated product evolution, G3 acceptance, integration into `main`, release or official publication. Obtain independent implementation review and explicit G3 acceptance/integration authorization; release and publication require separate applicable authorization.
