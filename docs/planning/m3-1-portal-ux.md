# M3.1 — Portal UX

Owner decision, 2026-12-11: proceed incrementally with the approved UX scope, without personal customization or persistent browser state. The owner explicitly approved the I1 shell design ("Je valide cette structure"). The derived requirement and test texts are submitted for review, not yet individually approved.

## Increments

I1 shared shell and navigation; I2 dashboard; I3 catalogues; I4 artifact detail and safe local Markdown media; I5 graphs and hierarchy; I6 diagnostics, rules and policies; I7 integrated verification and harmonization. Design each increment before development; owner visual review after each; one final independent review. Keep existing M3 functional obligations and released compatibility. No personal workspace, favorites, history, saved views, persistent preferences, assessment, backend or release authorization.

## I1 approved design

Desktop: dark shared header with configured project name, global search and optional explicitly configured repository link; light/system-aware domain sidebar and main content region. Use the existing routes, data and search semantics. The navigation groups are Project (Overview, All artifacts), Engineering (Actors, Use cases, Requirements, Components, Interfaces, Decisions, Risks), Verification (Test cases, Test executions), Exploration (Relationships, Decomposition), Project management (Releases), Project health (Diagnostics, Rules & policies, Waivers). Highlight the active section and show contextual breadcrumbs. Display the actual tool version, not an invented release. On narrow screens the sidebar collapses; maintain keyboard access.

The main region retains existing page content until the respective later increment. Avoid a simultaneous duplicate enhanced and static listing. Move detailed status/build facts into secondary disclosure; do not hide mandatory integrity, compliance or completeness information. Use system light/dark appearance. No external runtime assets or persistent preferences. If repository URL is not already explicitly available through supported configuration, omit the link in I1 rather than inventing a URL or adding configuration.

## Engineering records

[Requirements](../requirements/m3-1.yaml) and [acceptance cases](../../tests/acceptance/m3-1.yaml) use new IDs and tags M3.1 and the applicable increment (I1, I2, I3, etc.). The released artifact schema accepts only integer milestone labels; do not change it for this UX increment. Previously approved M3 records remain unchanged except for explicitly approved policy revisions.

Validate the derived records with the installed released CLI before implementation. Apply existing M3 regression and security checks relevant to changed presentation. Record actual visual observations and test outcomes. Do not start I2 before its design is agreed; do not publish from this branch.

## I1 icon choice

Use the Lucide outline icons for navigation, actions and status under [RSP-REQ-154](../requirements/m3-1.yaml). The frontend build produces a sprite containing only the icons used in the portal. The wheel ships the sprite and the upstream ISC and Feather MIT notices. Each generated portal includes the notices and uses the same local sprite from the static HTML and the enhanced controls. A shared sprite keeps the SVG geometry out of individual pages. Icons supplement the existing labels and stay outside the accessibility tree. Verify the presentation through [RSP-TST-124](../../tests/acceptance/m3-1.yaml).

## I2 approved dashboard design

Owner decision, 2026-12-11: approved the proposed dashboard and requested its requirements in GitHub ("je suis d'accord avec ta proposition. défini les requirements pour I2 dans github"). The design is approved; the derived engineering records remain in review pending formal approval.

Reuse the I1 shell and remove the duplicate overview search. Organize the central region in this order:

1. Project heading and four compact headline cards: Requirements, Test cases, Use cases and Relationships. Use actual authoritative totals, not the illustrative mockup values.
2. Engineering artifacts: requirement lifecycle distribution with a labeled proportional bar and exact counts for draft, in review, approved and obsolete; links and counts for all artifact types, including those absent from the fixture. Avoid duplicate visual clutter between headline cards and the type list.
3. Project health: independent integrity, error/warning counts, policy compliance, validation outcome and evaluation completeness; direct diagnostics navigation.
4. Secondary source and build information disclosure retaining diagnostic/projection completeness and provenance and available technical facts.

