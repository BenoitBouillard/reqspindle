# M3.6 — Targeted independent G1/G2 closure review

2026-12-16. Reviewer: ChatGPT, independently of the proposal author.

Verdict: **READY_FOR_G1_G2**. Blocking findings: 0. Original findings closed: 4/4. Original non-blocking recommendations dispositioned: 7/7.

## Reviewed identity and scope

| Item | Value |
| --- | --- |
| Repository | `BenoitBouillard/reqspindle` |
| Branch | `work-m3.6` |
| Corrected candidate | `3c363a8f812795ebc519171716618be60cee0381` |
| Reviewed tree | `60a10a8c6c9c9ab97d3bc9dc52f1049264447811` |
| Reconciled baseline | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |
| Branch divergence at review | 6 commits ahead, 0 behind |
| Changed files relative to main | 8 added proposal/review/evidence documents |

No product source or canonical approved artifacts were modified by the candidate. This is a targeted closure review of [the original independent review](m3-6-independent-g1-g2-review.md) and [the author response](m3-6-specification-review-response.md), not a repetition of the full review.

## Blocking findings

| Finding | Disposition | Evidence |
| --- | --- | --- |
| F-01 — Baseline reconciliation and deterministic validation | Closed | Baseline reconciled; exact patch applies to approved baseline files; checksum and patched Git tree independently reproduced; lifecycle and approval scope identified. |
| F-02 — Persistence isolation | Closed | REQ-355 and TST-333 require isolation between hosted portals, including separate paths on one origin, and persistence across regeneration at the same location. |
| F-03 — Document title handling | Closed | REQ-349, TST-327, design and plan aligned with A5, preserving authored heading structure, inline content and deterministic anchors. |
| F-04 — Markdown table acceptance | Closed | REQ-170 and TST-137 state the intended readability outcome and representative cases, without an unconditional no-split promise or normative length threshold. |

### Independent patch checks

The reviewer retrieved the baseline files from GitHub and applied the [specification patch](../planning/m3-6-specification.patch) in a temporary environment. Application succeeded. Independently calculated SHA-256: `599a64f8e0ed9db28c65225dd5ec9691967258b09987b852f23c19227b41ee78`. Reconstructed Git tree of the reconciled merge base plus the patch: `ee2e8f6763201353bd2d2e4ccb96f20c8196013d`. Both equal the identities in the [validation evidence](../verification/m3-6-specification-validation.md).

Semantic comparison of the patched YAML confirmed 1 new requirement, 1 new acceptance case, 11 amended requirements, 13 amended acceptance cases, no deleted artifacts, no modification of existing relationships or existing lifecycle states. 

The author's recorded ReqSpindle 0.5.3 validation reports 635 baseline artifacts and 637 proposed artifacts, no errors or warnings, 266/266 assessed requirements covered by definition before and after the draft amendments, and 267/267 in the approval-state simulation. This is definition coverage, not executed test coverage. The tool validation and browser experiments were not independently rerun; the exact validated patch identity was established.

### A5 interpretation

A genuine leading title heading is presented once in the header and omitted from the body and Contents, while preserving meaningful inline content and its anchor. When authored content precedes the first heading, that heading remains at its authored position and in Contents. A heading-free document uses the filename; repeated headings retain deterministic anchors. This interpretation is consistent with the owner's A5 decision and may be confirmed in the combined G1/G2 approval.

## Material changes

- REQ-181 amendment is justified: its former temporary diagnostic column selection conflicts with D4.
- The additional REQ-355 allocation of functional intent to RSP-UC-020 (addresses) is appropriate for preference persistence on diagnostic consultation views.
- REQ-070, 074, 178 and 184 remain unchanged and apply within their respective search, exploration and contextual-navigation scopes; REQ-355 is the narrow presentation-preference exception.
- REQ-167's default-collapsed technical section accords with D2.
- TST-135's retained anchors and exact normalized record verification strengthen the existing contract.
- TST-136 relationship filtering, sorting and navigation remain verification obligations. The noted possible pre-existing discrepancy must be checked before G3 or explicitly dispositioned; no test weakening or automatic acceptance of a deviation is authorized.

## Non-blocking recommendations and retained obligations

All seven original recommendations have been addressed: NB-01 architecture storage exception; NB-02 central REQ-355 exception and TST-142/TST-329 alignment; NB-03 REQ-161 title; NB-04 representative table regression fixtures; NB-05 retained section identifiers; NB-06 mandatory columns and essential diagnostic information; NB-07 Reset retains search/filter behavior.

The verification obligations in section 10 of the original review remain in the [implementation plan](../planning/m3-6-implementation-plan.md). The full review and valid feasibility experiments are not repeated. The table renderer remains generic and token-based; no CSP relaxation is justified. No further blocking issue or owner arbitration was identified.

## Conclusion

**READY_FOR_G1_G2** for the exact reviewed candidate and scoped patch, design and implementation plan. Combined approval is appropriate under the approved simplified engineering process for a simple functional evolution. This review is not an owner approval or an implementation, integration, release or publication authorization.

Review limitations: the Git identities, patch application, checksum, reconstructed tree and YAML impact were independently verified. ReqSpindle CLI validation, browser experiments and product tests were not independently rerun. No product implementation or repository mutation was performed during the review. This archival record preserves the review conclusion after the review was completed.
