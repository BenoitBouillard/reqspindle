# M5 functional decisions

Baseline: `8ed0923d637f284491b7f064513434425c7af21d`.

M5 concerns generic multi-repository collection with the current engineering model (RSP-REQ-028–030). Hierarchical systems engineering remains [deferred](hierarchical-engineering.md). Functional decisions are recorded individually; this register does not authorize implementation or artifact lifecycle changes.

## M5-D01 — Federated project and local source configuration (approved)

On 2026-12-14, the project owner explicitly agreed ("Je suis d’accord avec cela") to the federated configuration principle presented in the functional discussion against the baseline above.

- A project-level configuration identifies the participating local repositories and their physical locations.
- Each source repository owns and versions its local engineering configuration, including its artifact selection and namespace declarations. The federation does not duplicate those local declarations.
- Repository paths are centralized in the federating configuration. Local configurations need not contain reciprocal physical paths to other repositories.
- Engineering relationships use stable artifact IDs independently of repository location. Incoming relationships are derived from authored outgoing relationships over the collected graph; no reciprocal authored link is required merely for reverse navigation.
- A repository-focused workflow should be able to consult other participating sources through the federation rather than requiring redundant path declarations.

The exact configuration schema and file placement rules, source-root authorization, namespace ownership, explicit logical dependency declarations and their semantics, project-wide and source-focused validation, incomplete collection behavior, and CLI syntax remain open for subsequent decisions. Examples discussed are illustrative and are not an approved interface. Compatibility with existing single-repository projects remains a specification topic.

This is approval of the functional configuration principle only; it is not specification approval or implementation authorization.

## M5-D02 — Source location and authorization (approved)

On 2026-12-14, the project owner selected option B ("Plutôt B pour rester pragmatique") in the functional discussion against revision `3c22f2d7c17d561c143dc603fb348f837855bf29`.

- The federating configuration may identify local source repositories using relative or absolute paths, including repositories outside the federating directory.
- Relative paths resolve from the directory containing the federating configuration, not the current working directory. Prefer relative paths in shared configurations for portability.
- Selecting a trusted federating configuration is sufficient to select its declared source roots; no additional per-root confirmation or authorization flag is required solely because a root is outside the federating directory. Document that selecting such a configuration grants read access to its declared sources.
- Each source is an independent local Git repository root. Collection remains read-only and offline, with no automatic cloning, fetching, checkout or branch changes.

This decision relaxes the location restriction, not the security boundary within each admitted source. Existing confined collection, safe Git inspection and resource limits remain applicable; precise root admission, redirection, duplicate or overlapping root handling and failure behavior are to be specified. Local source configurations do not acquire authority to discover additional repositories implicitly.

This approval is a functional decision, not approval of a complete security contract, specification or implementation authorization.

## M5-D03 — Exclusive namespace ownership (approved)

On 2026-12-14, the project owner selected option B ("Ok, donc B") in the functional discussion against revision `30439953ee78d0471f9a71b4f9bb0dda7f69b7e5`, following clarification of cross-repository reading and relationships.

- A source repository may own multiple namespaces; each namespace has exactly one owning source within a complete federated project. The local engineering configuration declares owned namespaces.
- An artifact declaration must belong to a namespace owned by its source. Detect conflicting namespace ownership during global validation.
- Namespace ownership restricts artifact declarations, not consultation or relationship targets. All collected artifacts are available through the unified graph, and existing typed relationships can cross namespace and repository boundaries.
- Namespace ownership is not a filesystem or Git write-permission mechanism. The federation determines which repositories are collected.
- Exclusive ownership permits local candidate-ID discovery without inspecting other repositories; the exact multi-source next-id interface and behavior remain subject to a subsequent decision.

Explicit dependency declarations versus dependency information derived from authored relationships were discussed; the latter was proposed to avoid redundant configuration. The final dependency and incomplete-collection semantics remain open. Global identifier uniqueness, diagnostic details and configuration format are addressed separately.

This is functional decision approval only, not specification approval or implementation authorization.

## M5-D04 — Global identifier uniqueness and local allocation (approved)

On 2026-12-14, the project owner explicitly approved ("Oui") the proposal presented in the functional discussion against revision `c404035a248cdacc85ac10e6588322fe449e3f96`.

