# M3.6 — Proposed amendments to existing specification

Status: draft for independent specification review. Owner decisions are recorded in [the decision record](m3-6-decisions.md). Canonical approved artifacts are unchanged.

Baseline: `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` (`main`). The exact canonical changes are in [the specification patch](m3-6-specification.patch), which also carries the architecture change; this document explains them. Existing `verifies` links, methods and unmentioned sentences, steps and expectations are preserved. "Lot" names the implementation lot that needs the change.

## New artifacts

Two genuine gaps: no approved requirement permits or describes persisted preferences, and no acceptance case verifies them. They would be added in `docs/requirements/m3-6.yaml` and `tests/acceptance/m3-6.yaml`.

```yaml
- id: RSP-REQ-355
  type: requirement
  title: Local presentation preferences
  status: draft
  tags:
  - M3.6
  description: 'The portal shall retain the expanded or compact navigation mode and, independently for
    each catalogue and project health table offering column selection, the selected optional columns,
    using browser-local storage only, and shall restore them across page navigation, reloads and browser
    sessions. Without a stored preference the portal shall use its defaults. Invalid, obsolete or inapplicable
    stored values shall be ignored, and consultation and the controls shall remain usable when browser
    storage is unavailable. Only these presentation preferences may be stored: no engineering data, artifact
    identifiers, search queries or results, filters, project content or sensitive information shall be
    persisted, and no preference shall be transmitted or synchronized. Preferences shall be independent
    for separately hosted portals, including portals hosted under different paths of the same origin,
    and shall survive regeneration of the same hosted portal. Table reset shall restore the default columns
    and discard the stored selection for that table only. Preferences shall not alter engineering data,
    generated output or shared URLs.'
  relationships:
  - type: derives_from
    target: RSP-REQ-153
  - type: addresses
    target: RSP-UC-018
  - type: addresses
    target: RSP-UC-020
  - type: allocated_to
    target: RSP-CMP-008
```

```yaml
- id: RSP-TST-333
  type: test_case
  title: Presentation preference persistence
  status: draft
  tags:
  - M3.6
  method: automated
  level: acceptance
  description: M3.6 acceptance procedure. Presentation preference persistence.
  steps:
  - With empty browser storage, open the portal and record default navigation mode and columns.
  - Change the navigation mode and different optional columns in two catalogues and one project health
    table; navigate, reload and reopen in a new browser session.
  - Rebuild the portal at the same location and reload; open a second portal under a different path of
    the same origin and change its preferences; return to the first.
  - Reset one catalogue and the diagnostics table; then seed malformed, unknown-column and obsolete values;
    then make storage reads and writes fail.
  - After exercising search, filters, sorting, graph and matrix views, inspect local and session storage,
    cookies, IndexedDB, copied URLs and network requests.
  expected:
  - Defaults apply when nothing is stored.
  - Each preference is restored for its own table only; reset restores defaults and discards the stored
    selection for that table alone; preferences survive regeneration of the same hosted portal, and portals
    under different paths of the same origin keep independent preferences.
  - Invalid values are ignored and pages and controls stay usable without script errors, including when
    storage is unavailable.
  - Storage holds only the permitted presentation preferences; no engineering data, identifiers, queries,
    filters or results; no request carries preferences; URLs and generated output are unaffected.
  relationships:
  - type: verifies
    target: RSP-REQ-355
```

## Requirement amendments

### RSP-REQ-070 — Full-text search and positive filters

In `docs/requirements/m3.yaml`.

Lot B. In `description`, replace:

> No personal persistence or arbitrary Boolean query language.

with:

> No arbitrary Boolean query language, and no personal persistence other than the presentation preferences permitted by RSP-REQ-355.

### RSP-REQ-074 — Progressive graph exploration

In `docs/requirements/m3.yaml`.

Lot B. In `description`, replace:

> No personal persistence

with:

> No personal persistence other than the presentation preferences permitted by RSP-REQ-355

### RSP-REQ-119 — Specialized catalogue metadata

In `docs/requirements/m3.yaml`.

Lot B. In `description`, replace:

> no persistent column preferences.

with:

> column preferences shall persist only as defined by RSP-REQ-355.

### RSP-REQ-153 — Responsive accessible shell

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> the sidebar shall be collapsible on narrow screens with an accessible control

