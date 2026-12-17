# M3.7 — Implementation and verification evidence

Status: implementation evidence for independent G3 review. It accepts nothing, merges nothing and does not authorize release or publication. The product version stays 0.5.4 (`pyproject.toml` unchanged); target v0.5.5 is a release decision.

## Identity

| Item | Value |
| --- | --- |
| Approved starting revision | `c623cf3c5208ba91a1287ae627ee801980df7dcc` (approved REQ-167 / TST-135 amendments applied) |
| Implementation commit (the tested product tree) | `202e7b222e2c6c4e27b8e70d0e5375931ca04e6c` on `work-m3.7`; this evidence record is added in a following commit that changes no product file |
| Authorization | [Combined G1/G2 approval](../reviews/m3-7-g1-g2-approval.md); [decisions](../planning/m3-7-decisions.md); [independent review](../reviews/m3-7-independent-g1-g2-review.md) |
| Environment | macOS 27.2 arm64, Python 3.11.7, Node 26.15.0, npm 11.21.3, Playwright 1.58.2, Google Chrome 159.0.8154.59 (local installation, driven by Playwright) |
| Installed package | Wheel `reqspindle-0.5.4-py3-none-any.whl` built from the implementation tree, SHA-256 `b2e4f8044f76432edd0412a1d87b6d85ee229cffe914e75910a23d6051136097`, installed with `--force-reinstall` into `.venv` |
| Bundles | `portal.js` SHA-256 `63a7e7c4c30055be12849abaf2c393904e2bde8f2d3e8c584eea0d86f09c96f8`, `head.js` `5aeb5ddac9883e4401caa95c15bf8c36b7a59dc3f4f814aba9c1fdd574d02710`. `npm run build` run twice from the same sources produced identical bytes; the other generated assets (`icons.svg`, notices) did not change. `npm ci` was not rerun (the locked `node_modules` was reused) |

No dependency, data format, requirement, test ID or schema was added. No icon was added (existing local sprite symbols only).

## What changed

