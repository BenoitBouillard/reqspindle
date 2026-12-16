# M3.6 — Response to the independent specification and design review

Status: author response, for targeted independent closure review. It does not approve anything or alter the review.

| Item | Value |
| --- | --- |
| Reviewed candidate | `27ee43aff05d2088cdbdbca524daf72c9c504138` |
| Reviewed tree | `b669bd423d34868b27424740b084080df04c96c6` |
| `main` at review | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |
| Verdict | `NOT_READY_FOR_G1_G2` |

**The review report is not yet recorded.** The closure instruction refers to a supplied report, but its text was not received by the authoring session and was not found in the repository. It has not been reconstructed. The F-01 to F-04 summaries below come from the owner's closure instruction, not from the report.

## Blocking findings

| Finding | Disposition | Closure evidence |
| --- | --- | --- |
| F-01 Baseline reconciliation and deterministic validation | Addressed | Merge `e940683`; [exact patch](../planning/m3-6-specification.patch); [validation evidence](../verification/m3-6-specification-validation.md) with content identity, tool version, diagnostic, artifact, relationship, policy and coverage comparison, transitions and approval scope |
| F-02 Persistence isolation | Addressed | REQ-355 requires independent preferences per separately hosted portal, including different paths on one origin, and survival across regeneration; TST-333 exercises both. Key construction and versioning stay delegated; permitted storage is unchanged |
| F-03 Document title handling (A5) | Addressed | REQ-349 and TST-327 cover leading headings, preceding content, repeated headings, heading-free documents, inline links and formatting, and anchors; architecture change in the patch; [plan](../planning/m3-6-implementation-plan.md) title rules |
| F-04 Markdown table acceptance criteria | Addressed | REQ-170 states the readability outcome without an absolute no-split promise or a length threshold; TST-137 names representative identifiers; TST-129 aligned |

## Non-blocking recommendations

NB-01 to NB-07: **not dispositioned**. Their content is in the missing report. Their retained verification obligations are likewise not yet incorporated in the plan.

## Changes since the reviewed candidate that the review did not request

The authoring session ran its own separate-context review of `27ee43a` before this instruction arrived. It is not the independent review recorded above. Its corrections are included and should be checked:

- RSP-REQ-181 still required temporary column selection; now amended.
- RSP-REQ-070, 074, 178 and 184 forbade any personal persistence; now amended.
- Wording of TST-142, TST-329 and REQ-352 no longer narrows the storage prohibition.
- TST-135 gained an expected result; REQ-167 says the technical section is collapsed by default; REQ-161 title updated.
- RSP-TST-136 versus the current artifact page is recorded in the plan as a check to make before G3.

## Remaining

1. Record the original report under `docs/reviews/`.
2. Disposition NB-01 to NB-07 and retain their verification obligations.
3. Targeted independent closure review.