with:

> the navigation sidebar shall be collapsible with an accessible control: on narrow screens as a disclosed menu, and on wider screens between an expanded mode and a compact mode that keeps every navigation destination reachable, distinguishable and labeled with its accessible name

### RSP-REQ-159 — Accessible and consistent dashboard

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> No personal preferences, configurable widgets or persistent browser state shall be introduced.

with:

> No configurable widgets or personal workspace shall be introduced, and no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355.

### RSP-REQ-161 — Type-specific columns and temporary selection

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> Column selection shall not persist beyond the current view except through explicit nonpersonal URL state.

with:

> Column selection shall be retained independently for each catalogue as a presentation preference under RSP-REQ-355; reset shall restore the default columns of the current catalogue.

Lot B. In `title`, replace:

> temporary selection

with:

> column selection

### RSP-REQ-164 — Accessible catalogue presentation

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> No personal persistence, coverage calculation or verification assessment shall be introduced.

with:

> No coverage calculation or verification assessment shall be introduced, and no personal persistence other than the presentation preferences permitted by RSP-REQ-355.

### RSP-REQ-167 — Contextual artifact detail layout

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> The primary area shall show type-specific content and relationships; secondary properties, diagnostic context and source information shall remain readily accessible. Raw normalized data and technical details shall be secondary disclosures.

with:

> The page shall present one content flow using the available width, without a permanent secondary column. Identity and applicable metadata shall be presented once, in the page header; applicable or incomplete diagnostics shall be visible before authored content; test coverage shall be presented separately from the description; type-specific content, documents and relationships shall follow. Source information and technical inspection data, including field availability and the normalized record, shall remain accessible in a section collapsed by default.

### RSP-REQ-170 — Readable Markdown and document navigation

In `docs/requirements/m3-1.yaml`.

Lot A. Append to `description`:

> Tables shall size columns according to their content and favor readability: short identifiers and ordinary text shall remain readable without needless fragmentation, compact indicator columns shall remain compact, long content shall wrap where necessary, a table shall scroll within its own region when it cannot fit the available width, and unintended page-level horizontal overflow shall not be introduced.

### RSP-REQ-178 — Shareable exploration criteria

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> No personal persistence or saved-view storage is introduced.

with:

> No saved-view storage is introduced, and no personal persistence other than the presentation preferences permitted by RSP-REQ-355.

### RSP-REQ-181 — Diagnostic selection and contextual details

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> with pagination and temporary optional column selection.

with:

> with pagination and optional column selection. Column selection shall be retained as a presentation preference under RSP-REQ-355; reset shall restore the default columns.

### RSP-REQ-184 — Contextual project health navigation

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> no invented cross-references or persistent personal data.

with:

> no invented cross-references, and no persistent personal data other than the presentation preferences permitted by RSP-REQ-355.

### RSP-REQ-185 — Consistent read-only project health presentation

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> external runtime requests or personal persistence.

with:

> external runtime requests or personal persistence other than the presentation preferences permitted by RSP-REQ-355.

### RSP-REQ-349 — Document consultation

In `docs/requirements/m3-4.yaml`.

Lot B. Append to `description`:

> Contents and declaring items, with their section scope, shall be separate collapsible sections near the beginning of the page, without a permanent secondary column. A heading that supplies the title and is a genuine leading heading, with no displayed authored content before it, shall be presented once, as the page title, and not again in the body or as a Contents entry; its meaningful inline links and formatting and its anchor shall be preserved. When authored content precedes that heading, it shall remain at its authored position and in Contents. In both cases the semantic heading hierarchy and deterministic anchors shall be preserved.

Lot A. Append to `description`:

> The table of contents shall follow the heading hierarchy and shall not add numbering to authored headings.

### RSP-REQ-352 — Document search

In `docs/requirements/m3-4.yaml`.

Lot B. In `description`, replace:

> Preserve safe query encoding and the absence of persistent browser storage.

with:

> Preserve safe query encoding; search queries, filters and results shall not be persisted, and search shall introduce no browser-persisted state other than that permitted by RSP-REQ-355.

## Acceptance definition amendments

### RSP-TST-038 — Catalogues

In `tests/acceptance/m3.yaml`.

Lot B. In `expected`, replace:

