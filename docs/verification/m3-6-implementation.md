# M3.6 implementation and verification candidate

Delivery of Lots A and B under the [combined G1/G2 approval](../reviews/m3-6-g1-g2-approval.md) (approval commit `ff4131511560c178c0d8e67fcef7c01dcc2c1efe`). Plan: [implementation plan](../planning/m3-6-implementation-plan.md); decisions: [decision record](../planning/m3-6-decisions.md). Scope: new RSP-REQ-355 and amended REQ-153, 167, 170, 349 and the preference amendments (REQ-119, 159, 161, 164, 181, 185, 352), verified by new RSP-TST-333 and amended TST-038, 123, 124, 128, 129, 132, 135, 137, 140, 142, 146, 327, 329, with the TST-136 obligation. Independent implementation review and the owner G3 decision are pending. Nothing here is self-accepted.

## Candidate

| Commit | Content |
| --- | --- |
| `9fb301b` | Approved specification patch applied unchanged; REQ-355 and TST-333 draft → approved; [baseline validation](../reviews/m3-6-approved-baseline-validation.md) |
| `5a6a1c7` | Lot A (A1–A4): scoped wrapping, Markdown table-cell words, Contents list, overview gap, Provenance heading, row-header alignment; `tests/m36/test_rendering.py` |
| `eb81238` | Lot B (B1–B5): artifact detail single flow, document page, compact navigation and head script, column preferences, Engineering Guide section; `tests/m36/test_pages.py` |
| `755ee44` | Obsolete column selection refinement; browser smoke `frontend/test/m36-smoke.mjs`, fixture `scripts/m36_browser_fixture.py`; smoke updates listed below |
| `ce135aa`, `1c2364d` | Smoke harness updates only (column persistence after reload in `portal-smoke.mjs`; declaring-items disclosure in `m34-smoke.mjs`) |
| `42d9a99`, `b432b6e` | Owner-authorized scope addition: [catalogue rows tinted by lifecycle status](../reviews/m3-6-catalogue-row-tint-authorization.md) (see [below](#scope-addition-catalogue-row-status-tint)) |

The product revision under review is `b432b6eed57dd8be165a432bd6cb8e5a89032cd8` (tree `78d03dbfe1e72b82028e91847d1c7a0704154373`). The results below were first obtained at `755ee445decdc46ad728cb1b041dc6c7a81b5d0d`; the row-tint addition changes only `frontend/src/catalogue.ts`, its bundle and `status.css`, and every automated campaign was rerun at `b432b6e` (see [the scope addition](#scope-addition-catalogue-row-status-tint)). Later commits change only this record. No engineering artifact (requirements, acceptance cases, architecture, configuration) changed after `9fb301b`. No schema, report, configuration or data format changed.

## Environment

macOS 27.2 arm64; project `.venv` Python 3.11.7; wheel built from a clean clone at `755ee44` and installed with `pip install --no-deps --force-reinstall` (SHA-256 `7fa0caac7960aadb2890355f802bf30e03fc5384a6991817e2169116fca327bd`, version string still `0.5.3`, since no release preparation is authorized). The installed package is identical to `src/reqspindle`, except for the `schemas` directory that only the wheel carries. Node 26.15.0, npm 11.21.3, Playwright 1.58.2 driving local Google Chrome 159.0.8154.59. Manual walkthrough in the Claude desktop built-in browser (Chromium) over a local static server.

## Results

| Command | Result |
| --- | --- |
| `.venv/bin/reqspindle validate --project .` | 46 files, 637 artifacts, 0 errors, 0 warnings, 0 infos, 0 waived; integrity valid, compliant |
| `pytest -q -rfs -p no:cacheprovider tests/m2 tests/m3 tests/m32 tests/m4 tests/m5 tests/m34 tests/m35 tests/m36` (installed wheel) | **1,341 passed, 4 skipped, 0 failed** (235.9 s). Skips: three Windows-only tests and the optional v0.3.1 reference interpreter. Includes the 7 `tests/m36` tests. |
| `npm --prefix frontend run typecheck`, `npm --prefix frontend test`, `npm --prefix frontend run build` | Typecheck clean; 14/14 Node tests passed; rebuild leaves the committed bundles unchanged (`portal.js` SHA-256 `e13f874a…0b086cd`, `head.js` `6eefa019…20c0af`), as did two consecutive builds during Lot B |
| `reqspindle docs --output-dir <d>` then `--check` | All three guides `current`; installed Engineering Guide byte-identical to its source |
| `python scripts/m36_browser_fixture.py <empty dir>` then `node frontend/test/m36-smoke.mjs <dir>` | Fresh fixtures (`types-1`, `types-2`, `documents`, `incomplete`) built by the installed wheel; **12 check groups passed** (listed below) |
| `RSP_ACCEPTANCE=1 node frontend/test/portal-smoke.mjs <mixed>` | Passed at the root and `/review/m3` (56 files), no external requests |
| `RSP_CATALOGUE_PAGES=1 … portal-smoke.mjs <paginated>` | Passed (184 files) |
| `RSP_DIAGNOSTIC=1 … portal-smoke.mjs <clipped>` | Passed (54 files) |
| `node frontend/test/m34-smoke.mjs <tests/m34 documents portal> <tests/m34 federated portal>` | **22 check groups passed** (9 at the root, 9 nested, 3 federated, runtime boundaries) |
| `node frontend/test/m35-smoke.mjs <test_327_329_330_portal>/portal <federation>/portal-heading <federation>/traceability-first.json <…>.csv` | **16 check groups passed**, including CLI JSON/CSV parity |
| `RSP_ROUND1=.venv/bin/reqspindle node frontend/test/traceability-smoke.mjs` | Passed: five exact scopes in JSON and CSV, four invalid scopes, three repeated closes, both interrupted-load paths |
| `node frontend/test/mermaid-smoke.mjs <m33 acceptance portal> <cases.json>` | Passed (`scripts/m33_acceptance_fixture.py`, built by the installed wheel); same-origin image retrieval limited to `/authored.png` and `/authored.svg`, external image blocked by CSP, no unexpected request. Same-origin retrieval is the residual risk already accepted for M3.3. |
| `node frontend/test/mermaid-lifecycle-smoke.mjs <m33 BFCache portal>` | Passed: three actual Chrome back/forward cache restorations |
| `node frontend/test/m32-empty-smoke.mjs <zero> <nine> <partial> <diagnostic>` (`tests/m32` RSP-TST-212 outputs) | 8 fixture/mount checks passed (root and `/nested/project`) |

The portal, M3.4 and M3.5 smokes ran on portals generated by the installed wheel, either from the documented fixture scripts or as fresh `pytest` outputs of the regression run above. `RSP_BROWSER_EXECUTABLE` and `CHROME_BIN` named the local Chrome.

### M3.6 smoke check groups

1. 333 defaults with empty storage (expanded navigation, default columns).
2. 333 navigation mode and three table selections restored across navigation, reload and a new browser session, applied before the body is parsed.
3. 333 preferences survive regeneration of the same hosted portal (different generation identifier).
4. 333 portals under `/a/portal/`, `/b/portal/` and `/` of one origin keep independent preferences.
5. 333 reset restores defaults, forgets only that table's selection and still clears search and filters.
6. 333 malformed, unknown and obsolete values are ignored; stored values cannot hide ID, title or mandatory diagnostic columns.
7. 333 pages and controls work without script errors when storage is denied or writes fail.
8. 124 compact mode by pointer and keyboard: every destination reachable with its accessible name, tooltips, current section, distinct Traceability icon, unchanged narrow menu.
9. 135 13 artifact pages of all ten types: single flow, authored values visible outside the collapsed technical section, retained anchors revealed, exact normalized copy, present/absent/incomplete diagnostics.
10. 327 title once with its link and formatting, title anchor, non-leading title kept, filename title, unnumbered Contents, keyboard disclosure and section links, anchors in closed sections.
11. 137/129 identifiers, headings and statuses unsplit; indicator columns compact; prose wraps; table-local scrolling only; no page overflow at 1280 and 375 px.
12. 333 only permitted preferences stored; no cookies, session storage or IndexedDB; no request carries preferences; GET only; no external request or page error.

## Requirement-linked coverage

| Test case | Evidence |
| --- | --- |
| RSP-TST-333 (REQ-355), automated | M3.6 smoke groups 1–7 and 12; `test_355_153_shell_assets` |
| RSP-TST-124 (REQ-153), manual | Smoke group 8; manual walkthrough (below) |
| RSP-TST-135 (REQ-167), manual | Smoke group 9; `test_167_135_artifact_detail`; manual walkthrough of test case, test execution and release pages |
| RSP-TST-327 (REQ-349), automated | Smoke group 10; `test_349_327_leading_title`, `test_349_327_heading_after_content_and_levels`; M3.4/M3.5 smokes (document pages, declaring items, project documents) |
| RSP-TST-137 (REQ-170), automated | Smoke group 11; `test_170_137_*` (short and long words, links, inline code, formatting boundaries, hostile markup, nesting, many narrow columns) |
| RSP-TST-129, automated | Smoke group 11; `portal-smoke.mjs` catalogue columns: after reload the added Interfaces column is kept and the removed Components column stays hidden; Reset restores the defaults (Components shown, Interfaces hidden) |
| RSP-TST-038, 123, 128, 132, 140, 142, 146, 329 (storage exception amendments) | Portal, explorer, M3.4 and M3.5 smokes now assert that storage holds only permitted preference keys (previously: empty); the behaviour under test is otherwise unchanged and passed. Manual walkthrough of overview, catalogue, explorer and search pages: only `reqspindle.v1|<path>|navigation` stored, no cookie or session storage |
| Unchanged regression (TST-060, 122, 136, 143, 326, 328, 330, 332 and the rest) | Full regression and smokes above |

### Manual walkthrough (agent-executed)

Done on fresh `types-2` and `documents` fixtures served over HTTP:

- **Test case** `ALL-TST-001`: the page is a single flow at desktop width, with ID, type, lifecycle, `Milestone: Absent`, tags and the diagnostic summary link in the header. Order: selected diagnostics, description (method, level, steps, expected visible), relationships, then a closed "Source and technical details" section. Keyboard focus and Enter open it, with a visible focus ring, revealing Provenance, Field availability and Normalized record.
- **Test execution** `ALL-EXE-001`, dark scheme: no Milestone in the header (applies only to requirements and test cases). Compact navigation by pointer showed icons, the hover tooltip, the current-section marker and `aria-pressed="true"`, and stored only the navigation key.
- **Release** `ALL-REL-001` at 375 px, dark scheme, with compact mode stored: no page overflow. The narrow "Portal navigation" menu keeps full labels and does not offer the compact toggle.
- **Document pages**, light scheme: "The Guide Title" appears once as the page title, with its link and emphasis. Contents is open and unnumbered with indented hierarchy. "Declaring items (2)" and "Source and provenance" are closed. The tables document keeps identifiers unsplit and wraps prose and long URLs, with no page overflow. The compact preference of `/fx2/types-2/` does not apply to the separate `/fx2/documents/` portal.
- **Overview, requirements catalogue, relationship graph, search** (light scheme, compact rail): readable. The search results page applies the query in its own field with All selected. No page overflow.

Screenshots were reviewed during the session and are not committed.

## Scope addition: catalogue row status tint

Authorized by the project owner on 2026-12-16 ([record](../reviews/m3-6-catalogue-row-tint-authorization.md), `42d9a99`), implemented in `b432b6e`. Rows of artifact catalogues (all artifacts and per type) carry `data-lifecycle` and the existing `lifecycle-*` colour variable. Their background is a 9% tint of the lifecycle colour (20% on hover or keyboard focus) in both themes. The Status column keeps its text, so status is never conveyed by colour alone. RSP-REQ-164 and all acceptance definitions are unchanged.

Rerun at `b432b6e` with a wheel built from a clean clone (SHA-256 `3c98ccc533ad1f784878ec53a8741c0f6f83d75975d6d1765c945a7a0bb49b55`, installed with `--no-deps --force-reinstall`). The environment is otherwise unchanged.

| Check | Result |
| --- | --- |
| Frontend typecheck, Node tests, bundle | Clean; 14/14; two consecutive builds identical (`portal.js` SHA-256 `beec48ea…7cb50`, `head.js` unchanged) |
| Full regression (same command as above) | **1,341 passed, 4 skipped, 0 failed** (249.2 s) |
| M3.6 smoke on fresh fixtures | 12 check groups passed |
| Portal smokes (mixed at root and `/review/m3`, paginated, clipped) | Passed (56, 184 and 54 files); no external requests |
| M3.4 and M3.5 smokes on fresh `tests/m34`, `tests/m35` outputs | 22 and 16 check groups passed |
| Traceability, Mermaid, Mermaid lifecycle and empty-portal smokes | Passed: Round 1; same-origin retrieval limited to the two authored images, external image blocked, no unexpected request; 3/3 BFCache restorations; 8 fixture/mount checks |
| `reqspindle validate --project .` | 0 diagnostics |

**Manual check (RSP-TST-132).** Done on this repository's own portal, generated by `scripts/portal.sh` (approved, draft and obsolete requirements), in light and dark themes:

- The tints are distinct: green for approved, yellow or brown for draft, grey for obsolete, blue for in review.
- On all 50 rows of a page, the tint matches the Status text.
- Contrast stays above 4.5:1 on every tint, resting and hover, in both themes. Light: text ≥ 13.49:1, links ≥ 6.75:1, hover links ≥ 5.77:1. Dark: text ≥ 10.91:1, links ≥ 8.13:1, hover links ≥ 6.2:1. The `in_review` value was measured by temporarily relabelling one row in the page, because the project has no such requirement.
- The explorer edge table and the Diagnostics table carry no tint.

## TST-136 disposition (REQ-168)

History: the artifact detail page has never had inline relationship filter or sort controls. Since `37a0666` (M3.1 I4) it carries `data-relation` attributes only, and the "Explore relationships" action leads to the explorer. M3.6 changes neither the action nor the explorer.

Browser check on the final build (`types-2` fixture):

- The `ALL-REQ-001` page lists 7 related artifacts and has no inline form controls.
- "Explore relationships" opens `graph/index.html?root=ALL-REQ-001` with ALL-REQ-001 as root ("8 unique artifacts and 7 directed edges").
- "Open the visible related artifacts in the catalogue" carries exactly the same 7 IDs.
- Restricting relationship types to `derives_from` gives 2 edges, and the jump becomes `[ALL-REQ-002, ALL-REQ-003]`. Following it shows exactly those two ("2 matches · 13 available").
- Sorting the edge table by relationship type toggles `aria-sort` from none to ascending to descending.

The `portal-smoke` acceptance run adds the explorer acceptance, copy actions and decomposition link checks.

**Proposed disposition:** REQ-168's "existing filtering, sorting and related-catalogue navigation" is satisfied through the explorer reached from the detail action. The behaviour is unchanged by M3.6 and the obligation is met. There is no product deviation. This disposition is for the independent reviewer to confirm.

## Retained obligations (independent review section 10)

| Area | Status |
| --- | --- |
| Artifact fidelity, diagnostics | Smoke group 9 (all ten types; present, absent and incomplete selections); regression |
| Document consultation | Smoke group 10; M3.4/M3.5 smokes; `tests/m36`, `tests/m34`, `tests/m35` |
| Markdown tables | Smoke group 11; `test_170_137_*` |
| Preferences, runtime boundaries | Smoke groups 1–7 and 12; `test_355_153_shell_assets` (head script is an inventoried local asset loaded before the body, with no network API); no Content-Security-Policy line changed in the `src` diff |
| Accessibility | Smoke group 8; manual walkthrough (keyboard, focus, labels, current section, mobile) |
| Mermaid | Mermaid and lifecycle smokes; M3.4 document Mermaid checks |
| Other portal views | Portal smokes (mixed, paginated, diagnostic-only), M3.2 empty-portal smoke, M3.4/M3.5 federated Sources checks, traceability smoke; light and dark in the walkthrough |
| Build and distribution | Bundle reproduction; root and nested hosting in every smoke; regression including generation identity |
| Engineering semantics | Full regression; no evaluation code changed |
| Documentation | Engineering Guide "Portal presentation preferences" matches smoke results (scoped keys, reset, ignored values, unavailable storage) |

## Harness updates (no assertion weakened)

- Storage assertions changed from "empty" to "only permitted preference keys" (`frontend/test/preferences-check.mjs`, used by the portal, explorer, M3.4 and M3.5 smokes), as listed in the plan.
- `portal-smoke.mjs` opens "Source and technical details" before checking normalized-record copy, and expects column selections to persist after reload as amended TST-129 requires (`ce135aa`).
- `m34-smoke.mjs` disambiguates the Contents locator, and opens the declaring-items disclosure before the missing-section backlink assertion (`1c2364d`). The asserted text is unchanged.
- `m35-smoke.mjs` opens the declaring-items disclosure and reads `section[aria-labelledby="referring"]`.

## Findings, deviations and limitations

- **Decision and plan labels collide.** The approval defers the *decision record's* A3 (collapsible large relationship groups), A4 (Search and Traceability control styling) and D08 (padding strategy). The plan's Lot A steps A3 (Contents) and A4 (overview gap, Provenance heading, row-header alignment) were implemented as approved. None of the deferred items was implemented. Relationship detail disclosures predate M3.6, and the new padding values only style new elements (toggle, compact rail, tooltip).
- **A1, `explorer.ts` unchanged.** The explorer edge table already rendered identifiers as artifact-identity links, which the scoped no-wrap rule covers.
- **A4 interpretation, "duplicated Provenance heading".** The records heading that repeated the page title on the Provenance page is omitted when it equals the title. The reviewer should confirm that this matches the intended defect.
- **Column headings.** They are not forced onto one line. Header words are never split (oracle in smoke group 11), and multi-word headings may wrap between words.
- **Obsolete stored selection.** A non-empty stored selection made only of names that are no longer optional columns falls back to the defaults. A stored empty selection (all optional columns hidden) is honoured, and unknown names are ignored. This is a delegated detail within REQ-355's "invalid values are ignored".
- **Not executed:** `m5-smoke.mjs`. It has not been part of a campaign since M3.3, and its fixture recipe is not recorded. Federated Sources pages, source filters and per-source documents are covered by the M3.4 and M3.5 federated groups above. RSP-TST-332's manual procedure was not re-executed: the document authoring syntax, anchors, restrictions and diagnostics it checks are unchanged, `test_332_guide_example` passed in the regression, and the guide's document-page description remains accurate. Document-page presentation was re-walked on fresh fixtures, not reused. **Owner disposition is requested at G3** on whether this suffices for TST-332.
- The legacy `tests/unit` directory fails at import (`Report`). It is outside the established regression set, as in M3.5.
- One supported environment: macOS with Chrome. Firefox and Safari are not claimed. Consultation from `file://` was not exercised.
- An intermediate full regression run had one failure, caused by reinstalling the wheel during the run (the CLI was briefly missing). The final run above was not disturbed.
- **Remaining risks:** the accepted narrow-screen trade-off for prose columns beside identifier columns. Same-origin Mermaid image retrieval, as accepted earlier.

## G3 review handoff

> **Update.** The G3 review of `42b8e2a` returned NOT_READY_FOR_G3 (F-01 to F-03). The corrected product revision is `2c8531e`: see [G3 corrections](m3-6-g3-corrections.md) and the [closure review request](../reviews/m3-6-g3-closure-review-request.md), which supersede the candidate line below.

- **Candidate:** branch `work-m3.6`; product revision `b432b6e`; head as pushed, which adds record commits only.
- **Review scope:** the diff `ff41315..work-m3.6`. Lots A and B against the approved plan and specification; the preference storage design in `frontend/src/preferences.ts` and `frontend/src/head.ts`; the template, CSS and renderer changes; the harness updates above.
- **Evidence:** this record, the [baseline validation](../reviews/m3-6-approved-baseline-validation.md), `tests/m36`, `frontend/test/m36-smoke.mjs`.
- **Items for the reviewer:** the catalogue row tint (owner-authorized addition), the TST-136 disposition, the A4 interpretation, the obsolete-selection rule, the TST-332 and `m5-smoke` non-execution rationale.
- **Not authorized:** G3 acceptance, integration into `main`, release, publication.