Use existing catalogue routes for drill-down, with shareable nonpersonal URL criteria for lifecycle selections. Count directed graph relationships once by their authoritative identity and use the existing relationship explorer as the destination, without promising an unbounded full-graph display. A diagnostic-only portal explicitly identifies unavailable graph populations rather than showing fictitious zeros. No coverage, progress, configurable widgets, personal preferences or persistence. Reuse local Lucide icons, system theme and responsive layout. Design details such as precise card spacing and responsive column count are implementation choices under the common design system.

I2 requirements: RSP-REQ-155–159. Acceptance cases: RSP-TST-125–128. Scope implementation to the overview and minimal shared navigation needed for drill-down; do not redesign the catalogues until I3. Preserve I1 and released M3 behavior. Validate the engineering records and record actual test results before visual review. Do not publish.

The headline and artifact links together expose each type once. Lifecycle links use the existing requirements catalogue with a single `status` URL parameter for one of the four authored lifecycle values. The existing interactive status facet applies this selection. The bar uses exact counts as segment widths, with the same links and counts repeated as keyboard-accessible text.

## I3 approved catalogue design

Owner decision, 2026-12-11: approved the proposed catalogue design ("je valide la conception de I3"). The design is approved; the derived engineering records remain in review pending formal approval.

Reuse the I1 shell, local Lucide icons and the I2 visual language. Replace the artifact record lists with one shared compact table component, using a common toolbar with search, applicable combinable filters, reset, column selection, visible sorting and result count. Keep ID and title as canonical links. Use compact pagination. Default columns beyond ID and title:

| Catalogue | Default additional columns |
| --- | --- |
| All artifacts | Type, Status |
| Actors | Status |
| Use cases | Status, Actors |
| Requirements | Status, Milestone, Components |
| Components | Status |
| Interfaces | Status |
| Decisions | Status, Disposition |
| Risks | Status, Severity |
| Test cases | Status, Level, Method |
| Test executions | Outcome, Execution date, Test case |
| Releases | Kind, Version, Status |

Offer applicable optional description, tags and relevant relationship columns. Use exact authored values and resolved typed links, not guessed relationships. The milestone column represents the authored milestone field; M3.1 is currently a tag, not a valid milestone value. It may be selected via the tag facet, but do not synthesize a milestone or change the artifact schema. Keep missing, unavailable and inapplicable values distinct. Do not infer requirement coverage or execution assessment.

Search, positive facets and default search ranking retain M3 semantics. Explicit column sorting and pagination operate on the complete available matching population within existing limits. Preserve existing relationship and diagnostic filters and the header search, dashboard status and graph selection links. Support shareable nonpersonal URL state and browser navigation, without persistent preferences or saved views. Choose sensible default page size and responsive column widths; no new performance contract. Use one visible interactive catalogue table with complete paginated consultation. JavaScript is required; no static fallback or progressive enhancement obligation remains.

I3 requirements: RSP-REQ-160–164. Acceptance cases: RSP-TST-129–132. Scope changes to artifact catalogues and minimal shared helpers needed for navigation. Do not redesign detail, graph or diagnostic pages yet. Validate engineering records, run relevant regression tests and generate the local portal for visual review. Record actual results. Do not publish.

The interactive table uses bundled column definitions. The catalogue accepts the existing `q`, `status` and `ids` links and serializes facet choices as repeated `f.<facet>` entries. Sorting uses `sort` and `dir`, and `page` selects a result slice. Column visibility belongs to the current view.

## I4 approved artifact detail design

Owner decision, 2026-12-11: approved the proposed I4 design and requested a single GitHub specification commit ("je suis d'accord. Mets a jour les requirements dans le dépot GitHub (en un seul sommit)"). The design is approved; derived requirement and test texts remain in review pending formal approval.

Reuse the shared shell, local Lucide icons and established visual language. Show the artifact ID, title, lifecycle and actions at the top. On desktop use a wider primary content column and a narrower properties/context column; stack them on narrow screens. Primary content includes description, Markdown body, contextual direct relationships and applicable type-specific fields. Secondary context includes type, lifecycle, authored milestone and tags, diagnostic context, logical source and expandable revision details. Keep normalized data in a secondary disclosure.

