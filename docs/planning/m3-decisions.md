# M3 functional decision register

Historical original M3 decision register (approved at f923f8579c185fb8707a454774b288882520c8c9). The owner's [scope reduction](m3-scope-reduction.md) and [reduced portal contract](../architecture/m3-portal.md) supersede these obligations for the current review candidate. Retained behavior is defined by the active requirements; deferred decisions do not impose delivery obligations.

The following is a consolidated paraphrase, not a verbatim transcript. The approved conversation is the source of the choices; discrepancies require explicit review, not silent scope reduction.

## M3-D01 — Read-only engineering workbench

**Human choice:** B — Read-only engineering workbench

Rationale: Portal serves human engineering discovery, traceability and review; Git remains authoritative.

Obligations: Provide a read-only engineering workbench for human discovery, consultation and review; never replace Git authoring, approval or machine-readable automation.

Trace: RSP-REQ-065, RSP-UC-018, RSP-TST-034.

## M3-D02 — Personal engineering workspace

**Human choice:** C — Personal engineering workspace

Rationale: Stakeholders without repository access can contribute.

Obligations: Provide independent local personal review data, annotations and explicit feedback exchange without backend or repository access; changes require external Git review.

Trace: RSP-REQ-066, RSP-UC-018, RSP-TST-035.

## M3-D03 — Hybrid navigation

**Human choice:** C — Hybrid navigation

Rationale: Domain navigation plus unified catalogue and global search.

Obligations: Provide engineering domain navigation, a unified catalogue and global search; separate personal workspace and support any subset of artifact types.

Trace: RSP-REQ-067, RSP-UC-018, RSP-TST-036.

## M3-D04 — Context-aware and personalizable dashboard

**Human choice:** C — Context-aware and personalizable dashboard

Rationale: Mandatory authoritative status remains visible.

Obligations: Display integrity, compliance, provenance, blocking validation and evaluation completeness independently; provide descriptive counts and configurable widgets, never infer coverage or implementation progress.

Trace: RSP-REQ-068, RSP-UC-018, RSP-TST-037.

## M3-D05 — Unified catalogue engine with specialized views

**Human choice:** C — Unified catalogue engine with specialized views

Rationale: Common engine for all ten types.

Obligations: Provide unified and specialized catalogues with common and type-specific metadata, resolved relationships, customizable columns and personal actions; support subsets of types.

Trace: RSP-REQ-069, RSP-UC-018, RSP-TST-038.

## M3-D06 — Full-text search with faceted filtering

**Human choice:** B — Full-text search with faceted filtering

Rationale: Local exhaustive search with deterministic ranking.

Obligations: Search IDs, titles, descriptions, Markdown bodies, tags and applicable text metadata globally and within catalogues; support combinable common/type/relationship/diagnostic/personal filters, sorting, reset, saved searches and shareable nonpersonal URL criteria. Distinguish incomplete and absent information; exclude semantic, transitive and dedicated query languages.

Trace: RSP-REQ-070, RSP-UC-018, RSP-TST-039.

## M3-D07 — Common artifact page with contextual sections

**Human choice:** C — Common artifact page with contextual sections

Rationale: Every authored field accessible.

Obligations: Generate common canonical pages with contextual sections, all authored fields, resolved relationships, available diagnostics and provenance; allow inspection and copying of normalized representation and separate personal actions. Distinguish absent, unavailable and nonapplicable.

Trace: RSP-REQ-071, RSP-UC-018, RSP-TST-040.

## M3-D08 — Identity-based URLs

**Human choice:** C — Identity-based URLs

Rationale: Stable canonical identity and relative navigation.

Obligations: Derive unique canonical artifact URLs solely from canonical IDs; preserve URLs across title, content, status, relation and file moves; stable section fragments, relative links, no rewrite. Exclude aliases and historical revision URLs.

Trace: RSP-REQ-072, RSP-UC-018, RSP-TST-041.

## M3-D09 — Semantic navigation with technical traceability

**Human choice:** C — Semantic navigation with technical traceability

Rationale: Bidirectional navigation retains authored edge direction.

Obligations: Present all resolved direct edges in contextual semantic groups with exact authored type, source and target; show related IDs, titles, types and lifecycle; filter, sort and link to applicable catalogue; keep every edge accessible despite pagination. No inferred edges or satisfaction.

Trace: RSP-REQ-073, RSP-UC-019, RSP-TST-042.

## M3-D10 — Progressive graph exploration

**Human choice:** C — Progressive graph exploration

Rationale: Bounded graph with textual alternative.

Obligations: Support multiple roots, depth, expansion, collapse, recentering, type/edge/direction filters, canonical links and explicit omissions; save settings and share nonpersonal criteria; provide accessible textual equivalent. No impact or transitive satisfaction.

Trace: RSP-REQ-074, RSP-UC-019, RSP-TST-043.

## M3-D11 — Integrated hierarchy and decomposition graph

**Human choice:** C — Integrated hierarchy and decomposition graph

Rationale: Only derives_from relationships.

Obligations: Provide coordinated hierarchy, graph and catalogue for derives_from roots, direct parents/children, ancestors and descendants; support multiple parents, unique-ID counts and progressive expansion without enumerating all paths; preserve structural context and personal identity; no assessment propagation.