- Artifact identifiers are unique across the complete federated collection. Duplicate declarations are integrity errors whether they occur in one repository or across repositories.
- A declaration outside its source's owned namespaces and conflicting namespace ownership are errors, including ownership conflicts without duplicate artifact IDs. Identical titles with distinct IDs are permitted.
- Moving an artifact within its owning repository preserves its ID. A complete namespace may be transferred to another repository by moving its artifacts and updating the ownership declarations consistently. Preserve artifact IDs and relationships during such a transfer; a complete collection with conflicting ownership or duplicate declarations remains invalid.
- Candidate ID allocation remains local to the owning repository, using the current configured files independently of Git history. It is advisory, without reservation. Conflicts arising from concurrent branch development are resolved at merge time. Existing historical non-reuse and lifecycle governance remain applicable.

Exact diagnostic contracts, transfer procedures and multi-source next-id invocation remain specification topics. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D05 — Cross-source resolution and derived dependencies (approved)

On 2026-12-14, the project owner explicitly approved option B ("Oui") in the functional discussion against revision `821d3bd0fed7cfe25c98c099264a48510b33f175`.

- Retain the existing typed relationship vocabulary and syntax. Resolve relationships by artifact identifier against the unified collection, independently of source repository and namespace boundaries.
- Derive cross-source dependencies from authored relationships; do not require explicit dependency declarations or introduce configurable architectural dependency restrictions in M5.
- Derive incoming relationships from authored outgoing relationships; do not require duplicate reciprocal declarations for navigation.
- Reciprocal dependencies between repositories are permitted, subject to existing artifact-level integrity rules. Repository-level dependency cycles alone are not errors.
- The federation selects the sources; derived dependencies do not trigger repository discovery, cloning, fetching or implicit authorization.

Missing and incomplete source behavior, validation scope and the presentation of derived dependencies remain to be specified. This decision does not change the existing relationship semantics or authorize implementation or artifact lifecycle changes.

## M5-D06 — Local and global validation (approved)

On 2026-12-14, the project owner explicitly approved option B ("Ok pour B") in the functional discussion against revision `d389936a1bcce314f816b30bfee46ee7c167b747`, following clarification of the need to work with a single repository in isolation.

- Support both local validation of a single source repository without requiring other repositories and global validation of all sources in a federation.
- Reuse the same validation engine with explicit scope and evaluability semantics rather than independent rule implementations.
- Local validation checks schemas, artifact structure, locally declared namespace ownership, local identifier uniqueness and internal relationship integrity. An unresolved target in a locally owned namespace is an error; an otherwise structurally valid relationship to a namespace not locally owned is external and its target-dependent checks are not evaluated. This does not establish that the external target exists or that its namespace belongs to the federation.
- Global validation checks ownership, identifier uniqueness, relationships and applicable engineering policies across the complete collection. Missing targets in a complete collection remain errors.
- In local validation, evaluate only rules and policies whose required facts are available. Do not equate unavailable cross-source facts with absent artifacts, missing coverage or unused artifacts. Expose unevaluated checks and external relationships explicitly; do not present local results or incomplete coverage as global results.
- A successful local validation is not evidence of global consistency or eligibility for official federated portal publication. The local workflow supports independent development, source-local CI and coding agents with only one checkout. Global validation remains the integration workflow.

The CLI syntax, distinction between standalone single-repository projects and local validation of federated sources, exact rule/policy evaluability, report states, exit codes, incomplete federation behavior and publication gates remain to be specified. This decision does not authorize implementation or artifact lifecycle changes.

## M5-D07 — Independent Git revisions and source provenance (approved)

On 2026-12-14, the project owner explicitly approved option A ("Oui, liberté totale : À") in the functional discussion against revision `b3de18e9f138b2b8d7a8d7daa9da484fb9468162`.

