# M3.5 — Implementation plan

Status: prepared under the [M3.5 integrated delivery authorization](../reviews/m3-5-implementation-authorization.md); implementation proceeds without a separate plan approval gate. Starting revision `46c5e5364bcae5665c9d3d6d890cf946e5d3ddf9` (tree `63d7b14c16ce1907f2aa7c294abc54a392e47cf9`), branch `work-m3.5`. Design: [M3.5 design contracts](../architecture/m3-5-project-documents.md).

Scope: amended RSP-REQ-345/346/347/348/350 with RSP-REQ-349/351–354 unchanged; verification by the extended RSP-TST-325/326/327/329/330/331/332, RSP-TST-328 and applicable regressions; retained obligations D1–D4. No change to approved requirements, acceptance definitions or statuses; no new engineering IDs; no merge, release, publication or M5.1 work.

## Batches

| # | Batch | Components and files | Requirements / obligations | Targeted verification |
| --- | --- | --- | --- | --- |
| B1 | Configuration 0.5 and successor schemas | `schemas/config-0.5`, report 0.7/0.8, build result 0.6/0.7, normalized input 6/7, identities 6/7, portal data 0.6/0.7; `scripts/m35_derive_schemas.py`; `schema.py` registry | REQ-345, 297; D1, D2 | Schema loading; legacy configurations reject `documents` |
| B2 | Configuration dispatch and document stage | `configuration.py`, `evaluation.py` (`ResolvedConfiguration.documents`), `documents.py` (configuration declarations, order, tier), `engine.py`, `federation`/`federated_build` wiring, `restitution.py`, `federated_report.py`, `cli.py` encoders | REQ-345–347, 350; D1–D3 | Standalone/federated validate; mixed 0.4/0.5; malformed lists; warnings without artifact ID; classification; invariance (TST-325, TST-326) |
| B3 | Generator input, proof, publication | `build.py`, `build_result.py`, `portal/input.py`, `portal/identity.py`, `portal/data.py`, `portal/publication.py`, `federated_build.py` | REQ-354, 083; D2 | Repeat-build equality; proof binding; dirty/untracked ineligibility (TST-331) |
| B4 | Portal projection | `portal/static.py`, `templates/status.html`, `status.css` | REQ-348, 350, 352, 353 | Static assertions for overview section, grouping, absence, page identification, backlinks (TST-327, TST-330) |
| B5 | Browser | `frontend/src/bootstrap.ts`, `app.ts`, `traceability.ts`; rebuilt `portal.js` | REQ-351, 352 | Typecheck, Node tests, byte-reproducible bundle; browser smoke incl. narrow viewport, keyboard, focus, search, root/nested (TST-327–330) |
| B6 | Guide | `guides/engineering-guide.md` | REQ-353 | Installed-guide example check (TST-332 automated part); manual walkthrough prepared |
| B7 | Verification record | `docs/verification/m3-5-implementation.md` | all | Full Python regression, frontend tests, wheel, self-validation |

Automated M3.5 checks live in `tests/m35/` and name the acceptance IDs; browser checks extend the M3.4 smoke pattern in `frontend/test/m35-smoke.mjs`. TST-332 is manual: the guide example is exercised automatically, and a walkthrough is prepared for human execution; it is not reported as executed unless it is.

## Environment and evidence

One environment: local macOS, project `.venv` (Python 3.11.7), installed wheel, Node/npm as recorded, Chrome via Playwright. Final regression on the final candidate: `tests/m2 tests/m3 tests/m32 tests/m4 tests/m5 tests/m34 tests/m35`, frontend typecheck/tests/build reproduction, M3.4 and M3.5 browser smokes, self-validation. Known pre-existing failures (TST-203/TST-206 nodes recorded at M3.4) are reported, not hidden. Evidence records revision, commands, results, skipped checks and limitations.

## Stop conditions

Stop for owner arbitration on any normative change, material deviation from an approved acceptance obligation, or major feasibility or risk issue. Routine choices are recorded in the design or evidence record.