Trace: RSP-REQ-075, RSP-UC-019, RSP-TST-044.

## M3-D12 — Integrated diagnostic explorer

**Human choice:** B — Integrated diagnostic explorer

Rationale: Preserve authoritative diagnostics and completeness.

Obligations: Search, filter, sort and group available diagnostics by rule, category, severity, outcome, artifact and source location; expose available structured details, related references and completeness; distinguish evaluation, restitution and detail completeness; show artifactless diagnostics, integrate contextual views, copy/export selected diagnostics and personal actions. Never infer resolution.

Trace: RSP-REQ-076, RSP-UC-020, RSP-TST-045.

## M3-D13 — Integrated rule and policy explorer

**Human choice:** B — Integrated rule and policy explorer

Rationale: Independent rule, severity and compliance semantics.

Obligations: Expose installed catalogue, invariant versus policy distinction, definitions, applicability, activation, defaults, configuration and waiver capabilities; show effective severity and origins; retain exact aggregate populations passed/violated/waived/disabled/not_applicable; link available diagnostics. Do not invent per-candidate results, reevaluate or score quality.

Trace: RSP-REQ-077, RSP-UC-020, RSP-TST-046.

## M3-D14 — Dedicated waiver explorer with contextual integration

**Human choice:** B — Dedicated waiver explorer with contextual integration

Rationale: Declared waiver and actual usage are different.

Obligations: Expose all available declared waivers, exact identities, rule and target references, complete rationale and known used/unused/unknown usage; retain waived diagnostic severity, distinguish hygiene and unwaived violations; search/filter and navigate. Never infer unused from missing diagnostics or change waiver declarations.

Trace: RSP-REQ-078, RSP-UC-020, RSP-TST-047.

## M3-D15 — Integrated provenance with configurable source links

**Human choice:** B — Integrated provenance with configurable source links

Rationale: Safe source identity, full Git HEAD, dirty warning.

Obligations: Expose and copy logical source identity, full HEAD, cleanliness, canonical artifact references, relative paths and available locations; optional explicitly configured provider-neutral links to committed sources; warn that dirty HEAD does not identify collected content; no remote discovery, credentials or absolute paths. Exclude Git history.

Trace: RSP-REQ-079, RSP-UC-018, RSP-TST-048.

## M3-D16 — Adaptive engineering and diagnostic portal

**Human choice:** C — Adaptive engineering and diagnostic portal

Rationale: Graph availability controls mode, not policy outcome.

Obligations: Generate full engineering portal only from complete integrity-valid graph, including blocking policy failures; generate diagnostic-only portal for invalid data without authoritative graph, with available diagnostics/rules/config/provenance; never reconstruct partial graph. Operational failures prevent successful generation; dirty allowed; preserve workspace.

Trace: RSP-REQ-080, RSP-UC-017, RSP-TST-049.

## M3-D17 — Configurable publication policy

**Human choice:** C — Configurable publication policy

Rationale: Eligibility separate from generation and disclosure.

Obligations: Support validated, integrity_valid and diagnostic_allowed policies with independent clean requirement; default validated plus clean. Operational/generation failure always blocks. Expose structured eligibility and reasons; external deployment only, preserve previous publication when blocked; no disclosure authorization implied.

Trace: RSP-REQ-081, RSP-UC-021, RSP-TST-050.

## M3-D18 — Generation-oriented build with explicit publication gate

**Human choice:** C — Generation-oriented build with explicit publication gate

Rationale: CLI independently reports validation, generation and eligibility.

Obligations: Provide noninteractive offline build reusing one evaluation pipeline, configurable destination, default generation success even when validation fails, explicit eligibility gate with distinct exit and preserved local portal; operational failure distinct. Preserve M1/M2 commands, reports and exits.

Trace: RSP-REQ-082, RSP-UC-017, RSP-TST-051.

## M3-D19 — Dedicated normalized generator input model

**Human choice:** C — Dedicated normalized generator input model

Rationale: One evaluation execution, no re-evaluation.

Obligations: Consume documented read-only normalized input from same evaluation: graph or unavailable, outcomes, diagnostics, catalogue, settings, waivers, provenance and generation options; keep projections separate; no independent source collection/resolution/evaluation, no required intermediate serialization or external report import.

Trace: RSP-REQ-083, RSP-UC-017, RSP-TST-052.

## M3-D20 — Hybrid static portal with progressive enhancement

**Human choice:** C — Hybrid static portal with progressive enhancement

Rationale: Static fundamental pages, local interactive runtime.

Obligations: Pre-generate addressable HTML with fundamental content, direct relations and provenance without JS; bundle local runtime for interactive features, selective loading; no backend, database, external API/CDN or client engineering evaluation; share architecture across modes.

Trace: RSP-REQ-084, RSP-UC-017, RSP-TST-053.

## M3-D21 — Lightweight modular stack with specialized libraries

**Human choice:** C — Lightweight modular stack with specialized libraries

Rationale: Python generator, HTML/CSS and modular TypeScript.

Obligations: Use Python and native HTML/CSS with modular TypeScript, no required general-purpose frontend framework; compile/bundle during development/release, distribute assets in wheel, no Node/npm for users; control dependency versions/build inputs, assess suitability/security/license/accessibility/reproducibility; no telemetry or remote retrieval.

