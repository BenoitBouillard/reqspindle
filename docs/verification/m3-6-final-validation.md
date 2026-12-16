# M3.6 — final targeted validation

**Date:** 2026-12-16  
**Result:** passed, with the owner-accepted F-04 deviation recorded as a deviation, not as a pass.  
**Executed by:** the implementing agent. This is not an independent review.

This record executes the [F-04 validation handoff](../reviews/m3-6-f04-disposition.md#remaining-g3-handoff).

## Identification

| Item | Revision |
| --- | --- |
| Validated candidate | `0520b1c03a10bd95ff335d67fd6f759514972265` (tree `6e3aec4196f8753cabf70f54fc078be61791be1f`) |
| Accepted specification baseline | `9fb301b4afcab996f3daf4ee6b7b0c4f86f9dbbf` |
| Product implementation | `2c8531e9d24a7c1970678188163eb9f9b2309510` |

Between the product revision and the candidate, only files under `docs/` and `tests/acceptance/` changed. `src`, `frontend`, `schemas`, `scripts`, `setup.py`, `pyproject.toml` and `reqspindle.yaml` are unchanged.

Environment: macOS 27.2 arm64; project `.venv` Python 3.11.7 with the installed ReqSpindle 0.5.3, identical to `src/reqspindle` except for the packaged `schemas` directory (and a local `.DS_Store`); Node 26.15.0; Playwright from `frontend/node_modules`; Chrome 159.0.8154.59.

## Deterministic validation

Run on a fresh local clone of each of the two revisions.

| Check | Baseline `9fb301b` | Candidate `0520b1c` |
| --- | --- | --- |
| `reqspindle validate` | Exit 0; 46 files, 637 artifacts, 0 errors, 0 warnings, 0 infos, 0 waived | Same |
| Integrity, compliance, evaluation | valid, compliant, complete | Same |
| Diagnostic identity set | Empty | Empty |
| `reqspindle policies --format json` | Exit 0 | Exit 0; report identical to the baseline |
| `reqspindle traceability --matrix requirement-to-test --coverage` | Exit 0; 267/267 covered, excluded 35 draft and 3 obsolete | Same; the only report difference is the source commit |

The `validate --format json` reports differ only in the source commit and in four definition fields: the RSP-REQ-091 description, the RSP-TST-060 expected result, and the RSP-TST-132 steps and expected result. A separate comparison of the artifacts declared in the repository's YAML files (647 entries in 38 files, including files outside this project's collected set) found the same three changed artifacts and no added or removed ID. No lifecycle status or relationship changed. The changes are those of the [approved amendment](../reviews/m3-6-f04-owner-amendment.md).

Coverage counts definition links. It does not report executed tests.

## Targeted catalogue check (amended RSP-TST-132 oracle)

Portals were generated from the candidate clone with `scripts/m36_browser_fixture.py` by the installed package. The `types-2` portal, which has all ten artifact types, was served over HTTP on the loopback address and driven in Chrome by a session-local Playwright script (SHA-256 `fd8f134ef5d7e43c2440981478a5d5c8a5efbb5fbcf1d65e2e7b13b54760f553`, not committed).

For the unified catalogue and the ten per-type catalogues, at 1280 px, in light and dark themes (22 combinations):

1. Read the default columns, the row tint and, where present, the Status text of every row.
2. Explicitly hide Status, check that the tint remains, reload, and check that the column stays hidden and its checkbox unchecked.
3. Reset, check that the default columns return, reload, and check them again.

| Observation | Result |
| --- | --- |
| Unified catalogue and nine per-type catalogues | Status shown by default, its text matching each row's lifecycle, before the explicit hide and after Reset. **Passed** |
| Explicit hide, reload | Status stays hidden; supplementary tint remains, as REQ-091 permits for an explicit choice. **Passed** |
| Reset, reload | Default columns restored in all 22 combinations. **Passed** |
| Test executions catalogue | Default columns are ID, Title, Outcome, Execution date and Test case. Rows are tinted without a textual lifecycle status, before any user choice and again after Reset. **Owner-accepted deviation; the default-status oracle is not met** |
| Page errors and external requests | None |

The fixture has one test execution. Text/background contrast was not measured again; the earlier [row tint evidence](m3-6-implementation.md#scope-addition-catalogue-row-status-tint) applies to the unchanged style sheet. The keyboard, narrow-screen, pagination and link parts of RSP-TST-132 were not repeated.

## Reused verification

The product revision is unchanged, so these results from the [G3 corrections record](m3-6-g3-corrections.md#verification-at-2c8531e) are reused and were not executed again: 1,343 passed, 4 skipped, 0 failed; frontend typecheck, 14 Node tests and reproducible bundles; 15 M3.6 smoke check groups; portal, M3.4, M3.5, traceability, Mermaid and empty-portal smokes. They do not cover the amended wording of RSP-TST-060 and RSP-TST-132; the catalogue check above covers the added TST-132 steps. No additional TST-060 execution was made for its added exception.

## Limitations

- Test executions default presentation: accepted deviation from RSP-REQ-091 and RSP-TST-132, to be closed in M7.
- RSP-TST-332 manual procedure not re-executed; `m5-smoke.mjs` not run. Both await the owner's decision.
- Chrome on macOS only. Firefox, Safari and `file://` consultation of preferences are not claimed. The legacy `tests/unit` directory is outside the regression set.
- The implementing agent produced these results. The F-04 closure has had no independent review of them.