- Collect the current configured files of each source independently, without prescribing branch names, branch alignment, expected commits or clean worktrees for engineering validation. Detached HEAD is supported. Preserve the existing Git inspection and resolvable-HEAD requirements.
- Record source-specific provenance and collection information: logical source key, declared namespaces, current branch or detached HEAD, full resolved HEAD commit, clean/dirty state, artifact count and collection outcome. Expose provenance in the applicable reports and portal, with explicit unavailable facts where inspection or collection fails.
- Dirty sources and different branches are not by themselves engineering validation errors. The observed HEAD of a dirty worktree does not identify its exact collected content. Structural validation does not establish semantic or implementation compatibility across revisions.
- ReqSpindle observes the repositories; it does not switch branches, synchronize, fetch or modify their state.
- Preserve applicable portal publication gates. Expected revision combinations, pinned release manifests and reconstruction belong to M8, not M5.

Exact provenance representation, failure states, deterministic reporting and the aggregate publication gate remain specification topics. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D08 — Missing or invalid sources in global collection (approved)

On 2026-12-14, the project owner explicitly approved option B ("Oui") in the functional discussion against revision `0a1c33998dc708dd83590fd5114fec9729b48495`.

- Every source declared by the federation is required for successful global validation. Do not introduce optional sources in M5.
- If a source is absent, inaccessible or cannot be collected completely, report the failure and continue collecting other independently accessible sources for diagnostic purposes, subject to existing safety and resource limits.
- Global validation cannot succeed with an incomplete collection. Do not silently fall back to local validation or treat an unavailable source as an empty one.
- Report source-level collection outcomes and definite errors; distinguish checks that are not evaluable because required facts are unavailable. Do not infer missing external targets, absent incoming relationships or other negative facts merely from incomplete collection.
- Global coverage indicators are unavailable when the collection is incomplete. An incomplete federation is not eligible for official global portal publication. The separately selected local validation workflow remains available under M5-D06.

Precise failure precedence, diagnostic and report contracts, continuation limits and diagnostic-only portal behavior remain specification topics. This decision does not authorize implementation or artifact lifecycle changes.

## M5-D09 — Source-owned policies and waivers (approved)

On 2026-12-14, the project owner explicitly approved option B ("Oui") in the functional discussion against revision `c8e2a88b755d8fa34b94bfed696cb238276d6e8e`.

- Each source repository owns and versions its engineering policy configuration and waivers. Do not introduce federation-level policy overrides or configuration precedence between sources in M5.
- In global validation, evaluate applicable policies using the complete unified graph, with the policy settings of the source owning the artifact concerned. Cross-source relationships contribute to policy evaluation exactly as equivalent local relationships do.
- The source responsible for an artifact defines its applicable waivers, subject to the existing waiver eligibility and exact matching rules. Preserve the independence of engineering facts from severity settings and waivers.
- In local validation, use the local source settings and the evaluability semantics approved in M5-D06. Do not infer negative global facts from unavailable sources.
- Structural integrity rules remain common, mandatory and non-waivable.

The attribution of policy candidates and diagnostics involving several sources, waiver scope and hygiene, contextual activation, effective configuration reporting and configuration schema details remain specification topics. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D10 — Local candidate identifier discovery (approved)

On 2026-12-14, the project owner explicitly approved option A ("Oui, A") in the functional discussion against revision `fe10cad4f57b57d872d4016ba5cb670dba1f1aa7`.

- Keep next-id strictly local to the source repository owning the requested namespace. Do not introduce federation-level candidate allocation or namespace-to-source routing for this command.
- Preserve the approved M3.2-20 behavior: inspect current files selected by the local configuration, independently of Git, without inspecting other repositories or historical revisions.
- Candidate IDs remain advisory; do not reserve identifiers. Resolve conflicts between concurrent branches at merge time, preserving historical non-reuse and the existing engineering conventions.
- Preserve the existing algorithm and supported local invocation semantics. Adapt only the configuration integration necessary to recognize the local source configuration.

The exact configuration schema and rejection of federation-level invocation remain specification topics. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D11 — CLI contexts and source-focused restitution (approved)

On 2026-12-14, the project owner explicitly approved ("Oui") the CLI approach presented in the functional discussion against revision `fef9bc2bfec301d83ca3002caae75e33a556b38b`.

