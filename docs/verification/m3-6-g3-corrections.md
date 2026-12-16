# M3.6 G3 review corrections

Targeted corrections after the independent G3 review of candidate `42b8e2aec4bfd6ccc65c509da3ccdd0d53587134` (verdict NOT_READY_FOR_G3). The review report was supplied to the implementer with the correction request and is not stored in this repository. The findings are recorded below as stated in that request. Only F-01 to F-03 and the `#records` anchor were addressed. The reviewer accepted the TST-136 disposition, the generic duplicate Provenance heading correction and the obsolete-column fallback. The TST-332 and `m5-smoke` execution limitations remain as documented for the G3 disposition ([implementation record](m3-6-implementation.md#findings-deviations-and-limitations)).

**Corrected candidate:** product revision `2c8531e` (tree `feea4e2b0c26243018495ff71d9491a917964bf8`). No requirement, acceptance definition, architecture text or approval status changed, and no normative conflict was found.

**Not covered by the G3 review:** the reviewed candidate predates the [owner-authorized catalogue row tint](../reviews/m3-6-catalogue-row-tint-authorization.md) (`42d9a99`, `b432b6e`, evidence in `020815f`). The tint is part of the corrected candidate and needs review in the closure review.

## Findings and corrections

| Finding | Cause | Correction | Files |
| --- | --- | --- | --- |
| **F-01** Preferences not current after back/forward cache restoration | The head script and tables read storage only at load. A page restored from the cache kept the navigation mode and column selection it had when it was left, even if another page changed them. | On `pageshow` with `persisted`: `head.ts` reapplies the stored navigation mode (attribute and `aria-pressed`). The catalogue and health tables reread their stored column selection, then update the column checkboxes, the header and the rows. URL state, the search query, filters and storage keys are untouched. | `frontend/src/head.ts`, `catalogue.ts`, `health-table.ts`, bundles |
| **F-02** Responsive regressions from the new wrapping rules | M3.6 replaced the inherited `overflow-wrap: anywhere` on `main` with `break-word` and kept identifiers on one line. `break-word` does not reduce an element's min-content width, so a long unbreakable string in a flex or grid item widened the page. Images inside a promoted `h1` were not constrained. | Outside tables, an identifier is an atomic inline box capped at the line width, breakable anywhere: short identifiers move whole to the next line and are never split. Inside tables, identifiers stay on one line and the table scrolls within its region (unchanged). Breadcrumb items, `icon-label` texts and diagnostic entries on detail pages can shrink and wrap only when longer than the line. Health-table cells regain their pre-M3.6 `anywhere` wrapping. Artifact catalogue cells keep `normal`. `h1 img` is capped at the heading width. | `status.css` |
| **F-03** Mixed heading structures skipped levels | A uniform shift used the minimum remaining level. For `# A / ## B / # C`, the title A was promoted, then B rendered as h3 and C as h2: a skip from h1 to h3. | Each displayed heading renders at 2 + its depth in the authored outline, the same stack rule that nests Contents, capped at h6: `# A / ## B / # C / ### D` gives h2, h2, h3. Anchors come from the unchanged `documents.headings`. Artifact Markdown keeps its fixed shift. An authored jump (H2 to H4) now renders one level deeper rather than two, which matches the architecture: "without introducing a skipped level". | `portal/static.py`, `portal/render.py` |
| `#records` anchor | The duplicate listing heading omitted when equal to the page title carried `id="records"`. | The listing section carries `id="records"` when its heading is omitted. | `templates/status.html` |

The F-02 scope was set by a scan of every generated page of the M3.6 fixtures (documents, all types, incomplete diagnostics) at 375 and 1280 px over `file://`. Besides the long identifier and the title image, the scan found two more overflows at 375 px:

- the long diagnostic code `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` on a detail page (42 px);
- the Diagnostics pages (45 and 114 px).

The same fixture projects built with the pre-M3.6 sources (`ff41315`) had no such overflow, so these are regressions with the same cause, corrected as described above. After the corrections, the scan reports no page overflow at either width.

## Tests added or changed

- `tests/m36/test_pages.py`:
  - `test_349_327_mixed_heading_levels`: the mixed structure, an authored jump, and no skipped level after the title on every document page.
  - `test_records_anchor_retained`.
  - The fixture gains `mixed.md` and `jump.md`.
- `scripts/m36_browser_fixture.py`: adds a mixed-heading document, a document whose title starts with an authorized 2400 × 160 px PNG, and a requirement with a valid 130-character identifier (`DEMO-REQ-1` followed by 120 zeros) linked to `DEMO-UC-001`.
- `frontend/test/m36-smoke.mjs`:
  - **F-01 group:** Chrome launched with the back/forward cache allowed. A page marker proves the page was restored, not reloaded. The catalogue (with `?q=token`) and Diagnostics pages are left, preferences are changed from another tab, and both pages are restored with Back. The checks cover columns, navigation mode and `aria-pressed`, URL query and search field.
  - **F-02 group**, at 1280 and 375 px, on the long-identifier and use-case pages and the image-title document:
    - no page overflow;
    - every identifier within its line;
    - short identifiers in one box and unsplit;
    - the long identifier wraps at 375 px only;
    - the title image is loaded and no wider than its heading.
  - **F-03 group:** rendered levels and Contents of the mixed document.
  - **Harness fix:** the static server now reads the file before writing the response headers. Before, a missing file crashed the server instead of returning 404.

No existing assertion was weakened.

## Verification at `2c8531e`

Environment as in the implementation record: macOS 27.2 arm64, Python 3.11.7, Node 26.15.0, npm 11.21.3, Playwright 1.58.2, Chrome 159.0.8154.59. The wheel was built from a clean clone and installed with `--no-deps --force-reinstall` (SHA-256 `4959a0460bc3697131fbb6cafc8f44d3267438ae7553bbc193c7a768fd88ca01`). The installed package is identical to `src/reqspindle`, except for `schemas`.

| Check | Result |
| --- | --- |
| Frontend typecheck, Node tests, bundles | Clean; 14/14; rebuild identical (`portal.js` `9575f413…182d61`, `head.js` `c90ea62b…5cae41`) |
| Full regression `tests/m2 m3 m32 m4 m5 m34 m35 m36` | **1,343 passed, 4 skipped, 0 failed** (238.4 s); the two new `tests/m36` tests included; same four platform/reference skips |
| M3.6 smoke on fresh fixtures | **15 check groups passed**: the 12 existing groups plus F-01, F-02 and F-03 |
| Page overflow scan, every fixture page, 375 and 1280 px | 0 pages overflowing |
| Portal smokes (mixed at root and `/review/m3`, paginated, clipped) | Passed (56, 184, 54 files); no external request |
| M3.4 and M3.5 smokes on fresh `tests/m34`, `tests/m35` outputs | 22 and 16 groups passed |
| Mermaid, Mermaid lifecycle, traceability, empty-portal smokes | Passed: same-origin retrieval limited to the two authored images, external image blocked, no unexpected request; 3/3 actual BFCache restorations; Round 1; 8 fixture/mount checks |
| `reqspindle validate --project .` | 46 files, 637 artifacts, 0 diagnostics |

The impact justified a full rerun rather than reuse: the CSS changes touch shared rules (breadcrumbs, flex labels, identifiers) on every page. No manual walkthrough was repeated. The visual effects of the corrections are covered by the scan and the smoke groups above.

## Limitations

- Same as the implementation record: Chrome on macOS only; Firefox, Safari and `file://` consultation of preferences not claimed; TST-332 and `m5-smoke` limitations awaiting G3 disposition; the legacy `tests/unit` directory is outside the regression set.
- The BFCache check depends on Chrome considering the page eligible. The marker assertion would fail if Chrome reloaded the page instead of restoring it, so the result proves an actual restoration.
- The overflow scan opened pages over `file://`. The smoke groups repeat the overflow checks over HTTP for the pages they visit.
