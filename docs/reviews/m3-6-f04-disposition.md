# M3.6 — F-04 owner disposition and validation handoff

**Date:** 2026-12-16  
**Disposition:** F-04 resolved by approved narrow specification amendment and accepted temporary deviation; final deterministic validation pending.

## Exact scope and authority

| Item | Revision |
| --- | --- |
| Product implementation (unchanged) | `2c8531e9d24a7c1970678188163eb9f9b2309510` |
| Previously reviewed correction candidate | `b6f9ae008b4c5609da238dc53a9a78fc31136ee8` |
| Approved F-04 specification amendment | `b94ffd211c46e458b9ff5d57a9d007bb8648e2d6` |
| Amendment tree | `44793827821c31db65b8caa9e662fdf93e102f41` |

The project owner approved the explicit user-choice exception to REQ-091 and its corresponding acceptance alignment in [the amendment record](m3-6-f04-owner-amendment.md). After the exceptional default layout of the Test executions catalogue was identified, the owner noted that the full Test executions functionality has not yet been implemented. The roadmap confirms that M4 establishes definition coverage, while M7 delivers execution evidence and assessment. The owner accepted the proposal to defer the catalogue default decision to M7 and keep the code unchanged, replying **"on fait cela et on valide"**.

### Accepted temporary deviation

- Scope: only the specialized Test executions catalogue's default lifecycle presentation. Outcome and lifecycle status have distinct meanings; Outcome is not a substitute status label.
- Existing artifact catalogue support and generic row tints remain unchanged. The catalogue may therefore communicate lifecycle status solely through colour when the default omits Status, even without an explicit user choice.
- This is an accepted deviation against the default-presentation obligation of REQ-091 and the corresponding TST-132 oracle. It is not a passing result, and it does not extend the approved general exception to default omissions.
- Review the default/non-colour cue and close this deviation in M7 before accepting the full test-execution consultation and assessment functionality. The roadmap now records that obligation. No new M3.6 product change, mandatory column, icon or change to the meaning of Outcome is authorized.

F-01 to F-03 and the records anchor remain closed as recorded in [the independent closure review](m3-6-g3-closure-review.md). No other accessibility or engineering obligation is relaxed.

## Targeted repository review and evidence reuse

The reviewer compared the Git trees of the exact corrected product revision and amended candidate:

- Identical 46 collected artifact source paths; only `docs/requirements/m3.yaml`, `tests/acceptance/m3.yaml` and `tests/acceptance/m3-1.yaml` changed among those paths.
- The project configuration and all product source, frontend and schema blobs and paths are unchanged.
- The earlier recorded local PyYAML check established that only the REQ-091 description, TST-060 expected result, and TST-132 steps and expected result changed; all artifact IDs, lifecycle states and relationships were unchanged.
- The exact catalogue layout confirms Status is a default in the unified and nine specialized catalogues but not Test executions. The catalogue row renderer applies the lifecycle tint even when Status is hidden. These are precisely the user-choice exception and accepted deviation described above.
- Previous verification at the identical product revision remains applicable: 1,343 passed, 4 skipped, 0 failed; 15 M3.6 browser smoke groups; other portal and Mermaid regressions; no diagnostics at that revision. See [G3 correction evidence](../verification/m3-6-g3-corrections.md) and [implementation evidence](../verification/m3-6-implementation.md). The existing evidence is not re-labelled as a new execution or as a pass for the deviating Test executions default.

**Validation limitation:** ReqSpindle is not installed in the reviewer environment and direct Git retrieval failed at TLS certificate validation. Full ReqSpindle deterministic validation of the amended definitions and a targeted amended-oracle catalogue check have not been independently executed. The Git tree comparison and YAML evidence are not substitutes for the full validation commands.

## Remaining G3 handoff

No further product implementation or redesign is needed for F-04. Run the bounded final checks on the branch that incorporates this record:

1. With ReqSpindle 0.5.3, validate the exact candidate and compare with the accepted specification baseline: 46 collected files, 637 artifacts, stable diagnostic identities (empty baseline), policy compliance and requirement-to-test coverage (267/267 baseline); verify that changes to definitions are restricted to the approved amendment, with no identity, lifecycle or relationship changes.
2. Reuse the unchanged product verification; perform a brief targeted catalogue check only where needed for the amended TST-132 oracle (normal defaults, explicit hide, persisted selection and reset). Record Test executions as an owner-accepted deviation, not a pass against the default-status oracle. No full regression rerun is necessary merely for this documentation/specification amendment.
3. Record the exact validation and verification revision, the result, and any remaining limitations. Confirm whether the retained TST-332 manual procedure and m5-smoke limitations are accepted by the owner at G3.

This records the owner's F-04 disposition and request for validation. It does not infer a final G3 integration authorization, nor a release or official publication authorization, from that statement.
