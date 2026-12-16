# M3.6 — Proposed amendments to existing specification

Status: draft for independent specification review. Owner decisions are recorded in [the decision record](m3-6-decisions.md). Canonical approved artifacts are unchanged.

Baseline: `ca4dc19d1c72c2473f9f0795de4d0adf25bcb010`. Existing `verifies` links, methods and unmentioned sentences, steps and expectations are preserved. "Lot" names the implementation lot that needs the change.

## New artifacts

Two genuine gaps: no approved requirement permits or describes persisted preferences, and no acceptance case verifies them.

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
    persisted, and no preference shall be transmitted or synchronized. Preferences shall not alter engineering
    data, generated output or shared URLs.'
  relationships:
  - type: derives_from
    target: RSP-REQ-153
  - type: addresses
    target: RSP-UC-018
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
  - Reset one catalogue; then seed malformed, unknown-column and obsolete values; then make storage reads
    and writes fail.
  - After exercising search, filters, sorting, graph and matrix views, inspect all browser storage and
    copied URLs.
  expected:
  - Defaults apply when nothing is stored.
  - Each preference is restored for its own table only; reset restores defaults for that catalogue alone.
  - Invalid values are ignored and pages and controls stay usable without script errors, including when
    storage is unavailable.
  - Storage holds only the permitted presentation preferences; no engineering data, identifiers, queries,
    filters or results; URLs and generated output are unaffected.
  relationships:
  - type: verifies
    target: RSP-REQ-355
```

## Requirement amendments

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

> The page shall present one content flow using the available width, without a permanent secondary column. Identity and applicable metadata shall be presented once, in the page header; applicable or incomplete diagnostics shall be visible before authored content; test coverage shall be presented separately from the description; type-specific content, documents and relationships shall follow. Source information and technical inspection data, including field availability and the normalized record, shall remain accessible in a collapsible section.

### RSP-REQ-170 — Readable Markdown and document navigation

In `docs/requirements/m3-1.yaml`.

Lot A. Append to `description`:

> Tables shall size columns according to their content, keep ordinary words and short identifiers unbroken without imposing a uniform minimum column width, wrap longer content, and scroll within their own region when the available width is insufficient, without page-level horizontal overflow.

### RSP-REQ-185 — Consistent read-only project health presentation

In `docs/requirements/m3-1.yaml`.

Lot B. In `description`, replace:

> external runtime requests or personal persistence.

with:

> external runtime requests or personal persistence other than the presentation preferences permitted by RSP-REQ-355.

### RSP-REQ-349 — Document consultation

In `docs/requirements/m3-4.yaml`.

Lot B. Append to `description`:

> Contents and declaring items, with their section scope, shall be separate collapsible sections near the beginning of the page, without a permanent secondary column. The document title shall be displayed once: the leading heading that supplies it shall not be repeated as a second visible title or as a Contents entry, while its anchor and the heading hierarchy are preserved. Contents shall follow the heading hierarchy and shall not add numbering to authored headings.

### RSP-REQ-352 — Document search

In `docs/requirements/m3-4.yaml`.

Lot B. In `description`, replace:

> Preserve safe query encoding and the absence of persistent browser storage.

with:

> Preserve safe query encoding; search queries, filters and results shall not be persisted in browser storage.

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

> Short headings, values and identifiers are not split mid-word; the table scrolls within its region when needed.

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

> Common shell and a single content flow at desktop and narrow widths with no permanent secondary column; identity and applicable metadata appear once in the header; applicable or incomplete diagnostics are visible before authored content; test coverage is separate from the description; technical inspection is in a collapsible section;

Lot B. Append to `steps`:

> Open the technical section by pointer and keyboard, follow each retained section anchor directly, and copy the normalized record.

### RSP-TST-137 — Markdown and internal navigation

In `tests/acceptance/m3-1.yaml`.

Lot A. Append to `steps`:

> Render tables containing hyphenated identifiers, check marks, short numbers and status values, long prose, many narrow columns and long unbroken strings, in artifact bodies and documents at desktop and narrow widths.

Lot A. Append to `expected`:

> Short identifiers and ordinary words are not split; compact columns stay compact; long content wraps; a table scrolls only within its own region when it cannot fit; the page has no horizontal overflow.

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

> no external runtime requests, persisted exploration state,

### RSP-TST-146 — Contextual navigation and presentation

In `tests/acceptance/m3-1.yaml`.

Lot B. In `expected`, replace:

> no reevaluation, mutation, external requests or personal persistence.

with:

> no reevaluation, mutation or external requests; no browser-persisted state other than the presentation preferences permitted by RSP-REQ-355.

### RSP-TST-327 — Document catalogue and consultation

In `tests/acceptance/m3-4.yaml`.

Lot B. Append to `steps`:

> Use documents with a leading title heading, numbered headings, repeated headings, text before the first heading and no heading. Open and close Contents and declaring items by keyboard and follow their links and direct section URLs.

Lot B. Append to `expected`:

> No permanent secondary column; Contents and declaring items are separate collapsible sections preserving section scope; the title appears once and is not a Contents entry; no numbering is added; hierarchy and anchors, including the title anchor, resolve.

### RSP-TST-329 — Global document search

In `tests/acceptance/m3-4.yaml`.

Lot B. In `expected`, replace:

> no persistent state or external request is introduced.

with:

> no query or result state is persisted and no external request is introduced.
