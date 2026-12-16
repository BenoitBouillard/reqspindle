# M3.5 implementation and verification candidate

Integrated delivery under the [M3.5 authorization](../reviews/m3-5-implementation-authorization.md), starting from the approved specification `46c5e5364bcae5665c9d3d6d890cf946e5d3ddf9`. Design: [M3.5 design contracts](../architecture/m3-5-project-documents.md); plan: [implementation plan](../planning/m3-5-implementation-plan.md). Scope: amended RSP-REQ-345/346/347/348/350 (REQ-349, 351–354 unchanged), verified by the extended RSP-TST-325/326/327/329/330/331/332 and RSP-TST-328. No requirement, acceptance definition, approval status or engineering ID was created or changed. Consolidated independent review and owner acceptance are pending.

## Candidate

Product sources and tests at `2ba833ee7a4f8b3f78602e5c7ae99fced4c12ed4` (tree `8bcedf885e1f0c7fa1404e393c2242bffa962132`). Later commits change only verification records. Commits: `183957a` schemas, `a20e448` evaluation/binding/portal, `c027884` browser bundle, `eeb2104` and `653a9ae` guide, `51dcd6e` browser smoke, `460b67d` publication gate test, `2ba833e` schema inventory regression.

## Environment

macOS 27.2 arm64, project `.venv` Python 3.11.7, wheel built from the candidate and installed with `pip install --force-reinstall --no-deps` (SHA-256 `97eac3657098e8185243fd983029644057e410976f3418a5943ff00d28119c4a`, version string still `0.5.2`: no release preparation is authorized), Chrome 159.0.8154.59 through Playwright 1.58.2, Node 26.15.0, npm 11.21.3.

## Results

| Command | Result |
| --- | --- |
| `.venv/bin/python -m pytest -q -rfs tests/m2 tests/m3 tests/m32 tests/m4 tests/m5 tests/m34 tests/m35` at `2ba833e` | 1,334 passed, 4 skipped (three Windows-only, one optional v0.3.1 reference interpreter), 0 failed. |
| Same command at `460b67d` (earlier wheel) | 1,332 passed, 1 failed, 4 skipped. The failure was `test_offline_installed_schema_graph`, an exhaustive inventory of installed versioned schemas that did not list the five new ones; extended in `2ba833e` like M3.4 did for its successors. The assertion that each installed schema resolves offline is unchanged. |
| `npm --prefix frontend ci`, `run typecheck`, `run test`, `run build` | Typecheck clean; 14/14 Node tests passed; two consecutive builds produce the same `portal.js` (SHA-256 `59f68aa0…575585`), which is the committed bundle. Other bundles unchanged. |
| `node frontend/test/m35-smoke.mjs <standalone> <federated>` on the `tests/m35` portals | 14 check groups passed (6 at root, 6 nested, federated, global); zero external requests, page errors and browser storage. |
| `node frontend/test/m34-smoke.mjs <standalone> <federated>` on the `tests/m34` portals | 22 check groups passed (regression of artifact-tier pages, global search, Mermaid controls, federated portal data 0.5, traceability). |
| `.venv/bin/reqspindle validate --project .` | Exit 0, success; 43 files, 634 artifacts, 0 diagnostics; integrity valid, compliant. |
| `reqspindle docs --output-dir <dir>` then `--check` | All three guides `current`; installed guide byte-identical to source. |

Evidence applicability: the two browser smokes ran on portals built by the wheel of `eeb2104`. Product changes since then touch only the Engineering Guide text (`653a9ae`), which no smoke exercises; the bundle, templates and generator are unchanged. `portal-smoke` and `traceability-smoke` were not rerun: the browser change is limited to the accepted portal-data version list and the federated-version check, exercised by both document smokes, and the overview template change is conditional and covered by the M3.5 smoke.

## Requirement-linked coverage (`tests/m35`, browser smoke)

