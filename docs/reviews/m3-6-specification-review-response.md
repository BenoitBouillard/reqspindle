# M3.6 — Response to the independent specification and design review

Status: author response, for targeted independent closure review. It approves nothing and does not alter the [review report](m3-6-independent-g1-g2-review.md).

| Item | Value |
| --- | --- |
| Reviewed candidate | `27ee43aff05d2088cdbdbca524daf72c9c504138` |
| Reviewed tree | `b669bd423d34868b27424740b084080df04c96c6` |
| `main` at review and reconciled baseline | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |
| Verdict on the reviewed candidate | `NOT_READY_FOR_G1_G2` |

"Patch" below is [the specification patch](../planning/m3-6-specification.patch); "plan" is [the implementation plan](../planning/m3-6-implementation-plan.md).

## Blocking findings

| Finding | Author disposition | Closure evidence |
| --- | --- | --- |
| F-01 Baseline reconciliation and deterministic validation | Addressed | Merge `e940683`; patch; [validation evidence](../verification/m3-6-specification-validation.md): content identity, tool version, diagnostic, artifact, relationship, policy and coverage comparison, transitions and approval scope |
| F-02 Persistence isolation | Addressed | Patch: REQ-355 requires independent preferences per separately hosted portal, including different paths on one origin, surviving regeneration; TST-333 exercises both. Key construction and versioning remain delegated |
| F-03 Document title handling | Addressed, following A5 | Patch: REQ-349, TST-327 and `m3-4-documents.md`; plan title rules covering leading and non-leading headings, repeated headings, heading-free documents, inline links, formatting and anchors |
| F-04 Markdown table acceptance | Addressed | Patch: REQ-170 states the readability outcome with no absolute no-split promise or length threshold; TST-137 names representative identifiers; TST-129 aligned |

## Non-blocking recommendations

| ID | Disposition | Where |
| --- | --- | --- |
| NB-01 Supersede the general storage prohibition in `m3-portal.md` | Accepted | Patch adds one supersession sentence without rewriting the document |
| NB-02 REQ-355 as central exception; align TST-142 and TST-329 | Accepted | Patch: amended persistence clauses refer to REQ-355; TST-142 and TST-329 keep a full storage prohibition apart from that exception |
| NB-03 Amended titles | Accepted | Patch: REQ-161 title. No other amended title became inaccurate |
| NB-04 Representative table regression fixtures | Accepted | Plan, step A2; no experiment repeated |
| NB-05 Keep section identifiers, including absent diagnostics | Accepted | Plan target layout; `#diagnostics` stays present when there are none |
| NB-06 Stored selections cannot hide mandatory or essential information | Accepted | Patch: REQ-355 and TST-333 |
| NB-07 Reset still resets query and filters | Accepted | Patch: TST-333 expected result; plan step B4 |

The verification obligations of report section 10 are retained in the plan's verification strategy.

## Differences from the reviewed scope to check

- **RSP-REQ-181 is now amended.** It required temporary column selection on the diagnostics table, which contradicts D04 and REQ-355. The report does not mention it. This brings the existing amendments to 11 requirements and 13 acceptance cases (the report counted 10 and 13).
- **REQ-070, 074, 178 and 184 are unchanged,** as the report allows. The interim candidate `902a65d` amended them; this is reverted. Interpretation for G1: their prohibitions apply to search, exploration and contextual-navigation state, not to REQ-355 presentation preferences.
- **REQ-355 and TST-333** gained the NB-06 and NB-07 statements.
- **Other refinements** from the authoring session's own review: REQ-352 wording, a TST-135 expected result, and "collapsed by default" in REQ-167.
- **Check before G3:** RSP-TST-136 expects relationship filtering and sorting; no such control was found on the artifact page itself (see plan).

## Open points for G1

1. Under A5, a title heading that stays in place also stays in Contents (author interpretation).
2. The scope interpretation of REQ-070, 074, 178 and 184 above.

Targeted independent closure review of F-01 to F-04 and of these material changes is still required.
