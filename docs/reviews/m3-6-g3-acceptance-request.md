# M3.6 — final G3 acceptance request

**Date:** 2026-12-16  
**Gate:** G3, acceptance and integration ([engineering process](../engineering-process.md))  
**Status:** accepted by the owner on 2026-12-16, see the [acceptance record](m3-6-implementation-acceptance.md). The text below is the request as submitted.

## Candidate

| Item | Value |
| --- | --- |
| Repository, branch | `BenoitBouillard/reqspindle`, `work-m3.6` |
| Complete candidate | `48dca143dce0d03da910fd8fdbe14ba235ad298a` (tree `7a0f79f7b86b2f35957587bba7428ac69ffaf079`); later commits update this request and its validation record only |
| Catalogue check revision | `0520b1c03a10bd95ff335d67fd6f759514972265` (tree `6e3aec4196f8753cabf70f54fc078be61791be1f`); same product files |
| Product implementation | `2c8531e9d24a7c1970678188163eb9f9b2309510` (tree `feea4e2b0c26243018495ff71d9491a917964bf8`) |
| Approved specification amendment | `b94ffd211c46e458b9ff5d57a9d007bb8648e2d6` |
| Relation to `origin/main` | Candidate 26 commits ahead, 0 behind; the branch head has these records and the history join in addition |

## Scope

M3.6 Lots A and B under the [combined G1/G2 approval](m3-6-g1-g2-approval.md), the [catalogue row tint](m3-6-catalogue-row-tint-authorization.md), and the [REQ-091 amendment](m3-6-f04-owner-amendment.md) with its aligned RSP-TST-060 and RSP-TST-132. Added at the owner's request: the local portal script `scripts/portal.sh` and its documentation (commit `a2a9cd3`, merged by `48dca14`; its rebased copy `c11e1b2`, already on the remote branch, has the same content and was joined without changing any file). It is a development convenience outside the product package.

## Review findings

| Finding | State |
| --- | --- |
| F-01 to F-03, `#records` anchor | Closed by the [independent closure review](m3-6-g3-closure-review.md) |
| F-04 (status by colour alone) | Resolved by the approved narrow amendment and the [accepted temporary deviation](m3-6-f04-disposition.md); the validation that disposition left pending has now [passed](../verification/m3-6-final-validation.md) |

The independent closure review asked for a targeted independent closure check of F-04. The disposition records a reviewer's comparison of the trees, but the final validation and catalogue check were executed by the implementing agent and have not been independently reviewed.

## Verification

- At `48dca14`: validation, policies and coverage repeated with the same results; [portal script verification](../verification/m3-6-final-validation.md#complete-candidate-with-the-local-portal-script) passed, with the observations recorded there.
- At `0520b1c`: [final targeted validation](../verification/m3-6-final-validation.md). 46 files, 637 artifacts, no diagnostics, 267/267 definition coverage; definition changes limited to the amendment; catalogue check passed apart from the accepted deviation.
- Reused at the unchanged product revision: [G3 corrections](../verification/m3-6-g3-corrections.md) and [implementation record](../verification/m3-6-implementation.md) (1,343 passed, 4 skipped, 0 failed; browser smokes).

## Deviations, limitations and residual risks to decide

1. **Test executions default presentation.** Deviation from RSP-REQ-091 and RSP-TST-132, already accepted by the owner, to be closed in M7 ([roadmap](../planning/roadmap.md)).
2. **RSP-TST-332** manual procedure not re-executed. Substitute evidence: unchanged authoring contract, passing `test_332_guide_example`, document pages walked on fresh fixtures.
3. **`m5-smoke.mjs`** not run. Federated Sources pages and filters are covered by the M3.4 and M3.5 federated groups.
4. **Verification scope:** macOS Chrome only; the narrow-screen prose column trade-off and the previously accepted same-origin Mermaid image retrieval are unchanged.
5. **Independent F-04 closure check** not performed on the final validation (see above).
6. **Portal script** not independently reviewed. It also serves the diagnostic portal of an invalid project, and its port check misses a wildcard listener on macOS.

## Decisions requested

1. Accept the M3.6 candidate `48dca14`, including the reuse of earlier evidence.
2. Accept limitations 2 and 3, the residual risks in 4, and the script observations in 6.
3. Waive the independent F-04 closure check, or require it before acceptance.
4. Authorize integration of the candidate and these records into `main`.

This request does not ask for release or official publication, and accepting it would authorize neither.