| Type | Primary content and contextual sections |
| --- | --- |
| Actor | Description and associated use cases |
| Use case | Description, actors and associated requirements |
| Requirement | Description, parents, derived requirements, allocation and linked test cases |
| Component | Description, allocated requirements and component relationships |
| Interface | Description and applicable direct relationships |
| Decision | Description, Markdown body, disposition and documented elements |
| Risk | Description, severity and relationships |
| Test case | Description, method, level, steps, expected results and verified requirements |
| Test execution | Outcome, date, tested configuration, test-definition revision and authored evidence |
| Release | Kind, version and source revisions |

Use only authoritative authored fields and resolved direct tuples. On requirements, outgoing derives_from is Derived from; incoming derives_from is Derived requirements; outgoing addresses to use cases is Addresses use cases; outgoing allocated_to to components is Allocated to components; incoming verifies from test cases is Verified by. Preserve exact relation type, direction, source and target, related IDs, titles, types and lifecycle, including other relation groups. Keep existing filters, sorting and related-catalogue jumps. Linked test cases are not evidence of coverage or a passed test. Do not introduce M4 or M7 assessments.

Actions: Copy ID, Copy link, Explore relationships (current artifact root), Decomposition where applicable, View source if explicitly configured, and exact normalized data inspection/copy. Preserve existing canonical URLs, section anchors and safe committed-source encoding. Retain all available diagnostic and provenance facts without cluttering the primary content.

Render Markdown headings, tables, lists, quotes and code using controlled markup. Support resolvable local artifact/document links only where a generated authorized destination already exists. Display authorized local PNG/JPEG/WebP references and allow enlargement using accessible local interaction. Keep raw HTML, SVG, remote image loading and active embeds excluded. Resolve references relative to their authored source location, require explicit project-local resource authorization and enforce confinement, format validation and reasonable documented byte/pixel limits. Emit only referenced authorized bytes and bind their digests and logical origins to the generated inventory. An invalid or unauthorized image stays an inert labeled placeholder. Official publication requires committed-matching resource bytes and separate owner authority. Do not restore the former supplemental-resource or workspace framework. The exact optional build-only resource configuration, validation library and numeric bounds are implementation decisions; preserve existing configuration compatibility and engineering command semantics.

I4 explicitly extends the released M3 inert-image rule (RSP-REQ-088) for the authorized local raster subset only; all other rendering restrictions remain. The historical M3 acceptance and deferred REQ-114/116 records are preserved; the new I4 requirements define the proposed narrow successor behavior. Before final approval, reconcile the active wording and applicable M3 acceptance checks with this explicitly approved scope change, without weakening unrelated security obligations.

I4 requirements: RSP-REQ-167–172. Acceptance cases: RSP-TST-135–138. Follow the current local development and verification policy: local Python (existing venv where applicable) and Chrome, or the available Codex cloud environment; GitHub Linux/single Python fallback if needed. No mandatory Safari, JavaScript-disabled or cross-platform test campaign. Inspect portability according to REQ-165/166. Scope implementation to detail pages, controlled Markdown media and minimal shared navigation/configuration/inventory helpers. Do not redesign graph or diagnostic pages until I5/I6. No persistent personal data. Do not publish.

I4 builds accept optional `portal.resources.include` in configuration 0.3. List exact source-relative file paths. Markdown image paths are relative to the authored file and cannot traverse parent directories. The build reads only referenced authorized regular files, checks PNG, JPEG or WebP with Pillow, and limits images to one frame, 8 MiB each, 8,192 pixels per axis, 16 million pixels and 32 MiB per build. The manifest binds logical source paths and original bytes to digests. The publication gate requires an exact match to the regular blob at the evaluated revision, even when the dirty workspace option is enabled. HTML and active media remain outside this exception.

## I5 approved graph and hierarchy design

Owner decision, 2026-12-11: approved the proposed I5 design and requested one GitHub commit ("d'accord. Mets a jours les requirements dans un seul commit"). The design is approved; derived requirement and test texts remain in review pending formal approval.

Keep separate Relationships and Decomposition pages within the common shell. Reuse the current bounded exploration engine and authoritative directed tuples; improve presentation, not engineering evaluation.