Trace: RSP-REQ-085, RSP-UC-017, RSP-TST-054.

## M3-D22 — Local HTTP server required

**Human choice:** A — Local HTTP server required

Rationale: HTTP(S) offline; file:// unsupported.

Obligations: Support all applicable functionality through compatible static HTTP(S) without internet; document loopback local hosting; no file:// support, PWA, remote caching or automatic synchronization; storage subject to browser availability.

Trace: RSP-REQ-086, RSP-UC-017, RSP-TST-055.

## M3-D23 — Integrated project configuration with CLI overrides

**Human choice:** C — Integrated project configuration with CLI overrides

Rationale: Defaults < versioned config < CLI.

Obligations: Support optional versioned portal section and defaults without migration of config 0.1/0.2; CLI overrides without writes; expose effective settings/origins subject to publication safety; validate portal settings separately; preferences independent; no scripts, arbitrary templates/CSS/plugins; mandatory indicators and security not removable.

Trace: RSP-REQ-087, RSP-UC-017, RSP-TST-056.

## M3-D24 — Rich Markdown with controlled rendering

**Human choice:** B — Rich Markdown with controlled rendering

Rationale: All authored/imported content untrusted.

Obligations: Render controlled rich Markdown using contextual encoding and allowlist sanitization; no executable scripts, arbitrary HTML/styles, executable schemes or active embeds; no automatic external retrieval; local resources explicitly authorized/bounded; validate external navigation and imports; CSP defense in depth; preserve authored data, apply all modes.

Trace: RSP-REQ-088, RSP-UC-017, RSP-TST-057.

## M3-D25 — Complete engineering data with controlled technical exposure

**Human choice:** C — Complete engineering data with controlled technical exposure

Rationale: Explicit allowlisted publication projections.

Obligations: Preserve complete authoritative graph and authored fields when available plus authoritative results; exclude technical Git internals, remotes, environment, credentials, absolute paths and host metadata; no raw reports/repository copying; apply all files/indexes/manifests; mark diagnostic omissions; never publish personal data; project responsible for disclosure; no audience redaction/access control.

Trace: RSP-REQ-089, RSP-UC-017, RSP-TST-058.

## M3-D26 — Managed staged generation with safe replacement

**Human choice:** C — Managed staged generation with safe replacement

Rationale: Verified staging, managed output ownership and recovery.

Obligations: Validate destination; support nonexistent/empty/compatible managed directories, reject unmanaged, incompatible or unexpected files; protect sources, config, Git and user files, traversal/symlinks/collisions; stage and verify before replacement, preserve prior portal before replacement failure and recover where possible; remove stale resources, prevent concurrent writes; gate rejection retains local portal; no destructive force.

Trace: RSP-REQ-090, RSP-UC-017, RSP-TST-059.

## M3-D27 — Responsive engineering workbench with accessible alternatives

**Human choice:** C — Responsive engineering workbench with accessible alternatives

Rationale: Desktop optimized, mobile consultation/review, WCAG 2.2 AA target.

Obligations: Adapt screen layouts without unnecessary information loss; mobile search, artifact/relationship/diagnostic consultation and annotations; textual graph/decomposition alternatives; target WCAG 2.2 AA, keyboard/focus/semantic labels, status not color-only; static content without JS; light/dark/system themes; modern Chromium/Firefox/WebKit; English UI, preserve original content language.

Trace: RSP-REQ-091, RSP-UC-018, RSP-TST-060.

## M3-D28 — Progressive loading with bounded interactions

**Human choice:** C — Progressive loading with bounded interactions

Rationale: No arbitrary engineering count limits.

Obligations: Preserve M1/M2 collection/evaluation limits; no added artifact/edge validity ceilings; selective loading, no full dataset for basic pages; bounded exhaustive catalogue/search presentation, graph/decomposition limits and explicit omissions; responsive operations, separate configurable presentation from security limits; controlled resource failures; measured benchmarks and regression tests; operational metrics separate.

Trace: RSP-REQ-092, RSP-UC-019, RSP-TST-061.

## M3-D29 — Cross-platform deterministic generation

**Human choice:** C — Cross-platform deterministic generation

Rationale: Same effective inputs yield byte-identical portal.

Obligations: Generate identical paths/bytes/indexes/manifests across OS for equivalent inputs, provenance, settings, versions and dependencies; exclude unrelated environment and timestamps, preserve meaningful ordering; documented canonical serialization and content inventory/fingerprint; exclude personal and operational data; deterministic semantic interactions, not pixel layout; both modes.

Trace: RSP-REQ-093, RSP-UC-017, RSP-TST-062.

## M3-D30 — Hosting-independent relocatable portal

**Human choice:** C — Hosting-independent relocatable portal

Rationale: Build once, host anywhere compatible.

Obligations: Deploy unchanged files on HTTP(S) root or arbitrary nested paths; no host/protocol/port/base knowledge or rewrites; direct canonical/shareable views, independent colocated portals and logical project/origin separation; detect mixed generations; document minimal hosting and examples; hosting access/security/deployment external.

Trace: RSP-REQ-094, RSP-UC-021, RSP-TST-063.

## M3-D31 — Provider-independent CI contract with reference workflows

