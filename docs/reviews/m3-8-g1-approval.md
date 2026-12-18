# M3.8 — G1 owner specification approval

Date: 2026-12-18. Owner: Benoit Bouillard.

In the M3.8 ChatGPT conversation, immediately following the scoped G1 approval request identifying the reviewed candidate, independent review, validation evidence, D01–D04, the new artifacts and the exact proposed specification amendments, the owner replied:

> oui

This explicitly approves the M3.8 functional specification at G1 and authorizes application of the exact reviewed specification amendments and approval of the identified new artifacts. It does not authorize implementation.

## Approved identity and evidence

| Item | Value |
| --- | --- |
| Milestone | M3.8 — Live Local Portal and Safe Regeneration |
| Branch | `work-m3.8` |
| Baseline | `2691a5cb9744bcd94745a24758350dd2e46567db` |
| Reviewed candidate | `9dd96b00514d1daa13baa95c0646952f6f0ceb6d` |
| Applied-specification validation candidate | `67eec612a8c439ec11cf04fabed99b289d08efa8` |
| Approval-record parent | `f4a62ddeabea5b1706a74791281f90f1237f2be0` (only review-record and decision-document changes since reviewed candidate) |
| Exact specification patch | [m3-8-specification.patch](../planning/m3-8-specification.patch), SHA-256 `337298dba23d7c7bbe9fbe90d6869d6647643aedde7366f93d3ae0421d897f24` |
| Independent closure | [READY_FOR_G1](m3-8-g1-independent-closure-review.md), 0 blockers; F-01 and F-02 closed |
| Validation | [Owner-executed applied-specification validation](m3-8-g1-round-1-response.md#owner-executed-applied-specification-validation--2026-12-18): 51 files, 643 artifacts, zero diagnostic identities; valid integrity, compliant policies, complete evaluation. Preliminary assessed coverage: 267/267, before new requirement approval. Tool version was previously reported as v0.5.4 but not independently printed during the corrected run; reviewer and owner accept this recorded non-blocking limitation for G1. |
| Functional scope | D01–D04 in [M3.8 decisions](../planning/m3-8-decisions.md); detailed design and feasibility remain for G2. |

## Authorized specification and lifecycle transitions

- Apply the exact reviewed patch: renew approval of the amended RSP-REQ-090, RSP-TST-059, RSP-TST-233, RSP-TST-283, RSP-UC-017, RSP-CMP-007 and RSP-ADR-009 body, retaining their existing identifiers and approved statuses (ADR-009 retains its accepted disposition). Approve the associated scoped M3/M4/M5 contract and acceptance-oracle amendments, including the compatibility contract under RSP-REQ-247, without modifying unrelated obligations.
- Change RSP-REQ-356 and RSP-TST-334/335 from `in_review` to `approved`, preserving their exact reviewed content and typed traceability links. This approves the definitions, not execution evidence.
- Preserve the intentional deferral of RSP-REQ-109 and RSP-REQ-110 and their historical draft acceptance obligations. No unrelated status changes, obsolescence or risk acceptance are authorized.

Record the resulting artifact revisions and applicable deterministic validation. Definition approval does not establish verification success.

## Remaining gates

The independent G2 design obligations remain: safe activation, concurrency protection and restoration-failure handling; confined input monitoring and regeneration scheduling; preview HTTP confinement and browser generation consistency. Prepare proportionate design and verification planning, resolve any material feasibility issues, and obtain independent design review and explicit human G2 design approval and implementation authorization before changing product code.

G1 does not authorize implementation, integration, release, official publication or acceptance of unverified residual risks.

## Recorded application and post-approval checks

The explicit approval was recorded at `4824ff4980819ea5514d3df1cc03252fb8a40cb2` before any approval-status changes. The exact reviewed patch was then applied in the atomic artifact revision `a09f5f1201c0f3b5dff5805977b7df38ec93104d`. The resulting commit changes only 14 patch-targeted files, the two new artifact catalogs, the decision record and the roadmap; all remote file contents were compared to the locally prepared exact results. The historical patch remains unchanged for traceability. The existing amended approved artifacts retained their statuses and relationships. REQ-356 and TST-334/335 are now approved, with their original definitions and typed verifies links intact. No product implementation files changed.

The exact patch digest and `git apply --check` succeeded against the current remote files before application. Using the existing disposable artifact reconstruction and local ReqSpindle v0.5.2 with equivalent config 0.2 (rather than the actual 0.5 configuration), a post-transition validation of the approved records succeeded: 51 files, 643 artifacts, zero diagnostic identities, valid integrity, compliant policies and complete evaluation. Assessed direct test definition coverage is **268/268**. Comparing normalized records with the prior patched/in-review artifact snapshot identified precisely the authorized three status transitions and no other normalized record differences. This is supplementary structural evidence, not full exact-revision validation with the current tool/config or product test execution. The owner previously validated the exact applied corrected definitions at `67eec61` before these three explicitly authorized lifecycle transitions. A normal current-configuration validation of the resulting approved branch remains to be recorded before G2 authorization; no need to re-review or re-execute unaffected functional tests solely because of G1 approval.
