# M3 functional decision register

Status: human choices approved in design discussion; formal specification remains draft pending independent review and human baseline approval. Base: v0.2.0 / 51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3.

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