**Human choice:** C — Provider-independent CI contract with reference workflows

Rationale: Independent validation, generation, eligibility and authorization.

Obligations: Provide generic CLI/status/results for noninteractive offline evaluation/build; retain successful review portals independently of validation; documented verified reference workflows, preserve semantics and previous publication when blocked/unauthorized, separate operational artifacts, least privilege and no untrusted deployment credentials, controlled versions; no branch assumptions or proprietary plugins.

Trace: RSP-REQ-095, RSP-UC-021, RSP-TST-064.

## M3-D32 — Stable public portal and development review artifacts

**Human choice:** C — Stable public portal and development review artifacts

Rationale: Self-host ReqSpindle from approved release wheel.

Obligations: Generate and consult own project as mandatory evidence; retain development/review portals in CI; public GitHub Pages represents latest authorized successfully published release, generated with corresponding installable package; require eligibility and explicit authorization; expose provenance/version; generated files never source inputs; verify package/portability/determinism, retain independent fixtures/review; no historical archive.

Trace: RSP-REQ-096, RSP-UC-021, RSP-TST-065.

## M3-D33 — Complete review workbench with strict engineering boundaries

**Human choice:** C — Complete review workbench with strict engineering boundaries

Rationale: M3 presentation and personal review only.

Obligations: Preserve M1/M2 semantics and collection; exclude coverage/verification assessment, multi-repository/federation, evidence assessment, general change/impact/baseline history, authoritative editing or collaborative approval; generic not ApiScale-specific; no silent scope reduction; optional choices not mandatory, increments allowed under one baseline; scope changes need human approval.

Trace: RSP-REQ-097, RSP-UC-025, RSP-TST-066.

## M3-D34 — Layered verification with requirements-based acceptance

**Human choice:** C — Layered verification with requirements-based acceptance

Rationale: Independent reviews and explicit approval gates.

Obligations: Trace mandatory requirements/use cases to explicit criteria and layered tests; preserve M1/M2 regression, verify semantic fidelity, security, accessibility, performance, portability, workspace, package and self-hosting; risk-based OS/Python/browser matrix; evidence tied to revisions; independent specification and plan reviews before authorization, independent implementation review and blocking findings resolution before human acceptance/release; document deviations.

Trace: RSP-REQ-098, RSP-UC-025, RSP-TST-067.

## M3-D35 — Structured personal workspace with lightweight review organization

**Human choice:** C — Structured personal workspace with lightweight review organization

Rationale: Separate versioned model, one active workspace per project/context.

Obligations: Support preferences, favorites, saved views, explicit ordered review lists and independent annotations; canonical references and stable identities; saved views reevaluate current data, lists change only by user, personal progress distinct; preserve references across modification/absence/unavailability; stable project identity independent of revision/path; one active workspace per browser storage context; no accounts/sync/approval.

Trace: RSP-REQ-099, RSP-UC-022, RSP-TST-068.

## M3-D36 — Structured annotations with optional change proposals

**Human choice:** C — Structured annotations with optional change proposals

Rationale: Lightweight comments to structured proposals.

Obligations: Support comments/questions/issues/change/addition/removal proposals; project, artifact, field, relationship, rule, diagnostic and waiver targets using structured stable references; optional secondary artifact references, title/proposed content/rationale/priority, minimal required body; additions without official ID/schema; declarative author, controlled Markdown; create/edit/archive/restore/delete, searchable contextual views and selective export; no automatic changes or attachments.

Trace: RSP-REQ-100, RSP-UC-023, RSP-TST-069.

## M3-D37 — Automatic local persistence with structured portable exchange

**Human choice:** C — Automatic local persistence with structured portable exchange

Rationale: Local persistence and distinct backup/feedback contracts.

Obligations: Automatically persist structured transactional workspace; versioned JSON backup restore/merge and selective feedback import/export, Markdown feedback export; validate/preview/confirm imports, atomic failure, idempotent identical imports and explicit conflicts; preserve original content/context/author; no unrelated changes; safe migrations, clear storage failure/temp mode, prevent tab conflicts; origin-aware transfer and resource/security controls; no remote sync/signing/encryption.

Trace: RSP-REQ-101, RSP-UC-023, RSP-TST-070.

## M3-D38 — Content-aware annotation provenance with contextual snapshots

**Human choice:** C — Content-aware annotation provenance with contextual snapshots

Rationale: Target fingerprint and bounded original context.

Obligations: Preserve original target/source/HEAD/cleanliness/portal identity, versioned deterministic artifact and applicable target fingerprints independent of unrelated revisions; bounded nonauthoritative snapshots with omissions and selective export; distinguish unchanged/changed/missing/unavailable/incompatible and artifact vs field; incomplete data never implies removal/resolution; preserve original and personal progress, explicit updated context separate; no authenticity claim or impact analysis.

Trace: RSP-REQ-102, RSP-UC-023, RSP-TST-071.

## M3-D39 — Structured feedback intake and controlled engineering handoff

**Human choice:** C — Structured feedback intake and controlled engineering handoff

Rationale: Recipient analysis and responses without authority transfer.