Relationships: compact searchable multi-root selector displaying ID and title, direction and depth controls, grouped advanced filters, reset and Share view. Give the graph the main available space. Use readable ID/title node labels, artifact-type distinctions with a legend, a distinct root outline, arrowheads and exact relationship labels. Support automatic layout, zoom, pan and fit. Selecting a node shows a compact context panel with ID, title, type, lifecycle, Open artifact, Set as root and applicable Expand/Collapse actions. Double-click opens the canonical artifact, with explicit keyboard-operable alternatives. Keep a sortable exact edge table and textual navigation, which may be disclosed separately, and the related-artifact catalogue link. Sort edges in that table rather than cluttering the main toolbar.

Decomposition: vertical indented tree of derives_from occurrences with ID, title, clear branch toggles and canonical artifact navigation. Support ancestor/descendant directions, multiple roots, expand-all and collapse-all within existing limits. Independent occurrences must remain independent. Preserve the M3 diamond regression: one collapsed branch does not hide a descendant reachable through another open branch; when all such branches close, the descendant and hidden edges disappear from the tree, counts, edge table and catalogue jump.

Use positive multi-selection artifact-type and relationship-type filters in Relationships, OR within a facet and AND across facets, and retain the exact edge endpoint filter. Do not change the existing traversal rules beyond supporting the selected sets. Counts refer to unique explored IDs and exact directed tuples, not just nodes physically inside the current viewport. Exclude active roots from the related-artifact catalogue jump, as before. Preserve depth, node, edge, examination and hierarchy-occurrence limits and explicit partial/unavailable feedback.

Share view copies nonpersonal URL criteria sufficient to reconstruct roots, direction, depth, applicable filters and branch visibility on the same generated portal. Camera position and transient node selection need not be serialized. Preserve existing root links from I4 and the catalogue ids link format. Reset returns to the initial entry view defaults. No saved views, accounts, browser persistence, PDF/image export, editing or impact analysis.

A locally bundled graph visualization library (for example Cytoscape.js) may be used for layout and interaction; library selection is an implementation decision, not a normative requirement. Keep the existing exploration logic authoritative, pin any new dependency and include applicable license notices. Preserve offline operation and security. No mandatory static fallback or JavaScript-disabled verification. Use Chrome and the local Python environment (existing venv where applicable), or the agreed cloud/Linux fallback under the current simplified verification policy.

I5 requirements: RSP-REQ-173–179. Acceptance cases: RSP-TST-139–142. Scope implementation to the two explorers and minimal shared helpers needed for navigation. Preserve I1–I4 behavior and existing engineering semantics. Generate the local portal for visual review and record actual relevant test results. Do not start I6 or publish.

### I5 selected-node expansion follow-up

The owner requested that Expand on a relationship node at the configured depth reveal one more level along that branch. The configured depth continues to apply to the rest of the graph. The selected node can be collapsed again under the existing canonical branch rules. Expansion uses the same directed tuples, filters and exploration budgets, with eight hops as the absolute maximum. The shared link records the expanded nodes and still accepts earlier links. Decomposition retains its independent occurrence controls.

This follow-up extends the behavior covered by RSP-REQ-174, RSP-REQ-175, RSP-REQ-177 and RSP-REQ-178. The Chrome procedure for RSP-TST-139–141 and the bounded traversal tests cover the added behavior. Formal artifact approval remains separate.

The owner requested that double-click open the Relationships page with the clicked node as its sole root. The selected ID in the context panel continues to link to the artifact detail. The Chrome procedure for RSP-TST-139 checks both paths.

Incremental relationship exploration retains the positions of visible nodes and the current camera. New nodes are placed near connected nodes, preferring the selected branch and an outward position with clearance. Dragging changes positions for the current page. Re-layout runs the existing automatic layout and fits the resulting graph. Layout and camera changes leave the explored population and share criteria unchanged.

## I6 approved project health design

Owner decision, 2026-12-11: approved the proposed I6 design and requested one GitHub commit ("ok, ajoute ces requirements en un commit"). Derived requirement and test texts remain in review pending formal approval.

Keep separate Diagnostics, Rules & policies and Waivers pages in the shared shell. Reuse the I3 table and toolbar components where practical, with compact pagination, filters, sorting and readable contextual detail panels. No change to the validation engine or authoritative data.

