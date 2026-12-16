# M3.6 — Preliminary design, implementation and verification plan

Status: approved at combined G1/G2 ([approval record](../reviews/m3-6-g1-g2-approval.md)); implementation of Lots A and B authorized on `work-m3.6`. [Decisions](m3-6-decisions.md) · [Amendments](m3-6-specification-amendments.md) · [Table feasibility](../verification/m3-6-table-feasibility.md)

## Engineering impact

| Area | Requirements | Test cases | Change |
| --- | --- | --- | --- |
| Artifact detail | REQ-167 (amend); REQ-071, 125, 168, 169 (unchanged) | TST-135 (amend); TST-136 (see note) | Full-width flow |
| Documents | REQ-349 (amend); REQ-348, 350, 351, 353, 354 (unchanged) | TST-327 (amend); TST-326, 328, 330, 332 | Disclosures, title once |
| Markdown tables | REQ-170 (amend); REQ-088, 353 (unchanged) | TST-137 (amend) | Wrapping contract |
| Shell | REQ-153 (amend); REQ-091, 150, 151, 154 (unchanged) | TST-124 (amend); TST-060, 122 | Compact mode |
| Preferences | REQ-355 (new); REQ-119, 159, 161, 164, 181, 185, 352 (amend) | TST-333 (new); TST-038, 123, 128, 129, 132, 140, 142, 146, 329 (amend); TST-143 (unchanged) | Narrow storage exception |

Unchanged on purpose: REQ-070, 074, 178 and 184 keep their prohibitions, each within its search, exploration or contextual-navigation scope, as the independent review found acceptable; presentation preferences are governed by REQ-355 only. REQ-179 governs the visualization dependency, not the shell. REQ-152 only says storage is not required. Draft requirements of the deferred workspace are untouched.

The exact canonical changes are in [the specification patch](m3-6-specification.patch); see [validation evidence](../verification/m3-6-specification-validation.md).

**TST-136 note.** REQ-168 preserves relationship filtering, sorting and a catalogue jump. The artifact page has no inline control for them; the relationship explorer provides the jump. M3.6 changes neither. Before G3, confirm in a browser how TST-136 is satisfied and record the result; do not report it as preserved on the detail page without that check.

**Architecture and documents**

- `docs/architecture/m3-4-documents.md`: the document page description changes (no permanent sidebar, leading title rule, heading levels). The exact text is in the patch and is part of the G2 scope.
- `docs/architecture/m3-portal.md`: its exclusions of personal storage and persistence are explicitly superseded for REQ-355 preferences only (in the patch, G2 scope).
- `docs/planning/m3-1-portal-ux.md`: its two-column I4 design and "no persistent preferences" statements are historical and superseded for M3.6 scope by this record. Not rewritten.
- No schema, report, configuration or data format change. No ADR needed. Generation identifiers change as for any template change.
- M5.1 reconciliation obligations remain.

## Target layout

### Artifact detail

1. Breadcrumb, title.
2. Header line: ID, type, lifecycle, milestone where applicable, tags, diagnostic summary (`#overview`, `#diagnostics`). "Absent" stays explicit.
3. Actions.
4. Diagnostics section (`#diagnostics`), always present. It lists diagnostics or the incomplete-selection warning, and otherwise keeps the short current statement that none are selected.
5. Description, type-specific fields, references, authored body (`#authored`).
6. Test coverage, its own section, where applicable.
7. Documents.
8. Relationships (`#relationships`).
9. Closed section "Source and technical details": provenance and links (`#provenance`), image provenance, field availability including inapplicable fields (`#availability`), normalized record and copy action (`#normalized`).

### Document page

1. Breadcrumb, title. The title carries the leading heading's anchor.
2. Header line: document, project-document mark, source, path, uncommitted warning.
3. **Contents**, open by default, unnumbered, indented about 1rem per level.
4. **Declaring items** (with count), closed by default, including project selection and section scope.
5. Body.
6. Closed section "Source and provenance": provenance fields, committed links, image provenance, Markdown source.

Title handling (REQ-349, A5):

- A genuine leading heading, with no displayed authored content before it, becomes the page title. Its inline links and formatting are rendered there, it carries the anchor, and it is absent from the body and Contents.
- When content precedes the first heading, the page title still comes from that heading, which stays in the body and in Contents.
- A heading-free document takes its title from the filename.
- Repeated headings keep their current anchors; the suppressed heading still counts in anchor numbering.
- Heading levels keep the authored hierarchy. The current fixed shift of one is adjusted so that removing the leading heading introduces no skipped level.

Following an anchor must reveal its target even inside a closed section.

Relocation keeps the existing section identifiers: on artifact pages `overview`, `authored`, `documents`, `relationships`, `diagnostics`, `provenance`, `availability` and `normalized`; on document pages `contents`, `referring`, `project-selection`, `document-provenance` and `markdown-source`.

Content width with current padding: 616 to 944 px at 1280 (about 1128 with compact navigation); 1043 to 1584 px at 1920 (about 1768). Calculated, not rendered.

### Navigation

The head script is bundled locally, compatible with `script-src 'self'`, and listed in the generated asset inventory and generation identity. Storage access is guarded, with an in-memory fallback. A toggle in the sidebar, handled by the head script so that it also works on pages without `portal.js`; compact rail with icons, visually hidden labels and tooltips; a distinct icon for Traceability (it shares `list-checks` with Requirements). The narrow-screen menu is unchanged. The state is applied by a small local script in the document head, on every page including those without `portal.js`, within the existing CSP.