Obligations: Dedicated received feedback view; preserve originals and separate local progress/disposition/rationale/actions; group/select without loss; JSON/Markdown handoffs with context, recommendations and explicit nonauthorization; versioned structured response exchange referencing originals, preserve reviewer and conflicts; optional external references without remote access; change never implies resolution; untrusted content never executed; external Git review/validation/human approval only.

Trace: RSP-REQ-103, RSP-UC-024, RSP-TST-072.

## M3-D40 — Authored content and disclosure boundary

**Human choice:** C — Authored content fidelity with explicit disclosure responsibility (2026-12-10).

Preserve authorized authored engineering values faithfully, including sensitive or operational-looking values, in normalized projections; safe rendering shall not alter underlying values. Exclude incidental unauthorized operational information (automatically discovered credentials, environment variables, remotes, absolute checkout paths and host metadata) via explicit projections, not automatic authored secret detection/redaction. Preserve diagnostic semantics and identify omissions. Apply exposure restrictions to every generated resource, index, manifest and applicable export. Never include personal workspace information in generated engineering resources. Document confidentiality responsibility of project authorities and the possibility of sensitive authored content. Generation and technical eligibility are not disclosure authorization; official publication requires explicit authorization of exact content and context. External confidentiality checks may be used, but automatic secret detection/redaction, audience-specific projections and public/private profiles are outside M3.

Review: SR-007. Refines D24–D25, D32.

## M3-D41 — Browser origin trust and project identity

**Human choice:** C — Explicit origin trust model with stable project identity (2026-12-10).

Distinguish logical project, workspace, generation, hosting path and browser origin. Explicit stable project identity survives normal evolution, cloning, renaming and relocation; independent projects/forks use distinct IDs. Identity is not authentication. Legacy projects without ID can build and consult; persistent association and structured project-bound exchanges require valid identity. Never automatically associate unidentified/mismatched projects; preserve existing data. Separate logical workspaces within a browser storage context without claiming security isolation. Same-origin applications share a trust boundary; mutually untrusted applications requiring confidentiality need separate origins or equivalent external isolation. Communicate trust and persistence limits before activation; allow disabled and clearly nonpersistent modes (not protection from malicious same-origin apps). Same identity and storage context permit reuse; cross-origin/context transfer is explicit export/import. Diagnostic-only retains access with valid identity; otherwise no automatic association. Hosting trust management, authenticated ownership, central identity and automatic cross-origin sync excluded.

Review: SR-017. Refines D02, D22, D30, D35, D37, D38.

## M3-D42 — Configuration backward compatibility

**Human choice:** C — Integrated versioned configuration with command-specific validation (2026-12-10).

Introduce config 0.3 with optional integrated portal section; M3 accepts 0.1/0.2 without migration for validation/build using documented portal defaults. Adoption explicit; no artifact migration; historical executables need not understand 0.3. Document compatibility matrix. Distinguish common parsing/structural safety/version checks, engineering validity and portal-specific validity. Validate/policies independent of portal-specific semantic errors that do not compromise common/engineering interpretation; build checks applicable portal settings; rules independent of project access. Equivalent engineering settings preserve M1/M2 semantics. Support D41 identity; absent optional ID differs from invalid ID. Defaults < project < explicit CLI; invalid applicable values cannot be concealed by overrides. Effective settings origins inspectable. Reject unknown versions without speculation. Document migration, never automatically rewrite config. Preserve supported schemas and public M1/M2 output contracts; no new engineering rules from portal errors.

Review: SR-003. Refines D23, D41.

## M3-D43 — Build and publication outcome semantics

**Human choice:** C — Generation-oriented build with independent outcomes and explicit publication gate (2026-12-10).

Independent validation, generation, activation and eligibility outcomes. Build exit 0 = verified activation and requested gate satisfied; 1 = successful activation but explicit eligibility gate rejected; 2 = invocation, portal config, operational, generation, activation or transport failure when deliverable. Existing commands unchanged. Versioned structured build result records stages, established facts, outcomes, effective policy and reasons; distinguish unestablished from negative. Operational evaluation/restitution failures prevent successful generation. Invalid engineering input may yield diagnostic-only if safe valid settings independently established; invalid applicable portal config blocks; no speculative interpretation of invalid common/unsupported config. validated requires M2 validation exit 0 independently of compliance classification; integrity_valid requires complete integrity-valid activated engineering portal; diagnostic_allowed permits either activated mode. Required clean provenance must be established, unknown fails. Gate rejection preserves output; post-activation transport failure does not independently require removal. Missing/malformed/incomplete/unverifiable result blocks automated publication. Eligibility independent of disclosure/deployment authorization. Official authorization binds exact content, source provenance, generator identity, audience and destination; changed content needs renewed authorization; verify actual payload. Distinct development/privileged workflow trust and permissions; immutable privileged dependencies; prevent stale publication replacing newer authorized release, explicit rollback authorization. Designated human authorities and external processes retain approval/disclosure/deployment responsibilities; no proprietary authorization/signature/remote deploy capability required.

Review: SR-005, SR-016. Refines D16–D18, D31–D32, D40.

## M3-D44 — Managed output protection and recovery

**Human choice:** C — Verified managed replacement with recoverable activation (2026-12-10).