- Retain the existing command set and project selection through --project. Distinguish standalone single-repository, federated-source local and complete federated project contexts explicitly in configuration; do not weaken existing standalone validation.
- Validate, build and query operate in the selected context. Policies reports local settings in local contexts and source-specific settings in a federation.
- Support optional source-focused filtering for applicable federated CLI restitution. A source filter on validation changes presentation, not collection, global validation outcome or exit status; the global outcome remains available.
- Next-id and init remain local operations; do not introduce federation-level initialization or candidate-ID allocation. Provide documented federation configuration examples. Rules and docs retain their existing purpose and behavior.
- Do not introduce repository-management commands.

Exact CLI options, supported filters by command, machine-readable reporting and compatibility, local portal limitations and configuration schema remain specification topics. Illustrative commands in the discussion do not establish the final syntax. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D12 — Unified portal and source-aware consultation (approved)

On 2026-12-14, the project owner explicitly approved option C ("Oui") in the functional discussion against revision `929bb6cc01c1057a0016502dba21caa686797b21`.

- Generate one unified static read-only portal for the federated project, with transparent navigation across repositories and a source dimension for consultation and filtering.
- Extend existing views proportionately: dashboard summary by source, source-aware catalogues, search, artifact details, graphs, diagnostics, policies, waivers, matrices and provenance. Provide a Sources view showing the participating repositories, namespace ownership, observed Git provenance and derived dependencies.
- Source filters select the presentation population without altering authoritative global engineering facts or validation results. Retain artifact identity-based navigation and URLs independently of the owning repository.
- Support independent local portal generation for a federated source, explicitly identifying the local scope and its limitations, including unresolved external references. Do not present local facts as complete federated results.
- Retain the existing static portal architecture; do not require separate interoperating portals, duplicate authored engineering data or introduce the deferred hierarchical systems engineering views.

Detailed view contracts, source filter semantics, coverage indicators, source links, resource handling, diagnostic-only generation and publication gates remain specification topics. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D13 — Multi-source traceability and coverage (approved)

On 2026-12-14, the project owner explicitly approved ("Oui") the proposal presented in the functional discussion against revision `3e605127af5d24ea3d47957b87e5e58074ab52c5`.

- Preserve M4's authoritative coverage definition, eligibility, approved-requirement population, direct and descendant coverage distinctions, and independence from policy configuration and execution evidence.
- In a complete valid federated graph, compute coverage using eligible tests from all sources regardless of the owning source of the requirement. Apply the same existing typed relationship semantics to requirement-to-test and requirement-to-allocation matrices.
- Add source as a requirement-population filter. Source-specific coverage selects requirements owned by the selected source or sources, retaining all eligible tests in the complete graph. Count each requirement once; do not aggregate percentages by unweighted averaging.
- Add an informative cross-source matrix counting eligible verification relationships by requirement-owning source and test-owning source. These relationship counts are distinct from counts of covered requirements and coverage percentages.
- Adapt CSV and JSON traceability exports to identify source ownership and preserve deterministic results.
- In a federated-source local context or an incomplete federation, authoritative global coverage and source-filtered global coverage are unavailable. Locally observed verification relationships remain consultable with clear scope limitations; do not extrapolate a global percentage from them. Preserve normal coverage behavior for standalone single-repository projects.

Exact matrix and export representations, filter contracts and unavailable states remain specification topics. Do not introduce new relationship types or coverage rules. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D14 — Federated portal generation and official publication (approved)

On 2026-12-14, the project owner explicitly approved option A ("Oui") in the functional discussion against revision `0ec2655842a18a331fbcceebc74c71698d868486`.

- Preserve the distinction between local consultation output and official publication. Local generation may use different branches and dirty worktrees, subject to existing generation and safety rules. A federated-source local portal explicitly identifies its limitations. An incomplete federation may produce diagnostic-only output subject to safe generation prerequisites; it is not eligible for official global publication.
- Official publication of a federated portal requires complete collection of all declared sources, satisfaction of the applicable publication policy, clean worktrees for all participating repositories, explicit human acceptance of the engineering baseline and separate human authorization to publish.
- Record the actual full source revisions and observed state. Do not require aligned branches, main, tags, a product release or a predeclared expected-commit manifest. Preserve the separation between engineering baseline acceptance, portal publication and product release.
- Do not introduce revision selection, pinned historical baseline reconstruction or repository synchronization in M5; these remain outside its scope.