| Decision | Implementation |
| --- | --- |
| D04 | `status.html`: the header summary is a plain `<span id="diagnostics">No selected diagnostics</span>` when the diagnostic population is complete and the artifact has none; the section (and its Explore link) is rendered only when diagnostics exist or the population is incomplete, where the linked header summary and completeness warning are unchanged. |
| D02 | `controls.ts` `selectionChips` (shared) builds one removable label per selected facet value; `catalogue.ts` and `health-table.ts` call it from their existing draw path and remove through the existing `state.facets`, `restoreControls`/`restoreFilters` and `apply` paths (page reset, URL, history, search, sort, grouping and column preferences are untouched). Labels sit directly under the toolbar so they stay visible while the Filters disclosure is closed (interpretation of "under the existing Combine filters control"). Applies to all catalogues and the diagnostics, rules and waivers tables. |
| D01 | `app.ts` tallies the associated diagnostic records per artifact (not the independent severity/outcome facets, F-02); `catalogue.ts` renders one indicator beside the ID link (outside the link). Highest active severity (no outcome or `violated`), else unavailable severity/outcome or incomplete population → question mark, else waived-only → waiver icon, else complete empty → check. Complete means `diagnostics_complete` and no portal loading limit. Accessible name and tooltip state the highest severity and all counts and the incomplete-population limitation. |
| D03 | One `Print / PDF` button, added to the shared header by `head.ts` on every page, calls `window.print()` only. `status.css` `@media print` hides header, sidebar, navigation (except document Contents and the catalogue's "Page x of y"), breadcrumbs, toolbars, action rows, pagination and graph controls, forces the light scheme, lets tables, code and diagrams use the page width, repeats table headers, prints the search text (`.print-scope`), the filter labels (without their remove icon) and a short text label beside each indicator. Closed disclosures stay closed. |

## Verification results

All results below were observed in this session at the revision above unless marked reused.

| Check | Result |
| --- | --- |
| Frontend typecheck | Clean |
| Frontend Node tests | 14 passed, 0 failed |
| Python regression `tests/m2 m3 m32 m4 m5 m34 m35 m36` against the installed wheel | **1,343 passed, 4 skipped, 0 failed** (236.5 s). The count equals the M3.6 baseline; the four skips are the same platform/reference skips |
| `tests/m36/test_pages.py` (V-01) | Updated static assertions for the complete-empty case (unlinked summary, fragment kept once, no section, no Explore link) pass |
| `m36-smoke` (M3.6 acceptance, final state, fresh fixtures) | 15 check groups passed. The artifact check group (all ten types) was updated for the amended TST-135 and passes |
| `portal-smoke` mixed, paginated and clipped portals | Passed: 56, 184 and 54 files (same as M3.6); no external request |
| `m37-smoke` (new; Chrome over loopback HTTP, fixtures from `scripts/m36_browser_fixture.py` + `scripts/m37_browser_fixture.py`) | 19 check groups passed, listed below |
| `reqspindle validate/policies/traceability` on the engineering baseline | See next section |

`m37-smoke` groups, each against an independent oracle (the `reqspindle validate` report, the URL state or static page content, not the code under test):

- **D01:** 141 rows of the All artifacts catalogue and all ten specialized catalogues show the expected state (error, warning, information, waived-only, complete-empty); ID link text and cell text remain the exact ID; each state has a distinct icon (shape, not colour alone); mixed waived-and-active, error and waived-only accessible names and counts; incomplete population (`incomplete` fixture, 1,000 of 1,004 diagnostics): no green check or waiver-only icon, never more than the report knows, limitation stated; contrast at least 3:1 for all six states in light (minimum 4.6) and dark (7.2) themes; pinned and default columns and no new persisted state.
- **D02:** removal of one of several values of a facet (page reset, other values, other facet and query kept, result equal to loading the remaining URL, back/forward restore); keyboard removal with focus moving to the neighbouring label, then to Filters; removal of the only value drops its facet; sort and column preference kept; Reset clears everything; an unavailable restored value is labelled and removable; diagnostics, rules and waivers tables.
- **D04 / V-02:** complete empty, complete populated, waived-only, incomplete without records, incomplete with records; direct entry on `#diagnostics`.
- **D03:** keyboard activation of Print / PDF calls the print function once; print-media inspection and generated A4 PDFs for the overview, an artifact, a filtered paginated catalogue (page 2 of 3, four PDF pages), a health view, the incomplete health view, a document with tables and a rendered Mermaid diagram, a document with a wide title image and the exploration page: header, sidebar, breadcrumbs, toolbar, actions, pagination buttons and graph controls absent; light scheme; no horizontal overflow; heading, query, filters, counts, current page, indicator labels and completeness statement present; URL, local storage and disclosure state unchanged by printing.
- No page overflow at 375 px with the print action, indicators and filter labels; no script error and no external request in the run.

First pages of the generated PDFs were inspected as images (artifact, catalogue, document, exploration).

## Engineering baseline validation

ReqSpindle 0.5.4 (installed wheel) on the approved starting revision `c623cf3` (clean clone) and on the implementation tree:

| Measure | `c623cf3` | Implementation |
| --- | --- | --- |
| validate, policies, traceability exit codes | 0, 0, 0 | 0, 0, 0 |
| Diagnostics | none | none (identity sets equal) |
| Artifacts, files, coverage | 638, 47, 267/267 | identical (full coverage and graph objects equal) |
| Policies and policy results | | identical |
| Traceability report | | differs only in `workspace` clean→dirty at the time of the run |

No artifact, ID, lifecycle status or relationship changed; no approval status was changed by this implementation.

## Obligations

| ID | Disposition |
| --- | --- |
| F-02 | Per-record tally (see D01); records with an outcome other than `violated`/`waived` or an unknown severity count as unavailable. |
| F-03 | Shared action in the common header, present on every page. |
| V-01, V-02 | Superseded M3.6 assertions updated only for the complete-empty case; the populated and incomplete cases are asserted in `m36-smoke` and `m37-smoke`. |
| V-03 | Covered by `m37-smoke` D01 groups. |
| V-04 | Covered for Chrome print media and PDF output; see limitations for the exploration canvas. |
| V-05 | Covered by `m37-smoke` D02 groups. |
| V-06 | TST-040, 122, 124, 129–132, 135–137, 142–146, 327, 333 regressions: the full Python suite, `m36-smoke` and `portal-smoke` above. |

## Limitations and open observations

- **Exploration canvas (V-04):** the graph prints as currently displayed, clipped to the printable width; nodes outside the viewport are not printed and no refit is forced, because that would change screen state. The textual alternatives ("Visible artifacts", "Exact directed edges") print only if the user has opened them. Not a requirement failure by the decisions record; submitted for G3 disposition.
- Browser coverage is Chrome on macOS. Print checks use Chrome's print media emulation and `page.pdf()`; the native print dialog and Firefox/Safari printing were not exercised. PDF text was not extracted (no PDF text tool); content checks are made on the print-media DOM, plus image inspection of first pages.
- The indicator's explanation is the accessible name and the hover tooltip; keyboard-only sighted users get the icon shape and, in print, a text label. No legend was added.
- A static artifact page lists a waived diagnostic by severity without its outcome; this is existing behavior and not changed.
- Other smokes (M3.4 and M3.5 documents, traceability, Mermaid lifecycle and controls, empty portals, `m5-smoke`) were not rerun. M3.7 does not touch those components; shared changes are scoped (print-only CSS, new indicator and filter-label rules, one added header button). `traceability-smoke` was started without its arguments and produced no result, so none is claimed. `npm ci` and Firefox/Safari were not run.
- The local ReqSpindle footer in screenshots shows the installed package version at the time of each build; the final regression ran against the 0.5.4 wheel.
- The M3.7 smoke depends on `CHROME_BIN` and two fixture scripts; it is not part of the Python suite.

## Post-review corrections (owner walkthrough)

After the evidence above, the owner reported three print/layout issues; they were corrected without changing any requirement or test definition:

- Long Combine filters lists overflowed (a legacy `#interactive fieldset` rule overrode the grid): the filters list wraps again (`status.css`).
- Printed diagrams: the "Diagram source" disclosure is omitted; diagrams print whole at 70 % of their natural size, shrunk further only to fit the page width, without screen zoom or pan or minimum height (`status.css`).
- Diagrams not yet scrolled into view were not drawn when printing: the Print / PDF action now draws every pending diagram before opening the print dialog, and `beforeprint` starts the drawing for ordinary browser printing (best effort: the browser does not wait) (`head.ts`, `diagrams.ts`).

Re-verified after these changes: typecheck, 14 Node tests, bundle rebuild, and `m37-smoke` (19 groups, including a new check that off-screen diagrams are drawn before the print call). Checked on a temporary requirement with a small, a long and a tall diagram (since removed): A4 PDF geometry and images. The Python regression, `m36-smoke` and `portal-smoke` were **not** rerun after these changes (the first result tables above refer to the implementation commit `202e7b2`). Limitation: diagrams print with the colours of the active theme (dark theme prints dark-themed diagrams).

## Reproduce

```bash
npm --prefix frontend run typecheck && npm --prefix frontend run test && npm --prefix frontend run build
wheel_dir=$(mktemp -d "$PWD/build/wheel-dev.XXXXXX")
.venv/bin/python -m build --wheel --outdir "$wheel_dir"
.venv/bin/python -m pip install --force-reinstall "$wheel_dir"/*.whl
.venv/bin/python -m pytest -q tests/m2 tests/m3 tests/m32 tests/m4 tests/m5 tests/m34 tests/m35 tests/m36
fixtures=$(mktemp -d); rmdir "$fixtures"
.venv/bin/python scripts/m36_browser_fixture.py "$fixtures" && .venv/bin/python scripts/m37_browser_fixture.py "$fixtures"
CHROME_BIN="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" node frontend/test/m36-smoke.mjs "$fixtures"
CHROME_BIN="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" node frontend/test/m37-smoke.mjs "$fixtures" [pdf-output-directory]
```

## Readiness

Ready for independent G3 review of the implementation commit above. Decisions needed from the owner at G3: disposition of the exploration-canvas print limitation, and acceptance of the Filters label placement outside the closed disclosure.