Stage, verify, then activate. Validate destination before modifying existing content; permit nonexistent, empty or compatible verified managed output only. Versioned ownership and inventory contract; marker alone insufficient. Check existing inventory and fingerprints, reject unexpected/missing/modified files, incompatible ownership and unmanaged nonempty destinations; no unrestricted destructive override. Protect sources/config/Git/unrelated files throughout staging, activation, recovery and cleanup. Resolve physical paths, containment, aliases, overlapping directories, symlinks, junctions and case behavior. Output and temporary resources must not enter collection or change observed Git cleanliness; in-repo destinations only if safely excluded from both; no automatic ignore/config edits. Prevent conflicting concurrent overlapping operations. Verify complete staging before affecting prior active output; preactivation failure preserves prior output. Maintain recoverable state and restore prior generation where technically possible. Temporary local unavailability permitted. Verify new active generation; never report mixed/incomplete output as success. Distinguish unchanged, activated, restored, recovery-required and unknown destination states. Safe documented recovery on subsequent invocation; remove only established owned safe resources; failed recovery preserves recoverable data. No obsolete resources in successful replacement, including graph removal on diagnostic-only transition. Personal data independent. D43 gate/transport semantics apply. Verify nominal, boundary, concurrency and injected failures on all supported OSs. No uninterrupted availability guarantee, historical retention or destructive override.

Review: SR-012. Refines D26, D29, D43.

## M3-D45 — Safe rendering and authorized resources

**Human choice:** C — Controlled engineering Markdown with explicitly authorized resources (2026-12-10).

Mandatory controlled Markdown: headings, paragraphs, emphasis, strikethrough, lists, tables, quotations, inline/block code, internal links, explicit external navigation and authorized local images. Advanced math/diagrams/highlighting optional only with established security, portability, accessibility and reproducibility. Unsupported content safely textual/structured without changing normalized values. Treat authored, diagnostic, config, URL, imported workspace and feedback content as untrusted across static/dynamic surfaces; context-aware encoding, validated structure, controlled rendering. No arbitrary HTML, scripts, executable schemes, authored CSS, active embeds or executable extensions. No automatic remote retrieval in generation/browsing; validated external navigation only explicit user action. Versioned explicit resource authorization; reference alone insufficient. Confine physical paths including symlinks/junctions, formats and resource bounds. Controlled build-stage resource collection separate from authoritative evaluation; generator consumes authorized inputs without arbitrary filesystem reads. Active-capable formats only under established safe processing. Unsupported/missing/unauthorized resources explicitly omitted or safe fallback; no engineering failure inference. Operational/unsafe processing fails per D43; portal diagnostics separate. D40 applies; resources and processing options participate in deterministic identity. Explicit provider-neutral validated source links; committed content not claimed exact for dirty inputs absent established correspondence; disclose location limitations. Same rendering protections for annotations/imports. CSP defense in depth, no host-specific safety dependency. Verify all modes/surfaces/files/import previews. No arbitrary repository publication, active authored content, unrestricted attachments, remote auto-fetch or custom executable extensions.

Review: SR-008. Refines D15, D19, D24, D40.

## M3-D46 — Static consultation and hosting guarantees

**Human choice:** C — Complete static engineering consultation with progressive interactive enhancement (2026-12-10).

Complete static consultation of published authoritative information without JS: dashboard, catalogues, detail/authored fields, normalized representation, all direct relationships, available diagnostics, rules/policies, declared waivers and provenance. Adapt to both modes; exhaustive static pagination without silent limits. Interactive search/filter/graph/decomposition/personalization/workspace may require JS but not exclusive access to mandatory static information. Mandatory status/provenance/completeness visible regardless of JS/preferences. Distinguish unavailable functionality/data, incomplete and established empty. Each static page uses one consistent generation, exposes identity/provenance. Interactive resources carry compatibility identity; verify before combining including late loads, refuse/degrade on missing/incompatible data. No transactional consistency claim across independently served cached static documents; document no-JS detection limits. Canonical artifact URLs generation-independent; technical resources may be content/generation addressed. Minimal static HTTP(S) contract with MIME, relative navigation/direct pages, no backend/rewrites/external runtime/provider config; safety independent of custom headers. Document cache/browser/secure-context assumptions. Relocate same files; workspace per D41. Offline external network with access to static host. Verify nominal/degraded/negative cases; no arbitrary hosting failure transactional guarantee or JS-free interactive search/graph requirement.

Review: SR-009, SR-011. Refines D20, D27, D30.

## M3-D47 — Search and graph interaction semantics

**Human choice:** C — Explicit deterministic consultation and traversal semantics (2026-12-10).

Library-independent documented search/filter/sort/traversal. Search IDs, titles, descriptions, Markdown, tags and applicable text metadata; no implicit related content or private workspace content in authoritative matches. Case-insensitive documented Unicode normalization, all-term and quoted expression matching; no authored changes. Exact ID priority, deterministic relevance and canonical ID tie-break, explicit sorts. OR within facet, AND across facets and query. Distinguish match/nonmatch/unknown/nonapplicable/unavailable; incomplete diagnostics not proof of negative filter. Communicate population/result completeness, failures not empty. Saved criteria reevaluated on compatible current data. Validated shareable URL state created explicitly with preview, exclude private criteria/identities/progress. Graph only resolved authored edges; multiple roots, max steps depth, direction/type filters; union reachable identities without duplicates, preserve edge identities/direction. Artifact display filters preserve necessary context without invented edges; roots remain identifiable. Progressive expand/collapse/recenter. Decomposition only derives_from child to parent, deterministic roots/parents/children/ancestors/descendants, unique-ID counts, multiple occurrences same identity; personal actions canonical. Avoid cycles/unbounded path enumeration. Depth/display/processing budgets distinct from engineering validity; explicit partial results, exact omission counts only when established, distinguish explored from unknown. Static direct edges exhaustive. Equivalent data/criteria produce same semantic results, not necessarily visual layout/animation. Independent result/order/edge/completeness/boundary tests. No query language, semantic search, transitive satisfaction, impact or inferred edges.