> no persistent preferences.

with:

> no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355.

### RSP-TST-123 — Header search

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> no persistent state or external request.

with:

> no persisted query or result state, no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355, and no external request.

### RSP-TST-124 — Responsive accessible shell

In `tests/acceptance/m3-1.yaml`.

Lot B. Append to `steps`:

> At desktop width, switch the navigation between expanded and compact modes by pointer and keyboard and follow destinations in each mode.

Lot B. In `expected`, replace:

> no personal storage.

with:

> no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355.

Lot B. Append to `expected`:

> Compact mode keeps every destination reachable, visually distinguishable and exposed with its accessible name; the current section stays identified.

### RSP-TST-128 — Dashboard usability

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> no external runtime requests or personal persistence.

with:

> no external runtime requests; no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355.

### RSP-TST-129 — Catalogue table and column fidelity

In `tests/acceptance/m3-1.yaml`.

Lot A. Append to `steps`:

> Inspect column headings, status values and identifiers at desktop and narrow widths.

Lot A. Append to `expected`:

> Column headings, status values and identifiers remain readable without needless fragmentation; the table scrolls within its region when needed; the page has no unintended horizontal overflow.

Lot B. In `expected`, replace:

> optional columns toggle without persistence;

with:

> optional columns toggle and the selection follows RSP-REQ-355;

### RSP-TST-132 — Catalogue visual usability

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> no external runtime dependencies or personal persistence;

with:

> no external runtime dependencies; no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355;

### RSP-TST-135 — Artifact layout and field fidelity

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> Common shell and responsive two-column layout (stacked when narrow);

with:

> Common shell and a single content flow at desktop and narrow widths with no permanent secondary column; identity and applicable metadata appear once in the header; applicable or incomplete diagnostics are visible before authored content; test coverage is separate from the description; technical inspection is in a section collapsed by default;

Lot B. Append to `steps`:

> Open the technical section by pointer and keyboard, follow each retained section anchor directly, and copy the normalized record.

Lot B. Append to `expected`:

> Each retained anchor reveals its target, including inside the collapsed section; the copied normalized record is exact.

### RSP-TST-137 — Markdown and internal navigation

In `tests/acceptance/m3-1.yaml`.

Lot A. Append to `steps`:

> Render tables containing representative short identifiers (such as DEC-001, APS-UC-026 and RSP-REQ-354), check marks, short numbers and status values, long prose, many narrow columns and long unbroken strings, in artifact bodies and documents at desktop and narrow widths.

Lot A. Append to `expected`:

> The representative identifiers are not split; ordinary prose remains readable without needless breaks inside words; compact indicator columns stay compact; long content wraps where necessary; a table scrolls only within its own region when it cannot fit; the page has no unintended horizontal overflow.

### RSP-TST-140 — Exploration filters and shareable URLs

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> no personal storage.

with:

> no persisted exploration state, and no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355.

### RSP-TST-142 — Exploration visual usability and runtime boundaries

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> no external runtime requests, personal storage,

with:

> no external runtime requests, no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355,

### RSP-TST-146 — Contextual navigation and presentation

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> no reevaluation, mutation, external requests or personal persistence.

with:

> no reevaluation, mutation or external requests; no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355.

### RSP-TST-327 — Document catalogue and consultation

In `tests/acceptance/m3-4.yaml`.

Lot B. Append to `steps`:

> Use documents with a genuine leading title heading, including one with an inline link and formatting; introductory content before the first heading; several level-one, numbered and repeated headings; and no heading. Open and close Contents and declaring items by keyboard and follow their links and direct section URLs.

Lot B. Append to `expected`:

> No permanent secondary column; Contents and declaring items are separate collapsible sections preserving section scope. A genuine leading title heading appears only once, as the page title with its inline links and formatting, and not as a Contents entry (the breadcrumb is not counted); a heading preceded by content stays in place and in Contents; a heading-free document takes its title from the filename; no numbering is added; heading levels keep the authored hierarchy without a newly skipped level; repeated headings and the title anchor resolve.

### RSP-TST-329 — Global document search

In `tests/acceptance/m3-4.yaml`.

Lot B. In `expected`, replace:

> no persistent state or external request is introduced.

with:

> no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355, and no external request is introduced.
