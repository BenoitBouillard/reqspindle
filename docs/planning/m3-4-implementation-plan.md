# M3.4 — Implementation plan

Status: prepared under the [integrated delivery pilot authorization](../reviews/m3-4-integrated-delivery-authorization.md); implementation proceeds without a separate plan approval gate. Starting revision `7103233809e23cc6a9d0db41079796acc75ebc37`, tree `9e8587f5bd64fa638589da2dbabc8b162b449636`, branch `work-m3.4`. Design: [M3.4 design contracts](../architecture/m3-4-documents.md), [RSP-ADR-014](../decisions/adr-014-engineering-documents.md) (proposed).

Scope: RSP-REQ-345–354, amended RSP-REQ-246 and RSP-REQ-152; verification RSP-TST-325–332, amended RSP-TST-232 and RSP-TST-123, and applicable regressions. No change to approved requirements or acceptance definitions; no merge, release, publication or M5.1 work.

## Batches

| # | Batch | Components and files | Requirements | Targeted verification |
| --- | --- | --- | --- | --- |
| B1 | Schema 0.3 and successor output schemas | `schemas/artifacts-0.3` and successor schemas (report 0.5/0.6, build result 0.4/0.5, normalized input 4/5 (with the document-aware catalogue), identities 4/5, portal data 0.4/0.5, manifest 0.3/0.4); `schema.py` registry | REQ-345, 246, 297 | Mixed 0.1/0.2/0.3 collection, invalid 0.1/0.2 `documents`, N1 vector, unchanged 0.1/0.2 bytes (TST-232, TST-325) |
| B2 | Document evaluation stage | new `documents.py` (grammar, resolution, confined reads, limits, headings, slugs, warnings); `engine.py`, `evaluation.py`, `federation`/`federated_build` wiring; `rules.py`, `report.py` catalogue and messages; restitution and federated report version selection and policy-only compliance | REQ-346, 347, 350 | Unit tests for grammar/slugs; validate/build on standalone and federated fixtures; classification and non-configurability; graph/matrix/coverage invariance (TST-325, TST-326) |
| B3 | Generator input, proof, publication | `build.py`, `portal/input.py`, `portal/identity.py`, `portal/output.py`, `portal/data.py`, `portal/projection_verification.py`, `build_result.py`, committed-match provenance | REQ-354, 083, 093 | Repeat build byte equality, proof/manifest binding, dirty/untracked publication ineligibility (TST-331) |
| B4 | Portal rendering | `portal/render.py` (heading ids/shift), `portal/static.py` (catalogue list/tree, document pages, item references, link resolution, search page), `templates/status.html`, `status.css`, media scan of documents | REQ-348, 349, 350, 351, 353 | Static HTML assertions; browser checks of catalogue, TOC, sections, keyboard/focus, links at root and nested paths, rendering, media, Mermaid, offline network (TST-327, TST-328, TST-330) |
| B5 | Browser search and data | `frontend/src/{bootstrap,app,search-page}.ts`, rebuilt `portal.js`, icon sprite | REQ-352, 152 | Node unit/smoke tests; browser search from overview and detail, filters, reset, encoding, catalogue unchanged (TST-329, TST-123) |
| B6 | Guide and documentation | `guides/engineering-guide.md`, quick start, README pointer | REQ-353 | Guide walkthrough against implementation (TST-332) |
| B7 | Verification | evidence record and index under `docs/verification/` | all | Full Python regression, frontend tests, wheel install, ReqSpindle self-validation |

Batches are committed separately where practical. Each commit leaves approved artifacts unchanged.

## Verification obligations and environment

One environment: local macOS development machine, project `.venv` (Python 3.11), installed wheel, local Node/npm and Chrome via Playwright as used for M3.3. Deviations of the local Node/npm versions from the documented toolchain are recorded as in M3.3. Automated M3.4 checks live in `tests/m34/` and reference the acceptance IDs; browser checks extend the existing Playwright smoke pattern. TST-332 (manual) is executed by following the guide examples and recording observations. Final regression runs the full Python suite (`tests/`), frontend tests and self-validation on the final candidate; failures reproduced on the starting revision are reported as pre-existing, not fixed or hidden. Evidence records the tested revision, commands, results, skipped checks and limitations; nothing is reported as passed unless executed.

## Stop conditions

Stop and report for owner decision if an approved acceptance obligation requires a material deviation, a normative amendment becomes necessary, or a significant uncovered risk or feasibility blocker appears. Ordinary implementation choices are recorded in the design document or evidence record.