Review: SR-013. Refines D06, D10–D11, D28.

## M3-D48 — Accessibility, performance and resource protection acceptance

**Human choice:** C — Measurable quality contract with calibrated acceptance budgets (2026-12-10).

Measurable accessibility/usability/performance/protection criteria. Target applicable WCAG 2.2 AA with documented requirements, automated and representative manual critical workflows; deviations justified and explicitly accepted, no external certification. Keyboard, semantics, accessible controls/focus, non-color-only status; textual graph alternatives preserve semantics. Desktop/tablet/mobile without unnecessary information restrictions. Preserve prior OS/Python support; document browser/features/configurations and distinguish engine automation from real-browser/device verification. Reproducible small/medium/large/stress workloads, dense/deep/high-degree/multiparent graphs and personal workloads. Define procedures, environments, metrics and objectives; calibrate, independently review and approve numeric budgets/protection thresholds before implementation authorization; no weakening without renewed authorization. Separate engineering validity, generation protection, processing/display and workspace limits; no added authoritative artifact/edge caps. Resource exhaustion controlled D43/D44 failure; interactive limits explicit partial/unavailable. Ingestion bounds on bytes, structure, entities, refs, text and work before unsafe interpretation or mutation; safe parse/schema/semantic checks before confirmation, preview no persistent mutation. Reject invalid/unsupported/ambiguous/oversized packages without silent truncation/partial import. Distinguish confirmed local storage, pending, temporary and failed; not guaranteed backup. Explicit denial/quota/transaction/migration/storage loss behavior; preserve committed data where possible, recoverable temporary changes, no silent reset; export/recovery and mode limitations. Revision-bound evidence. No unmeasured claims, silent threshold reduction/loss or mandatory certification.

Review: SR-014, SR-018. Refines D27–D28, D34, D37.

## M3-D49 — Workspace identity, versioning and merge semantics

**Human choice:** C — Stable entity identities with immutable contribution revisions and controlled merge (2026-12-10).

Stable personal identities distinct from engineering IDs: annotation, immutable revision, review record, package and workspace transaction revision. Working content independent from exchanged revisions; equivalent exports reuse revision, changed content/context yields distinguishable revision. Imported originals immutable; new revisions preserve old. Independent reviewer records per revision. Idempotent entity/revision dedup independent of package; conflicting immutable identity never overwrites original. Separate full restore and controlled merge; restore explicitly confirms replacement with backup/recovery opportunity; merge preserves existing unless explicit conflict resolution. Mutable conflicts no timestamp last-write-wins; may keep both with separate IDs and origin refs. Preserve applicable identities/attribution, reject automatic cross-project association; missing engineering target not invalid personal data. Archive distinct from delete; minimal deletion references prevent silent resurrection without retaining deleted content; confirmed full erasure possible, no remote deletion implication. Review list membership/progress/context per entry, independent across lists; favorites and annotation targets canonical. Restore preserves restored workspace ID, merge destination ID, independent workspaces distinct; transfer not sync. Preview bound to transaction revision; changed state revalidate and renew confirmation if effects differ; transactional concurrency protection. Distinct versioned backup/feedback/handoff/response contracts; Markdown not machine import. Independent acceptance for identity/revision/restore/merge/delete/conflict/concurrency. No exhaustive edit history, distributed VCS, automatic sync or central collaboration.

Review: SR-019. Refines D35–D39.

## M3-D50 — Annotation target identity and contextual comparison

**Human choice:** C — Target-specific comparison with versioned fingerprints and bounded context (2026-12-10).

Structured project/artifact/field/relationship/rule/diagnostic/waiver target identities independent of presentation; document supported annotation-target associations without engineering authority; new artifact proposals need no official ID. Distinguish original target/provenance/target fingerprint/optional artifact fingerprint/bounded snapshot. Artifact profile authored values/outgoing edges independent of Git, location, generation, inbound edges, evaluation and personal data. Field selectors stable; no silent positional reassociation, whole collection when no stable elements; distinguish absent/null/empty/unavailable. Relationship exact source/type/target, changed endpoint/type not replacement. Rule definition separate from settings/results. Diagnostic comparison requires established identity/profile; others annotatable without speculative comparison; absence only with sufficient complete population, no resolution inference from absence/off/omission/unavailability. Waiver declaration separate from authoritative usage, no client reevaluation. General/new-artifact proposal provenance without meaningless comparison. Deterministic versioned profiles identify scope/version/algorithm; unknown profile not changed. States unchanged/changed/missing/unavailable/incompatible/not_applicable, per-target precedence/evidence; missing only established absence in complete applicable population. Bounded nonauthoritative snapshots with completeness separate from fingerprint completeness. Explicit optional context/provenance export selection preserves correlation. Original and exchanged contexts preserved; explicit refresh separate, subsequent exchange revision per D49. Personal progress/disposition independent; no automatic resolution/rejection/deletion/reassociation/reset or engineering conclusions. Independent target matrices and canonical vectors. No baseline history, suspect links, impact or automatic resolution.