| Definition | Observed evidence |
| --- | --- |
| RSP-TST-325 (REQ-345, 346) | `test_325_326_configuration_declarations`: configuration 0.5 standalone list without artifact references, root-relative and `..` paths, equivalent normalized path deduplicated with an artifact declaration of the same file, inputs unchanged. `test_325_configuration_versions_and_structure`: key rejected under 0.1–0.4 (`CONFIG_INVALID`); malformed lists (string, repeated, blank, non-string, too long, mapping) rejected; 0.5 without the key keeps report 0.5 (artifact tier) or 0.3 (no documents); empty list selects report 0.7. `test_325_327_331_federation`: mixed 0.4/0.5 sources under 0.4 and 0.5 integration configurations, equal logical paths in three sources stay distinct, legacy 0.3 member rejected, `documents` in the integration configuration rejected. Artifact schemas unchanged. |
| RSP-TST-326 (REQ-347, 350) | Configuration warnings `missing`, `invalid` (fragment), `outside_source`, `unsafe` (`.git`, symbolic link), `limit` with `artifact_id: null` and location `reqspindle.yaml`; item warning keeps its artifact attribution. `test_326_invariance_and_classification`: graph, non-document diagnostics, coverage, coverage policy, policy results and compliance, and both traceability matrices identical to a no-document fixture; policies and waivers naming the code rejected while the same shapes are accepted for ordinary rules; unreadable configuration-selected document is `INPUT_UNREADABLE` exit 2. Browser: warnings listed in Diagnostics with "No artifact" and the configuration location in the exact record. |
| RSP-TST-327 (REQ-348, 349, 350) | `test_327_329_330_portal`: overview section with available documents in declared order, deduplicated, and six unavailable entries without links; artifact-only document absent from the section; both catalogue views list each selected document once; project-only page marked with no declaring item; dual-selected page keeps item backlinks including the missing section; no association on item pages. `test_327_overview_absent`: section absent for an empty list and without the key. Federation: grouping by declaring source only. Browser at root and nested mounts: link activation by keyboard with visible focus, narrow viewport without page-level overflow. |
| RSP-TST-328 (REQ-351) | Links from a project document to a section of another included document and to an item resolve (static and browser). M3.4 evidence otherwise reused; behavior unchanged. |
| RSP-TST-329 (REQ-352) | Portal data 0.6 document rows include project-only and dual-selected documents once; browser global search finds unique text, title and path terms, once per source/path, with the Documents filter; unselected term returns 0 results; federated search per source. |
| RSP-TST-330 (REQ-353) | Project document rendering: Mermaid, authorized image served from `media/`, unauthorized image omitted; over-limit document excluded. `test_330_shared_budgets`: one aggregate and count budget consumed in configuration-then-item order, one read per identity. |
| RSP-TST-331 (REQ-354) | `test_331_provenance_and_publication`: byte-identical repeat builds, no host path, proof v6 binding the declarations and manifest 0.3 listing the configuration-selected file once with `committed_match`; modified and untracked project documents give `DOCUMENT_NOT_COMMITTED` and `--require-publishable` rejects. Federated build 0.7, proof v7, manifest 0.4, portal data 0.7. `test_331_federated_publication_gate`: official federated verifier accepts a clean project-tier build and rejects a build/proof version mismatch. |
| RSP-TST-332 (REQ-353) | `test_332_guide_example` validates and builds the installed guide's project-document example without any item declaration and checks the documented terms. The agent dry-ran steps 2 and 4 of the prepared [walkthrough](m3-5-tst-332-walkthrough.md) (exit 0, report 0.7, build 0.6, overview section present). No manual execution: by [owner decision](../reviews/m3-5-tst-332-verification-decision.md), this evidence with the M3.5 browser smoke is accepted as equivalent for the M3.5 step of this candidate. |

## Retained obligations

- D1: configuration 0.5 dispatch and malformed-list classification specified (design C1) and verified above.
- D2: every changed contract versioned (report 0.7/0.8, build result 0.6/0.7, normalized input 6/7, proofs v6/v7, portal data 0.6/0.7); empty-list selection resolved (C5); manifest, rules, policies, traceability and artifact formats unchanged.
- D3: shared budgets, project-only navigation, dual-selection deduplication, missing-section backlinks and source-specific media authorization verified with existing acceptance cases.
- D4: M5.1 reconciliation not performed; obligations recorded in design C10; `work-m5.1` untouched.

## Findings, deviations and limitations

- A stray `src/reqspindle/guides/guides` symbolic link, created by a local setup command, was committed in `a20e448` and removed in `eeb2104`; it never reached a tested wheel after removal.
- The federated build previously skipped sources without artifacts for media and committed-match collection; it now also processes a source that contributes only project documents (design C9). Not exercised by a test: every fixture source declares at least one artifact.
- RSP-TST-332 M3.5 step: equivalent evidence accepted by the owner instead of a manual execution (above). No second platform or browser was used.
- The independent consolidated review and owner acceptance are pending; nothing here accepts the work.
