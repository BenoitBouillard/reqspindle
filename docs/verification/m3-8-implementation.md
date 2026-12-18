# M3.8 implementation and verification

The implementation candidate is `c6d81b5d5a37a8548b358b000fdb80e588bfb495` on `work-m3.8`. The test-only follow-up `5157574b56850ef588c89847e4e3a7c544156e11` adds a federated destination-alias assertion and targets the visible diagnostic row in the existing static smoke. The product wheel applies to both revisions. [G1 approval](../reviews/m3-8-g1-approval.md) · [G2 approval and implementation authorization](../reviews/m3-8-g2-approval.md)

## Implementation

- RSP-REQ-090 uses the existing protected-parent lock and exact staged readback. Replacement admission independently derives the recognized file set from the portal layout, proof and verified projection. The build stages on the destination device outside the source roots, activates by exclusive rename and retains a recoverable backup if restoration fails.
- RSP-REQ-356 adds foreground `reqspindle serve` on loopback. Confined discovery watches standalone and federated inputs. One scheduler coalesces changes and compares inputs across builds. The HTTP service exposes the verified active inventory and preview status. Browser refresh preserves the current URL and presentation preferences.
- CLI help, the README, local development instructions and installed guides describe build replacement, local preview and static hosting.

## Tested environment

macOS 27.2 arm64, Python 3.11.7, Git 2.54.0, Node 26.15.0, npm 11.21.3, Playwright 1.58.2 and Google Chrome 159.0.8154.112. The tested wheel was `reqspindle-0.5.6-py3-none-any.whl`, SHA-256 `46160066f941f1c12a477b40503581e95f38ac9f7bbb802bdc0ea1dcd8ddcc2b`. Tests installed the wheel in a separate local virtual environment using the existing local dependencies.

## Acceptance and regression results

| Obligation | Observed result |
| --- | --- |
| Python regression | `python -m pytest -q -rs tests/m2 tests/m3 tests/m32 tests/m34 tests/m35 tests/m36 tests/m4 tests/m5 tests/m38` on the implementation revision passed 1,359 tests with four skips in 297.54 seconds. Three skips require Windows and one requires an installed v0.3.1 reference interpreter. The added federated alias assertion passed in a targeted rerun. |
| RSP-TST-059 | `tests/m3/test_portal_build.py` and `test_portal_consultation.py` exercise new/empty output, verified regeneration, obsolete artifact and raster removal, diagnostic-only transitions, source and document protection, matching-glob rejection, concurrency, controlled failures, non-clobbering restoration and publication-gate rejection. The rehashed manifest with an unrelated file and the variant at an unbound artifact route both return `OUTPUT_DESTINATION_REJECTED` and preserve the original tree. |
| RSP-TST-233 | Installed v0.3.2 and v0.5.6 both ran validate, rules, policies, build, init, next-id and docs on representative fixtures. An invalid format failed with exit 2. The current build replaced a verified v0.3.2 portal and refused unrelated contents. A verified v0.3.0 portal was also replaced. Current schema and gate assertions run in `tests/m4/test_boundaries.py`. |
| RSP-TST-283 | The three-source fixture in `tests/m5/test_collection.py` verified safe new output and replacement, and refused protected, unrelated occupied and aliased destinations. Existing resource confinement and publication rehearsal covered the escaping media reference. The alias assertion was rerun on the test-only follow-up. |
| RSP-TST-334 | `tests/m38/test_live_preview.py` exercises the installed CLI, port conflicts, watched input edits and provenance, federated availability and declarations, coalescing and follow-up scheduling, diagnostic-only output, stale and initial failure, fresh-build equivalence and cleanup. An independent listening-socket check observed only `127.0.0.1`. |
| RSP-TST-335 | `node frontend/test/m38-smoke.mjs` passed against the installed wheel and Chrome. It exercised refresh of the current path, query and fragment, removed and restored routes, stale recovery, refresh despite a bootstrap failure, preferences, and ordinary nested static hosting with no preview-endpoint or external requests. |
| RSP-TST-064 | `scripts/verify_m3_output.py` accepted the replacement portal produced by an explicitly gated build. |
| Static browser regressions, including RSP-TST-333 | Chrome passed 15 M3.6 and 19 M3.7 smoke groups. The 56-file general portal smoke passed at the HTTP root and `/review/m3` with no external requests. The initial general-smoke attempt found the hidden print-only query summary before the visible diagnostic. The follow-up selector retains the assertion that the visible result contains the diagnostic text. |
| Frontend tests | `npm --prefix frontend run typecheck` passed. `npm --prefix frontend test` passed all 14 tests with local HTTP access enabled. |

