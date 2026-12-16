# M3.4 implementation and verification candidate

Integrated delivery under the [M3.4 authorization](../reviews/m3-4-integrated-delivery-authorization.md),
starting from `7103233809e23cc6a9d0db41079796acc75ebc37`. Scope: RSP-REQ-345–354
and the approved amendments to RSP-REQ-246 and RSP-REQ-152, verified by
RSP-TST-325–332 and the amended RSP-TST-232 and RSP-TST-123. No requirement,
test definition, acceptance criterion or approval status was changed. ADR-014
remains draft/proposed. Independent review and owner acceptance are pending.

Design: [architecture](../architecture/m3-4-documents.md),
[ADR-014](../decisions/adr-014-engineering-documents.md),
[implementation plan](../planning/m3-4-implementation-plan.md).

## Environment and tested revision

Local macOS 27.2 arm64, Python 3.11.7 (`.venv`), Google Chrome 159.0.8154.59
through Playwright, Node 26.15.0 and npm 11.21.3. The product sources (`src/`,
`schemas/`) are identical in commits `8a530ba` and the evidence commit; later
commits change only browser smoke scripts and this record. The installed
candidate is the wheel built from those sources with
`.venv/bin/python -m build --wheel` and
`pip install --force-reinstall --no-deps`
(`reqspindle-0.5.1-py3-none-any.whl`, SHA-256
`ffd85e9581d66b7a2b78d9a518183d6a6ad1cd3a2b260e59388c304fe1839f4f`).
All Python and browser results below used that installed wheel.

## Executions

| Command | Result |
| --- | --- |
| `.venv/bin/python -m pytest -q -rfs tests/m2 tests/m3 tests/m32 tests/m4 tests/m5 tests/m34` | 1,327 collected: 1,321 passed, 2 failed (pre-existing, below), 4 skipped (three Windows-only native semantics, one optional v0.3.1 reference interpreter not supplied). The run collected `tests/m34` before its last fixture additions (exactly-1 MiB document, invalid Mermaid); the next row is the final file. |
| `.venv/bin/python -m pytest -q tests/m34` (final test file) | 9 passed |
| `npm --prefix frontend run typecheck`, `run build`, `test` | Typecheck clean; rebuilt `portal.js` and `icons.svg` byte-identical to the committed assets; 14/14 Node tests passed |
| `RSP_ACCEPTANCE=1`, `RSP_CATALOGUE_PAGES=1`, `RSP_DIAGNOSTIC=1 node frontend/test/portal-smoke.mjs` on fresh `scripts/m3_acceptance_fixture.py` mixed, paginated and clipped portals | All three passed at root and `/review/m3`; zero external requests |
| `RSP_ROUND1=.venv/bin/reqspindle node frontend/test/traceability-smoke.mjs` | Passed: five exact JSON/CSV scopes, four invalid scopes, three repeated closes, both interrupted-load paths |
| `node frontend/test/m34-smoke.mjs <standalone> <federated>` on the `tests/m34` portals | Passed all eight check groups listed below, nested mount, zero external requests, page errors and browser storage |
| `.venv/bin/reqspindle docs --output-dir <dir>` then `--check` | Exported and current; installed Engineering Guide byte-identical to source |
| `.venv/bin/reqspindle validate --project . --format json` | Success, valid, compliant; 633 artifacts, 0 errors, 0 warnings (report 0.3: the baseline declares no documents) |

The historical `tests/integration` directory, outside the adopted inventory,
was also run: 24 failures and one skip, all from the removed `Report` class
and report 0.1 expectations. The same 26 failing node IDs (those 24 and the
two m32 nodes below) fail identically at the starting revision, installed with
`pip install --no-deps --target` and run from a worktree of
`7103233`; the lists were compared by node ID.

## Requirement-linked coverage