Diagnostics: headline counters for errors, warnings, information and waived diagnostics. Use authoritative aggregate counts where available and clearly identify the available selected population; severity and waiver outcome are separate dimensions. Counter links select matching available records, not unseen records. Default columns are Severity, Message / Rule and Artifact; optional columns include outcome, category and source location. Retain all six existing search, filter, sort and grouping dimensions, including artifactless records, and exact selected export with completeness. Details show the full available message, rule, exact related identities, location and released technical fields.

Rules & policies: distinguish installed invariants and configurable policies with authoritative membership counts. Default table columns are Rule, Effective severity and Violations. Show unavailable or inapplicable values explicitly, not fabricated zeros. Search, filter and paginate the installed catalogue. Detail shows definition, applicability, activation, defaults, effective severity and origin, waiver capability, and exact aggregate outcomes where available. Clicking a violation count opens matching available violated diagnostics; distinguish aggregate populations from clipped diagnostic projections. Do not reevaluate or invent individual candidate results.

Waivers: clickable Used, Unused and Unknown counts based on authoritative declared usage. Default table columns are Rule, Target and Usage. Detail preserves exact identity, complete rationale, relationship scope where applicable, and links to the rule, target, matching waived diagnostics and separately labeled hygiene diagnostics when available. Preserve existing search and filters and distinguish unknown usage from unused. Missing diagnostics are not evidence of unused waivers.

Use safe contextual links between all three pages and artifacts, preserving existing diagnostic anchors and routes where applicable. Share filter and navigation criteria through nonpersonal URLs. Use local Lucide icons, accessible labels, system theme and responsive controls. No persistent preferences, quality score, rule configuration editing, waiver creation, or client-side evaluation. Preserve diagnostic-only operation and completeness disclosures.

I6 requirements: RSP-REQ-180–185. Acceptance cases: RSP-TST-143–146. Follow the current simplified verification policy (local Python/venv and Chrome, or agreed cloud/Linux fallback). Reuse existing M3 diagnostic and waiver regression checks rather than creating a parallel suite. Scope implementation to the project health pages and minimal contextual navigation helpers; preserve I1–I5. Generate the portal for visual review and record actual results. Do not start I7 or publish.

## I7 integration candidate

Review the complete shared shell, overview, catalogues, detail, explorers and project health views with local Chrome under the simplified verification policy. Use RSP-TST-124 for cross-view presentation checks, RSP-TST-122–146 for the integrated requirements and the applicable M1/M2/M3 regressions. Use RSP-TST-133/134 for portability inspection. Formal artifact approval and independent implementation review follow delivery of the candidate.

The following wording revisions to the approved M3 baseline are proposed for review. The historical approved records keep their IDs and wording pending renewed approval.

| Record | Proposed revision |
| --- | --- |
| RSP-REQ-088 | Keep all controlled-Markdown security and fidelity requirements. Render image references as inert text or placeholders except the authorized, validated local raster subset specified by RSP-REQ-171/172. |
| RSP-REQ-091 | Require semantic HTML, keyboard navigation, visible focus, meaningful labels, adequate contrast, text status, responsive layout and textual graph alternatives during JavaScript-enabled static HTTP consultation. Apply the approved verification policy using Chrome. Preserve authored language and the existing accessibility scope. |
| RSP-TST-057 | Keep the hostile input, browser request and exact-fidelity assertions. Apply RSP-TST-137/138 alongside this regression for local raster admission, rejection, inventory and publication checks. |

## Approved portability disposition

Owner decision, 2026-12-11: following the I7 independent review, the owner explicitly approved the proposed revisions to REQ-165 and REQ-166 ("je suis d'accord avec ces decisions"). These revisions and their corresponding acceptance criteria TST-133/134 are approved, preserving IDs and traceability. The previous wording remains in Git history.

Prefer portable Python dependencies and APIs. Document actual incompatibilities and uncertainties rather than requiring affirmative upstream support declarations for every environment. Allow justified OS-specific implementations where needed for functionality or safety guarantees.

