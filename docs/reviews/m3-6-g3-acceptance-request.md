# M3.6 — final G3 acceptance request

**Date:** 2026-12-16  
**Gate:** G3, acceptance and integration ([engineering process](../engineering-process.md))  
**Status:** pending the owner's decision. Nothing here is self-accepted.

## Candidate

| Item | Value |
| --- | --- |
| Repository, branch | `BenoitBouillard/reqspindle`, `work-m3.6` |
| Validated candidate | `0520b1c03a10bd95ff335d67fd6f759514972265` (tree `6e3aec4196f8753cabf70f54fc078be61791be1f`); later commits add this request and its validation record only |
| Product implementation | `2c8531e9d24a7c1970678188163eb9f9b2309510` (tree `feea4e2b0c26243018495ff71d9491a917964bf8`) |
| Approved specification amendment | `b94ffd211c46e458b9ff5d57a9d007bb8648e2d6` |
| Relation to `origin/main` | Candidate 23 commits ahead, 0 behind at the time of this request |

Not part of the candidate: commit `a2a9cd3` (`scripts/portal.sh` and its local-development note), which exists only on the owner's local `work-m3.6` and is not pushed.

## Scope

M3.6 Lots A and B under the [combined G1/G2 approval](m3-6-g1-g2-approval.md), the [catalogue row tint](m3-6-catalogue-row-tint-authorization.md), and the [REQ-091 amendment](m3-6-f04-owner-amendment.md) with its aligned RSP-TST-060 and RSP-TST-132.

## Review findings

| Finding | State |
| --- | --- |
| F-01 to F-03, `#records` anchor | Closed by the [independent closure review](m3-6-g3-closure-review.md) |
| F-04 (status by colour alone) | Resolved by the approved narrow amendment and the [accepted temporary deviation](m3-6-f04-disposition.md); the validation that disposition left pending has now [passed](../verification/m3-6-final-validation.md) |

The independent closure review asked for a targeted independent closure check of F-04. The disposition records a reviewer's comparison of the trees, but the final validation and catalogue check were executed by the implementing agent and have not been independently reviewed.

## Verification

- New at `0520b1c`: [final targeted validation](../verification/m3-6-final-validation.md). 46 files, 637 artifacts, no diagnostics, 267/267 definition coverage; definition changes limited to the amendment; catalogue check passed apart from the accepted deviation.
- Reused at the unchanged product revision: [G3 corrections](../verification/m3-6-g3-corrections.md) and [implementation record](../verification/m3-6-implementation.md) (1,343 passed, 4 skipped, 0 failed; browser smokes).

## Deviations, limitations and residual risks to decide

1. **Test executions default presentation.** Deviation from RSP-REQ-091 and RSP-TST-132, already accepted by the owner, to be closed in M7 ([roadmap](../planning/roadmap.md)).
2. **RSP-TST-332** manual procedure not re-executed. Substitute evidence: unchanged authoring contract, passing `test_332_guide_example`, document pages walked on fresh fixtures.
3. **`m5-smoke.mjs`** not run. Federated Sources pages and filters are covered by the M3.4 and M3.5 federated groups.
4. **Verification scope:** macOS Chrome only; the narrow-screen prose column trade-off and the previously accepted same-origin Mermaid image retrieval are unchanged.
5. **Independent F-04 closure check** not performed on the final validation (see above).

## Decisions requested

1. Accept the M3.6 candidate `0520b1c`, including the reuse of earlier evidence.
2. Accept limitations 2 and 3, and the residual risks in 4.
3. Waive the independent F-04 closure check, or require it before acceptance.
4. Authorize integration of the candidate and these records into `main`.

This request does not ask for release or official publication, and accepting it would authorize neither.
