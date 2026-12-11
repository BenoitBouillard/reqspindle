# M3.1 — Portal UX

Owner decision, 2026-12-11: proceed incrementally with the approved UX scope, without personal customization or persistent browser state. The owner explicitly approved the I1 shell design ("Je valide cette structure"). The derived requirement and test texts are submitted for review, not yet individually approved.

## Increments

I1 shared shell and navigation; I2 dashboard; I3 catalogues; I4 artifact detail and safe local Markdown media; I5 graphs and hierarchy; I6 diagnostics, rules and policies; I7 integrated verification and harmonization. Design each increment before development; owner visual review after each; one final independent review. Keep existing M3 functional obligations and released compatibility. No personal workspace, favorites, history, saved views, persistent preferences, assessment, backend or release authorization.

## I1 approved design

Desktop: dark shared header with configured project name, global search and optional explicitly configured repository link; light/system-aware domain sidebar and main content region. Use the existing routes, data and search semantics. The navigation groups are Project (Overview, All artifacts), Engineering (Actors, Use cases, Requirements, Components, Interfaces, Decisions, Risks), Verification (Test cases, Test executions), Exploration (Relationships, Decomposition), Project management (Releases), Project health (Diagnostics, Rules & policies, Waivers). Highlight the active section and show contextual breadcrumbs. Display the actual tool version, not an invented release. On narrow screens the sidebar collapses; maintain keyboard and no-script access.

The main region retains existing page content until the respective later increment. Avoid a simultaneous duplicate enhanced and static listing while preserving a usable fallback. Move detailed status/build facts into secondary disclosure; do not hide mandatory integrity, compliance or completeness information. Use system light/dark appearance. No external runtime assets or persistent preferences. If repository URL is not already explicitly available through supported configuration, omit the link in I1 rather than inventing a URL or adding configuration.

## Engineering records

[Requirements](../requirements/m3-1.yaml) and [acceptance cases](../../tests/acceptance/m3-1.yaml) use new IDs and tags M3.1/I1 or M3.1/I2. The released artifact schema accepts only integer milestone labels; do not change it for this UX increment. No changes to the previously approved M3 records.

Validate the derived records with the installed released CLI before implementation. Apply existing M3 regression and security checks relevant to changed presentation. Record actual visual observations and test outcomes. Do not start I2 before its design is agreed; do not publish from this branch.

## I1 icon choice

Use the Lucide outline icons for navigation, actions and status under [RSP-REQ-154](../requirements/m3-1.yaml). The frontend build produces a sprite containing only the icons used in the portal. The wheel ships the sprite and the upstream ISC and Feather MIT notices. Each generated portal includes the notices and uses the same local sprite from the static HTML and the enhanced controls. A shared sprite keeps the SVG geometry out of individual pages and supports navigation without JavaScript. Icons supplement the existing labels and stay outside the accessibility tree. Verify the presentation and fallback through [RSP-TST-124](../../tests/acceptance/m3-1.yaml).

## I2 approved dashboard design

Owner decision, 2026-12-11: approved the proposed dashboard and requested its requirements in GitHub ("je suis d'accord avec ta proposition. défini les requirements pour I2 dans github"). The design is approved; the derived engineering records remain in review pending formal approval.

Reuse the I1 shell and remove the duplicate overview search. Organize the central region in this order:

1. Project heading and four compact headline cards: Requirements, Test cases, Use cases and Relationships. Use actual authoritative totals, not the illustrative mockup values.
2. Engineering artifacts: requirement lifecycle distribution with a labeled proportional bar and exact counts for draft, in review, approved and obsolete; links and counts for all artifact types, including those absent from the fixture. Avoid duplicate visual clutter between headline cards and the type list.
3. Project health: independent integrity, error/warning counts, policy compliance, validation outcome and evaluation completeness; direct diagnostics navigation.
4. Secondary source and build information disclosure retaining diagnostic/projection completeness and provenance and available technical facts.

Use existing catalogue routes for drill-down, with shareable nonpersonal URL criteria for lifecycle selections. Count directed graph relationships once by their authoritative identity and use the existing relationship explorer as the destination, without promising an unbounded full-graph display. A diagnostic-only portal explicitly identifies unavailable graph populations rather than showing fictitious zeros. No coverage, progress, configurable widgets, personal preferences or persistence. Reuse local Lucide icons, system theme and responsive layout; keep essential static consultation. Design details such as precise card spacing and responsive column count are implementation choices under the common design system.

I2 requirements: RSP-REQ-155–159. Acceptance cases: RSP-TST-125–128. Scope implementation to the overview and minimal shared navigation needed for drill-down; do not redesign the catalogues until I3. Preserve I1 and released M3 behavior. Validate the engineering records and record actual test results before visual review. Do not publish.

The headline and artifact links together expose each type once. Lifecycle links use the existing requirements catalogue with a single `status` URL parameter for one of the four authored lifecycle values. The existing interactive status facet applies this selection. The static catalogue remains available with a label that explains its unfiltered scope. The bar uses exact counts as segment widths, with the same links and counts repeated as keyboard-accessible text.