The I7 report (docs/verification/m3-1-i7.md, archived at `07be0ab536a984f421ba13b7b3d14e1c310eae04`) identifies incomplete upstream support information for RFC validators, mdurl, markdown-it-py and jsonschema-specifications and incomplete native distribution coverage evidence for MarkupSafe, Pillow, PyYAML and rpds-py. These are accepted uncertainties for this milestone, not proof of incompatibility or verified compatibility. The existing macOS Python 3.11 verification remains the observed evidence.

The OS-specific source confinement and portal output mechanisms are accepted exceptions because they preserve existing filesystem safety guarantees. The current portal generation backend supports Linux and macOS only; Windows portal generation remains a known limitation deferred to a separate evolution, with no change to existing Windows engineering-command behavior. Do not replace these mechanisms merely to meet an unconditional portability rule. Document the limitation in user-facing release documentation and confirm the revised inspection criteria against actual code and dependency evidence.

The previous TST-133/134 findings remain historical observations; this approval does not retroactively convert them into passes. Record a fresh inspection disposition against the revised criteria during the targeted follow-up. No additional cross-platform campaign is required.

This decision does not approve the separately proposed REQ-088, REQ-091 or TST-057 revisions, the remaining M3.1 requirements, implementation acceptance, release or publication.

## Approved M3 baseline reconciliation

Owner decision, 2026-12-11: the owner explicitly approved the three proposed revisions to RSP-REQ-088, RSP-REQ-091 and RSP-TST-057 ("j'approuve"). The revisions above are now incorporated into the approved M3 records, with IDs, traceability and lifecycle statuses preserved. The previous wording remains in Git history.

The local raster exception is confined to RSP-REQ-171/172; all other controlled-Markdown security and exact-fidelity guarantees remain applicable. RSP-REQ-091 now specifies JavaScript-enabled static HTTP consultation and the approved Chrome verification policy without relaxing accessibility or authored-language requirements. RSP-TST-057 retains the hostile-input, external-request and fidelity assertions, complemented by RSP-TST-137/138.

This approval is limited to the three baseline revisions and does not constitute approval of the remaining M3.1 in-review artifacts, independent review closure, implementation acceptance, release or publication. Confirm the revised baseline and portability reassessment during the final targeted independent review.

## Formal M3.1 owner acceptance

On 2026-12-11, project owner Benoît Bouillard explicitly approved RSP-REQ-150 through RSP-REQ-185 and RSP-TST-122 through RSP-TST-146 and formally accepted the M3.1 implementation at `ff5e0b4cd219de1033c69b0063b7735206f25855`, on the basis of the final independent review archived at `85fa7d1106d08823677c64b5bc62adfdef136a8a`, including the documented limitations.

Recorded owner statement (original French):

> J'approuve les exigences REQ-150 à REQ-185 et les cas d'acceptation TST-122 à TST-146. J'accepte officiellement l'implémentation M3.1 au commit ff5e0b4cd219de1033c69b0063b7735206f25855, sur la base de la revue indépendante finale archivée au commit 85fa7d1106d08823677c64b5bc62adfdef136a8a, avec les limitations documentées.

All 36 requirements and 25 acceptance cases are approved; previously approved records retain their status. No normative wording, IDs, typed links, implementation or recorded execution evidence are changed by this acceptance. The final independent review closed all three prior findings. The accepted limitations include the Linux/macOS-only portal generation backend, documented dependency support uncertainties, the 64 MiB interactive loading ceiling not exercised in Chrome, and the hosted Linux workflow not dispatched (the corresponding clipped diagnostic procedure was exercised locally). No broader platform/interpreter verification is claimed.

Evidence: [I7 verification](../verification/m3-1-i7.md), [targeted follow-up](../verification/m3-1-i7-followup.md), [portability reassessment](../verification/m3-1-portability-reassessment.md), and [final independent review](../reviews/m3-1-final-independent-review.md). Historical review and execution records are retained unchanged. Approval is not a new test execution.

Disposition: M3.1 accepted by the owner; ready for release preparation on the basis of this accepted implementation. Validate the approved baseline before merging, preserve implementation and evidence identity, and record actual release verification. Integration into main, version/tag v0.3.1 and publication are separate release actions, not performed by this acceptance commit.