## Lot A — defect corrections

| Step | Change | Files |
| --- | --- | --- |
| A1 | Scoped wrapping; identifier no-wrap in tables | `status.css`, `explorer.ts` |
| A2 | Short and long word handling in Markdown table cells (length threshold is a delegated detail, not a requirement) | `portal/render.py` |

A2 works on parsed text tokens, never on serialized HTML, and preserves inline code, link destinations, escaped characters, image resolution and Mermaid source. Representative table fixtures become regression tests.
| A3 | Contents: scope the `nav` rule, remove list numbering, indentation | `status.css` |
| A4 | Overview panel gap, duplicated Provenance heading, traceability row-header alignment | `status.css`, `status.html`, `static.py` |

Requirements: REQ-160, 170, 349 (numbering sentence), 154. Tests: TST-137, 129, 327.

## Lot B — enhancements

| Step | Change | Files |
| --- | --- | --- |
| B1 | Artifact detail layout | `status.html`, `status.css`, `app.ts` |
| B2 | Document page layout and single title | `status.html`, `static.py` |
| B3 | Navigation modes and preference storage, isolated per hosted portal and stable across regeneration | `status.html`, `status.css`, new head script, `static.py` |
| B4 | Column preferences for optional columns only; Reset still clears search and filters | `catalogue.ts`, `health-table.ts` |
| B5 | Engineering Guide statement on stored preferences | `guides/engineering-guide.md` (managed guide, version-matched; documents REQ-355 behavior, reviewed with TST-333) |

Lot A precedes Lot B. B1 and B2 are independent; B4 depends on the storage helper from B3.

**Known test updates, not weakening:** storage-empty assertions in `portal-smoke.mjs`, `explorer-smoke.mjs`, `m34-smoke.mjs`, `m35-smoke.mjs` become "only permitted keys"; `m35-smoke.mjs` selects `aside.detail-context`; `m34-smoke.mjs` picks the second Contents link; `tests/m34/test_documents.py` splits the page on the Declaring items heading and section; tests asserting document heading levels may need review.

## Verification strategy

One local environment (macOS, existing virtual environment, Chrome), per the verification policy.

### Before specification approval

Done: table experiments, real-page wrapping sweep, diagram width check, presentation control inventory, amendment validation. Nothing else is judged necessary.

### During implementation and at G3

These obligations are those retained by the independent review (section 10).

| Area | Required verification |
| --- | --- |
| Artifact fidelity | All ten types: exact authored fields, coverage, provenance, relationships, retained anchors and normalized copy |
| Diagnostics | Present, absent and incomplete selections; retained navigation and explicit completeness |
| Document consultation | Leading and non-leading headings, repeated headings, heading-free documents, anchors (also in closed sections), declaring items, project-selected documents |
| Markdown tables | Short identifiers, compact indicators, long strings, links, inline code, formatting boundaries, hostile markup, narrow widths; catalogue labels |
| Preferences | Defaults, reload, browser restart, navigation, independent catalogue and portal scopes, reset, invalid values, unavailable storage (TST-333) |
| Runtime boundaries | Allowlisted presentation preferences only; no extra network request, no engineering content persisted, no CSP relaxation |
| Accessibility | Keyboard operation, visible focus, meaningful labels, current section, usable mobile presentation |
| Mermaid | Rendering, lazy initialization, resizing, fullscreen, export, failure handling, back/forward cache restoration protections |
| Other portal views | Overview, search, traceability, relationships, decomposition, health pages, federated Sources view, diagnostic-only portal; light and dark |
| Build and distribution | Deterministic generation, packaged assets, generation identity, root and nested hosting paths |
| Engineering semantics | Graph, traceability, diagnostic, coverage and policy computation unchanged |
| Documentation | Version-matched Engineering Guide describing the actual preference storage |

Automated checks use the Python tests and the existing Chrome smoke tests; layout, keyboard and accessibility points also need a manual walkthrough, including test case, test execution and release pages. One supported local environment with Chrome suffices under the verification policy. One final regression campaign is enough if both lots are delivered together. Reuse earlier evidence only for unaffected behavior; visual walkthroughs of artifact and document pages (including TST-332 screenshots) do not carry over. Firefox and Safari are not claimed.

## Gates

Route proposed: simple functional evolution. Rationale: presentation changes over unchanged data, formats and architecture, with one narrow storage exception. After independent specification and design review, one combined **G1 + G2** request for both lots; then independent implementation review and **G3**, once or per lot. The G1 request lists the status transitions and approval scope recorded in the validation evidence. A3 and A4 are deferred. Release and publication need their own explicit authorization.

## Risks

| Risk | Mitigation |
| --- | --- |
| Long unbroken values widen pages after the wrapping change | `break-word`; overflow check across views |
| Narrow prose column beside identifier columns on phones | Accepted trade-off; table still readable |
| Stored state from one portal affects another on the same origin | Keys scoped per hosted portal, including its path; TST-333 checks two paths on one origin. Key construction and versioning are delegated |
| Navigation flashes before state is applied | Head script, checked in the browser |
| Information lost in relocation | TST-135 field comparison against the normalized record |