| Definition | Observed evidence |
| --- | --- |
| RSP-TST-325 (REQ-345, 346) | `test_325_232_mixed_versions_and_legacy_contracts`: 0.1/0.2/0.3 in one collection with cross-version links and 0.2 `implementation_refs` retained in 0.3; `documents` rejected under 0.1/0.2; shape errors; every kind of `examples/all-types` accepts `documents`; artifact schemas 0.1 and 0.2 byte-identical to `7103233`. `test_325_326_validate_resolution_and_warnings`: YAML-bundle and front-matter declarations, normalized equivalent paths, shared files, absolute, URL, escaping, `.git` and symlink cases. `test_325_331_federated_sources`: two sources with the same logical path stay distinct, cross-source reference is `outside_source`. |
| RSP-TST-326 (REQ-347, 350) | Exact warning set with reasons `missing`, `outside_source`, `unsafe`, `invalid`, `encoding` (BOM, Latin-1), `limit` (1 MiB + 1 byte) and `section_missing`; fixed warning severity, attributed item and file; compliance unaffected. `test_326_invariance_and_classification`: graph, diagnostics, coverage, policies, requirement-to-test and requirement-to-allocation identical to a fixture without documents; fixed rule metadata; policies and waivers naming document codes rejected with `CONFIG_INVALID`; `rules` stays 0.3. `test_326_malformed_and_unreadable`: malformed field is `ARTIFACT_SCHEMA_INVALID`; permission-denied document is `INPUT_UNREADABLE` exit 2. |
| RSP-TST-327 (REQ-348, 349, 350) | `test_327_328_330_portal_documents`: list and tree views include exactly the four selected documents once (including one selected only by a section and one at exactly 1 MiB), no unselected or over-limit content; title fallback to heading or file name; contents, anchors, item Documents sections with section and unavailable reasons, reverse declaring-item links. Browser: TOC keyboard activation with visible focus, direct section URL, tree disclosure by keyboard, narrow viewport without page-level overflow. |
| RSP-TST-328 (REQ-351) | Same test: in-document, cross-document section and item-ID links resolve; bare IDs stay text; missing fragment and unselected document are unavailable text; external link unchanged; artifact Markdown links to a document section resolve. Browser on a nested mount. |
| RSP-TST-329 (REQ-352) and amended RSP-TST-123 (REQ-152) | Browser: header search from overview and detail opens `search/index.html` with the encoded query (including `& = # ? / %`) and All selected; exact ID and path rank first; type and source shown; Documents and Artifacts filters, URL state, reset; unselected term returns 0; result navigation; refinement link opens the unchanged catalogue with the query. `portal-smoke.mjs` header-search helper updated to this amended contract and asserts artifact results agree with the catalogue's. |
| RSP-TST-330 (REQ-353) | Tables, code, valid and invalid Mermaid (failure state with source open), escaped raw HTML, authorized image served from `media/` and enlargeable, unauthorized image omitted with notice, size limit at and above 1 MiB; zero external requests. |
| RSP-TST-331 (REQ-354) | `test_331_provenance_and_publication`: two builds byte-identical; no host path in output; manifest 0.3 and proof v4 bind size, digest and `committed_match`; modified document gives `DOCUMENT_NOT_COMMITTED` and a labelled page under `--allow-dirty`; untracked referenced document has `unknown` provenance and is ineligible; `--require-publishable` rejects. Federated: build 0.5, proof v5, manifest 0.4 with per-source provenance. |
| RSP-TST-332 (REQ-353) | `test_332_guide_example` validates the installed guide example without warnings and checks the documented codes, limits and options. The guide section was read against the implementation and its examples followed (whole/section references, `#café`/`#caf%C3%A9`, confinement, limits, rendering and publication rules): no inaccuracy found. This is the implementer's walkthrough; the manual procedure remains for the human reviewer. |
| Amended RSP-TST-232 (REQ-246) | Mixed 0.1/0.2/0.3 collection in `test_325_232_mixed_versions_and_legacy_contracts`; released M4 authoring tests unchanged and passing. |
| Compatibility (D8) | `test_released_versions_without_documents`: runs without declarations keep report 0.3, build 0.2, manifest 0.1, proof v2, portal data 0.2; full regression unchanged. |

## Findings, deviations and limitations

- Pre-existing, unchanged: `tests/m32/test_empty.py::test_discovery_successor`
  and `tests/m32/test_next_id.py::test_206_git_independence_and_nested_marker`
  fail identically at `7103233` on this macOS host (case-insensitive file system
  and local Git environment); M3.3 recorded the same TST-203/TST-206 failures as unrelated.
- Design adjustment within the authorization: the context-free `rules` command
  keeps rules 0.3 because an approved M4 regression requires it; the document
  rules are published in the document-aware generator catalogue instead.
  Recorded in the architecture, ADR-014 and plan.
- Toolchain: bundles were rebuilt with Node 26.15.0/npm 11.21.3 and the
  unchanged lockfile; the rebuild was byte-identical to the committed assets.
  Superseded by the [owner toolchain decision](../reviews/m3-4-toolchain-decision.md),
  which accepts this evidence and closes review obligation V3.
- Not executed: the M5 federated consultation smoke and the Mermaid lifecycle
  smoke (no scripted fixtures; their code paths are unchanged apart from the
  shared portal-data version check, which the M3.4 federated browser pass
  exercises). Document pages were checked on a nested mount only; their links
  are relative and the static tests assert them. No second platform or browser.
- RSP-TST-332 is a manual procedure; its human execution is pending.
- M5.1 reconciliation obligations are recorded in the architecture §10;
  `work-m5.1` was not modified and no MCP document access is granted.