Validation of the clean implementation revision using configuration 0.5 returned exit 0. The report contained 51 files, 643 artifacts, valid integrity, compliant policies, complete evaluation and 268/268 assessed direct test-definition coverage. The set of diagnostic identities matched the G1 evidence exactly and was empty.

## Limits

This campaign used Chrome on macOS and exercised controlled activation and restoration failures through fault injection. Native Linux execution and power-loss recovery were outside the campaign. The implementation and evidence await independent G3 review and owner acceptance.

## G3 review corrections

The independent review of `b2bcee68bd0f2ae4bc68db03cac87536485cc70b` identified two blockers. The corrected product and tests are at `c1e93057d4223e42e9ddeeb67d77dde1c03d2c07`.

- **F-01, RSP-REQ-356 / RSP-TST-334.** The monitor resolves the selected project's portal options before source admission or Git inspection. It shares the combined-portal member option selector with `build`. A secondary source's ignored presentation setting no longer suppresses change detection. Tests exercise regeneration with that setting and confirm rejection before inspection when the combined project's applicable options are invalid.
- **F-02, RSP-REQ-356 / RSP-TST-334 / RSP-RSK-007.** The preview selects a temporary parent against the selected project and all current source declarations before any temporary write. The same choice governs Git inspection and staging during preview. If source declarations bring the previous storage location into scope, the service relocates the last verified portal before inspecting the new source. Tests exercise a redirected `TMPDIR` inside standalone and federated sources, unchanged directory timestamps, and a source declaration that makes previously permitted storage unsafe. The new source remains clean and the service avoids a rebuild loop.

The macOS wheel SHA-256 is `80d67bc1ffc792447bc4dba027febbbda16ca1f9b9583ffcb08cab5f0950edc4`. Chrome 159.0.8154.112 passed `frontend/test/m38-smoke.mjs` with that installed wheel. Exact-revision validation returned exit 0 with 51 files, 643 artifacts, 268/268 covered requirements and the same empty diagnostic identity set.

On macOS, all 97 selected current tests passed across `tests/m38`, the M3 build, configuration and consultation tests, M4 boundary tests and M5 collection tests. The invocation also included `tests/integration/test_local_input.py` by mistake. Its 24 failed cases and one Windows skip belong to the historical v0.1.0 contract. The documented current-contract adaptation in `tests/m2/test_regression.py` passed separately with 73 successes and one Windows skip, with loopback access enabled.

Six targeted tests passed in a local Linux aarch64 Docker guest with Python 3.12.10 and Git 2.39.5. The Linux wheel SHA-256 is `e69f367da0a9621eff34d2f5f9d8c8258085cb538f6eb2bf59460a43f16bd978`. Tests ran as an unprivileged user. They exercised verified replacement, same-device staging outside sources, locking, actual exclusive activation, successful restoration after an injected activation failure, and retention of the previous portal when an intervening empty or populated directory blocked restoration. The initial archive gave the fixture a group-writable mode, which the destination guard rejected. The successful rerun extracted it with standard checkout permissions.

The earlier full suite and static browser evidence remain applicable to unaffected behavior. They are bound to their original revisions. The corrections and added Linux evidence await targeted independent closure review.