Review: SR-020. Refines D38, D49.

## M3-D51 — Feedback correlation and response handling

**Human choice:** C — Revision-bound bidirectional feedback with explicit engineering authority boundaries (2026-12-10).

Bidirectional structured stakeholder/reviewer exchange without repo access. Preserve original contributor, identity/revision/content/context per D49/D50; recipient review independent. Separate progress, disposition, response, context comparison and authoritative lifecycle. Dispositions nonauthoritative: undecided, recommend_acceptance, recommend_partial_acceptance, recommend_rejection, clarification_required, already_addressed, defer, out_of_scope; no approval/rejection/implementation/verification/resolution inference. Independent reviewer records/responses, no voting/ordering/aggregation authority. Stable response identities and exact annotation/revision references; exchanged responses immutable, changed subsequent response distinct without overwrite. Earlier revision responses stay attached to exact revision; valid unresolved responses independently inspectable, correlate when exact original arrives, never recreate deleted content. Mismatch/conflict/dedup/transaction per D49. Declared attribution not authentication. Explicit export selection/preview for feedback/handoff/response, no optional context/private review disclosure without confirmation. Handoff preserves selected originals/revisions separately from rationale/recommendations/actions; JSON/Markdown communicate untrusted content, nonauthoritative review and external authorization boundaries to humans/agents; content not executable instruction or repo authorization. External authorized engineering process only. Optional declarative issue/commit/PR/decision/release refs without service access or validation/outcome inference. Response/context independently observable across generations; no automatic resolution/archive/delete/lifecycle change; user controls archive/delete. Distinct versioned JSON backup/feedback/handoff/response, Markdown feedback/handoff/response. No centralized collaboration, AI integration, auto transmission, authenticated collaboration, automatic changes or authoritative resolution. Verify independent revision correlation, reviewers, out-of-order exchange, disclosure and authority scenarios.

Review: SR-021. Refines D39, D49–D50.

## Integration status

Human functional decisions D01–D51 complete. This register is a consolidated paraphrase of explicit human choices, not a verbatim transcript. D40–D51 refine the earlier decisions; precise requirements, contracts and independent acceptance oracles still require correction and review. No formal specification approval, implementation authorization, or finding closure is implied. See [review resolution tracker](../reviews/m3-specification-resolution.md).

## M3-D52 — Independently validated diagnostic generation

**Human choice:** C — Independently validated diagnostic generation (2026-12-10).

Permit diagnostic-only generation after normal engineering configuration rejection only when the common envelope is structurally trustworthy and applicable portal settings independently established and valid. Preserve authoritative M2 rejection and available diagnostics; never use rejected engineering settings to authorize discovery, resources or dependent evaluation. No reconstructed graph, settings, waivers, results or provenance. Independently established portal project identity may remain available without implying engineering validity. Unsupported version, malformed/ambiguous/unsafe common envelope, invalid portal settings or operational loading/evaluation/restitution failure prevent generation. Distinguish normal engineering rejection, build configuration rejection and operational failure. Managed destination, security, disclosure and activation obligations apply. D43 eligibility unchanged; unknown cleanliness cannot satisfy require_clean. Successful diagnostic-only output is not validation success or publication authorization. Independently verify positive, negative and boundary cases.

Trace: SR-005; refines D16–D18, D42–D43.

## M3-D53 — Immutable contributions with attributed disclosure projections

**Human choice:** C — Immutable originals with attributed disclosure projections (2026-12-10).

Preserve D49 immutable exchanged revisions. Downstream engineering handoff may select exact complete revisions or distinct typed limited disclosure projections. Preserve project, annotation and revision identity, original attribution, type, target, original contribution text and necessary correlation information. Define mandatory/optional fields; permit explicit exclusion of optional snapshots/provenance and independent review information, distinguishing omitted from originally unavailable. Projection is not original: independent versioned identity and content fingerprint, equivalent re-export may reuse identity; differing projections never conflict with original revision or allocate contributor revisions on their behalf. Reviewer summaries/reformulations/rationale/recommendations/actions separately attributed. Responses correlate exact original revision and may reference projection; partial-context basis explicit, no inference of complete access. No reconstruction of undisclosed data; applicable imports never promote projection to original. Handoff import not mandatory. Digests not authenticity or verification of undisclosed bytes. JSON and Markdown distinguish originals, projections, omissions and reviewer information; preserve D40/D49–D51 and external engineering authority boundary. Independently test disclosure, identity, immutability, response correlation and confidentiality.

Trace: SR-021; refines D39, D49–D51.

## Second review decision status

D01–D53 human choices complete. The preceding summaries are consolidated normative decisions, not verbatim transcripts. Second independent review of 591f376 identified 14 resolved original findings, 11 partial (10 blocking), and two new Major blockers. No specification approval or implementation authorization.