Exact aggregate gate representation, federation configuration provenance and integrity, diagnostic-only generation prerequisites, output confinement, and publication verification remain specification topics. This approval does not authorize implementation, artifact lifecycle changes or actual publication.

## M5-D15 — Backward compatibility and explicit configuration contexts (approved)

On 2026-12-14, the project owner explicitly approved ("Oui") the compatibility proposal presented in the functional discussion against revision `aa6ffbf0a50cb7802d0e0a22f3a5efa54fc3d943`.

- Multi-repository operation is optional. Existing valid single-repository configurations remain supported as complete standalone projects without migration. Preserve their validation and engineering semantics, including errors for unresolved targets; do not silently reinterpret them as partial federated sources.
- Introduce a new configuration version with an explicit distinction between standalone projects, local configurations of federated sources, and federating configurations. The context names discussed are provisional.
- Preserve supported artifact schemas, stable identifiers, relationship types, policy and waiver semantics, existing CLI invocations and the local next-id behavior, subject to the explicitly approved source-context and federation extensions.
- Version changed machine-readable output families independently as needed. Do not silently present an incompatible format under an unchanged version. Historical output consumers may pin the corresponding earlier executable.
- No automatic rewriting or migration of existing project files. Document supported versions, context selection, any output compatibility changes, and optional manual adoption of federation.

Exact schemas, version discriminators, scoped contract supersessions, output version transitions and regression criteria remain specification topics. This approval does not authorize implementation or artifact lifecycle changes.

## M5-D16 — Documentation and acceptance scope (approved)

On 2026-12-14, the project owner explicitly approved ("Oui") the final functional decision presented in the discussion against revision `9fbc79eea605a9c585d1356c11a628d76a3eaa22`.

- Extend the existing guides with federated configuration, namespace ownership and transfer, cross-source traceability, independent source development, local versus global validation, AI-agent workflows, source-local and integration CI, local and global portal generation and official publication, and optional adoption without standalone migration.
- Use a generic synthetic demonstration with three independently versioned local repositories (demo-system, demo-server and demo-firmware); do not depend on real ApiScale checkouts. Actual ApiScale adoption remains M6.
- Derive formal, independently verifiable requirements and acceptance test definitions from M5-D01–D16 and the following agreed acceptance themes. Identifiers below are working references, not allocated engineering artifact IDs.

| Reference | Acceptance theme |
| --- | --- |
| AC01 | Collect several independent local Git repositories. |
| AC02 | Resolve cross-repository relationships and derived incoming navigation. |
| AC03 | Detect duplicate IDs and conflicting namespace ownership. |
| AC04 | Transfer a namespace without breaking artifact identity or relationships. |
| AC05 | Validate one federated source independently. |
| AC06 | Distinguish missing local targets from unevaluated external targets. |
| AC07 | Collect independently selected branches and clean or dirty worktrees with correct provenance. |
| AC08 | Diagnose an incomplete federation without claiming global success. |
| AC09 | Apply source-owned policies and waivers over the appropriate graph. |
| AC10 | Preserve local next-id behavior. |
| AC11 | Consult cross-source artifacts through the CLI. |
| AC12 | Generate a unified source-filterable portal. |
| AC13 | Generate a local portal with explicit scope limitations. |
| AC14 | Calculate authoritative coverage across repositories. |
| AC15 | Enforce the global portal publication conditions. |
| AC16 | Preserve standalone project behavior and supported input compatibility. |
| AC17 | Preserve safety, confinement, bounded resource use and determinism. |

- Keep specification and verification proportionate to the risks and approved scope. Do not anticipate ApiScale-specific adoption (M6), evidence interpretation (M7), historical baseline reconstruction (M8), or deferred hierarchical systems engineering.

## Functional discussion closure

M5-D01–D16 are individually approved. Proceed with drafting the formal specification, traceable requirements and acceptance test definitions for independent review. Resolve or explicitly flag outstanding specification questions, and preserve the applicable existing contracts through explicit, scoped transitions where required.

The functional decisions do not constitute formal specification approval, approval of newly drafted engineering artifacts, design or plan approval, implementation authorization, acceptance, release authorization or portal publication authorization. No software verification has been performed by recording these decisions.
