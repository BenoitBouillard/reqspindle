# M5.1 — AI Engineering Interface: functional decisions

## Status and baseline

The project owner explicitly approved M5.1-D01 through M5.1-D12 on 2026-12-14 in the ChatGPT functional-definition discussion and authorized recording them. This record is based on main at `5149830dc4805e049505a82f93b9ae05eaaa914d`, which includes the M5 release and the agreed M5.1 roadmap. These decisions establish functional direction, not formal specification approval, architecture approval, implementation authorization, or acceptance. Requirements and acceptance cases remain to be defined and independently reviewed.

Owner authorization (verbatim):

> J'approuve les décisions fonctionnelles M5.1 suivantes : M5.1-D01 = C, M5.1-D02 = A, M5.1-D03 = B, M5.1-D04 = A, M5.1-D05 = B, M5.1-D06 = C, M5.1-D07 = A, M5.1-D08 = B, M5.1-D09 = C, M5.1-D10 = C, M5.1-D11 = B, M5.1-D12 = A. Enregistre-les et poursuivons la définition fonctionnelle.

## Approved decisions

| ID | Choice | Decision and rationale |
| --- | --- | --- |
| M5.1-D01 | C | Provider-independent MCP interface and open formats. ReqSpindle does not embed an LLM or depend on a specific AI provider. |
| M5.1-D02 | A | Local MCP over stdio only for M5.1. No network listener, remote hosting or network authentication service. Verify actual compatible client support; local execution does not imply local model inference or prevent client-side disclosure. |
| M5.1-D03 | B | Optional MCP installation dependency (illustrative installation: `pip install "reqspindle[mcp]"`). Keep the standard installation usable without MCP. |
| M5.1-D04 | A | Select one explicitly authorized project at server startup. A project may federate multiple repositories under M5. The assistant cannot discover unrelated projects or extend authorized roots. |
| M5.1-D05 | B | Consult the current admissible project files, including eligible uncommitted changes, using the existing collection contract. Identify the observed data state and per-source provenance; HEAD alone is not sufficient. |
| M5.1-D06 | C | Use an identifiable coherent snapshot, explicitly refreshable during the session. Avoid recollection per query; disclose detected staleness. Detailed refresh and conflict semantics remain to be specified. |
| M5.1-D07 | A | MCP is read-only with respect to project files. Apply engineering change sets through an explicitly invoked CLI, under human control. |
| M5.1-D08 | B | Prefer generic, parameterized MCP query tools over per-type tool proliferation or a new query language. |
| M5.1-D09 | C | Use structured operations on engineering artifacts and relationships rather than full AI-generated source files or Git patches. ReqSpindle translates operations into repository changes. |
| M5.1-D10 | C | Use temporary identifiers for proposed new artifacts and resolve them to definitive identifiers using current-file candidate discovery at application. Preserve namespace ownership and ID non-reuse governance; a candidate is not a reservation. |
| M5.1-D11 | B | Create artifacts as draft; permit controlled revisions of existing approved artifacts without improperly retaining approval of changed normative content. Detailed lifecycle transitions must respect project governance and remain to be specified. |
| M5.1-D12 | A | ReqSpindle changes files only; Git branch, staging, commit and push remain under user control. Review the resulting diff before committing. |

## Approved complementary decisions

The owner explicitly approved D13–D29 on 2026-12-14 and authorized recording them and continuing with actor and use-case definition. This is not specification approval or implementation authorization.

Owner authorization (verbatim):

> J'approuve les décisions fonctionnelles suivantes : M5.1-D13 = B, M5.1-D14 = C, M5.1-D15 = B, M5.1-D16 = B, M5.1-D17 = C, M5.1-D18 = B, M5.1-D19 = B, M5.1-D20 = B, M5.1-D21 = A, M5.1-D22 = B, M5.1-D23 = B, M5.1-D24 = B, M5.1-D25 = B, M5.1-D26 = C, M5.1-D27 = B, M5.1-D28 = B, M5.1-D29 = C. Enregistre-les et poursuivons avec les acteurs et les use cases.

| ID | Choice | Decision and rationale |
| --- | --- | --- |
| M5.1-D13 | B | Expose a limited catalogue of engineering consultation tools: project, search, artifact details, relationships, context, diagnostics, coverage, rules, policies, guidance and snapshot refresh. Tool names remain provisional. |
| M5.1-D14 | C | Return concise summaries by default; provide complete relevant detail on demand. |
| M5.1-D15 | B | Provide deterministic text search and filters (candidate filters: type, status, namespace, source, milestone, tags and ID). No embedding or semantic search engine required. |
| M5.1-D16 | B | Provide bounded relationship navigation with depth, direction and relationship-type selection; this is consultation, not M8 suspect-link management. |
| M5.1-D17 | C | Bound responses, support pagination and explicitly disclose result completeness, omitted or unavailable information. |
| M5.1-D18 | B | Expose engineering data whose integrity is established even when policy validation fails. If integrity is not established, expose only diagnostics and trustworthy observations allowed by existing contracts; do not imply canonical graph availability. |
| M5.1-D19 | B | Expose artifacts, explicitly authorized associated documentation, installed authoring guides and schemas. No arbitrary repository or filesystem reads. Inform users that the AI client may transmit returned data to its provider. |
| M5.1-D20 | B | Support structured create_artifact, update_artifact, add_relationship and remove_relationship operations. Exclude deletion, approval, configuration and policy/waiver changes; defer obsolescence and test execution recording (M7). |
| M5.1-D21 | A | Modify only one repository per change set. Permit cross-source references to existing artifacts; evaluate the selected engineering context under M5. |
| M5.1-D22 | B | New artifact destinations are selected by the user or configuration, not arbitrary AI-supplied paths. Enforce authorized collection and namespace ownership. |
| M5.1-D23 | B | Return effectively modified approved artifacts to draft; do not automatically change linked artifacts' statuses. Human governance controls in_review and approved transitions. Report related lifecycle consequences. |
| M5.1-D24 | B | Reject application when the engineering context used as the change-set base has changed, including eligible local changes and all selected sources. No automatic merge. |
| M5.1-D25 | B | Require preview before application, with proposed ID mapping, changes, affected files and simulated validation for human review. Apply only the reviewed plan against unchanged inputs; candidate IDs are not reserved and changed mapping requires a new preview. |
| M5.1-D26 | C | Require resulting integrity and no newly introduced blocking policy errors. Allow pre-existing policy errors; compare diagnostics by stable identity, not counts. Detailed completeness and comparison semantics remain to be specified. |
| M5.1-D27 | B | Apply the change set as a coherent unit with preflight checks and restoration on write failure. Define precise guarantees for interruptions, concurrent edits and recovery; do not assume multi-file filesystem atomicity. |
| M5.1-D28 | B | Prioritize MCP and change sets. Evaluate standalone context export and reusable MCP prompts after the essential scope; neither is an essential M5.1 acceptance obligation. |
| M5.1-D29 | C | Require automated verification and a real scenario with a compatible general-purpose AI: create a use case, derive requirements and tests, and integrate without a coding agent. Prioritize checking ChatGPT Desktop compatibility without provider dependence; measure context transfer and tokens where practical. |

## Actor, use-case and writable artifact scope decision

On 2026-12-14, the owner agreed to create the following artifacts in draft, retain all existing actors and use cases unchanged, and proceed with requirement definition. This is approval of the proposed scope and authorization to record drafts, not lifecycle approval of the artifacts or implementation authorization.

Owner authorization (verbatim):

> Je valide les propositions suivantes pour M5.1 :
> - Création de RSP-ACT-009 — General-purpose AI assistant
> - Création de RSP-UC-029 — Connect an AI assistant
> - Création de RSP-UC-030 — Retrieve engineering context
> - Création de RSP-UC-031 — Preview an engineering change set
> - Création de RSP-UC-032 — Apply a reviewed engineering change set
> - Restriction des types d'artefacts modifiables selon le tableau proposé
> - Conservation sans modification des acteurs et use cases existants
> Enregistre les artefacts au statut draft et poursuivons avec les exigences.

The [new actor](../actors/m5-1.yaml) is RSP-ACT-009; the [new use cases](../use-cases/m5-1.yaml) are RSP-UC-029 through RSP-UC-032. Existing use cases, particularly UC-002, UC-005, UC-011, UC-012, UC-014, UC-015, UC-018, UC-019, UC-020, UC-027 and UC-028, retain their approved scope.

MCP consultation covers all ten existing artifact types, subject to availability and authorized scope. Change-set creation and updates are limited to actor, use_case, requirement, component, interface, test_case, risk and decision. Decision creation or revision does not grant acceptance. Test_execution and release are read-only; recording executions is deferred to M7. D20's operation exclusions and D23's lifecycle restrictions continue to apply.

## Requirement scope confirmation

On 2026-12-14, the owner confirmed the scope of 36 requirements RSP-REQ-302 through RSP-REQ-337, additional technical constraints and exclusions, and authorized recording requirements in draft before defining acceptance cases.

Owner authorization (verbatim):

> Je valide le périmètre des 36 exigences proposées pour M5.1 ainsi que les précisions techniques et les exclusions. Rédige et enregistre les exigences au statut draft, puis poursuivons avec les cas de test.

The [requirement drafts](../requirements/m5-1.yaml) address RSP-UC-029 through RSP-UC-032 and reuse existing requirement and risk contracts. Component allocation is deferred until the architecture is defined; the draft does not assign new component IDs or approve implementation design.

Confirmed constraints:

- Preview/application requires a complete collection with a structurally valid closed graph. Pre-existing blocking policy errors may remain, but the complete identity set of blocking diagnostics must not acquire new members; truncated visible diagnostics cannot establish eligibility.
- Effectively revised in_review and approved artifacts return to draft. Obsolete artifacts remain unmodifiable. No automatic ADR acceptance; changed accepted decisions must not retain acceptance.
- Document interruption recovery and safe restoration limits; no absolute multi-file atomicity promise.
- Verify actual local MCP client compatibility early, prioritizing ChatGPT Desktop without requiring a specific provider for product acceptance.
- Exclude remote MCP, direct MCP writes, semantic/vector search, automatic Git management, integrated LLMs, new graphical UI, standalone context export and predefined MCP prompts from this milestone's essential implementation scope. The last two remain candidates for later reconsideration.

Exact wire formats, query bounds, snapshot identity, preview and filesystem recovery contracts remain subject to specification review. No formal specification approval, implementation authorization or executed verification is inferred from this scope confirmation.

## Acceptance-case scope confirmation

On 2026-12-14, the owner confirmed the scope of 28 acceptance cases RSP-TST-291 through RSP-TST-318 and authorized drafting them and preparing independent specification review.

Owner authorization (verbatim):

> Je valide le périmètre des 28 cas de test proposés pour M5.1. Rédige-les en anglais, enregistre-les au statut draft et prépare la revue indépendante des spécifications.

The [acceptance case drafts](../../tests/acceptance/m5-1.yaml) provide direct proposed verification links for every new requirement. The existing schema supports automated and manual methods; the documentation inspection is manual. All cases remain draft and unexecuted. See the [specification review packet](../reviews/m5-1-specification-draft.md) for scope, traceability, limitations and review questions.

## Round 1 corrections and approved D30

The independent reviewer returned CORRECTIONS_REQUIRED against `d8722f1a84009e82f9c1ac14730ce98d29908156`. The targeted draft correction introduces [MCP functional contract](../architecture/m5-1-mcp.md) and [change-set functional contract](../architecture/m5-1-change-sets.md), revises existing draft requirements and extends existing draft cases without expanding their number. The reviewer asked for an explicit owner choice for rejected/superseded ADRs. The owner approved D30 = C on 2026-12-14, resolving that question. This decision does not constitute specification approval or independent closure of the findings. All artifact statuses remain unchanged. See [round 1 response](../reviews/m5-1-round-1-response.md).

## Approved complementary decision D30

Owner authorization (verbatim):

> J'approuve M5.1-D30 = C. Enregistre cette décision, finalise les corrections et prépare le prompt de validation déterministe pour Codex.

| ID | Choice | Decision and rationale |
| --- | --- | --- |
| M5.1-D30 | C | Refuse effective modification of rejected or superseded decision artifacts through engineering change sets. Preserve their historical disposition; a valid no-op on a nonobsolete decision leaves it unchanged. An obsolete artifact remains unmodifiable. A new decision may be created in draft/proposed, or the ordinary human-governed workflow may be used outside change-set processing. |

## Architecture direction A01–A08

On 2026-12-14, the owner explicitly agreed to A01–A08 and the three proposed components and interfaces, authorized recording them as draft and requested detailed allocation definition.

Owner authorization (verbatim):

> Je valide les décisions architecturales M5.1-A01 à A08, les trois nouveaux composants et les trois interfaces proposés. Enregistre-les au statut draft et définis les allocations détaillées des 36 exigences.

See [architecture decision and allocation proposal](../architecture/m5-1-architecture.md) for all eight agreed directions, rationale, alternatives and consequences. The [component catalogue](../architecture/components.yaml) records CMP-011–013 and IFC-006–008 as draft. Detailed allocations were subsequently approved and integrated; see the allocation authorization below. No architecture approval or implementation authorization follows from this direction agreement.

## Detailed allocation approval

On 2026-12-14 the owner explicitly approved the 102 component allocations covering all 36 M5.1 requirements, as proposed at `61d8afc36e73ef372bb79ac650ab9ab39b522c3b`. Owner authorization (verbatim):

> Je valide les 102 allocations proposées pour les 36 exigences M5.1. Enregistre les relations allocated_to sans modifier les descriptions ni les statuts des exigences, prépare la validation déterministe et poursuivons avec les contrats des outils MCP.

Materialize exactly the approved union of primary and complementary component targets as allocated_to edges in docs/requirements/m5-1.yaml. Preserve requirement IDs, approved statuses, descriptions and all previous relationships. The six architectural artifacts remain draft. See [allocation table](../architecture/m5-1-architecture.md). Approval-state and architecture-state deterministic validation remain to be executed; no implementation authorization is inferred.

## MCP detailed design decisions A09–A16

On 2026-12-14 the owner agreed to A09–A16 and authorized formalizing the MCP contracts before defining the Engineering Change Set schema.

Owner authorization (verbatim):

> Je valide les décisions de conception M5.1 suivantes : A09, A10, A11, A12, A13, A14, A15, A16. Enregistre-les et formalise les contrats MCP, puis poursuivons avec le schéma des Engineering Change Sets.

| ID | Owner-agreed direction |
| --- | --- |
| M5.1-A09 | Limit MCP to eleven tools: get_project, search_artifacts, get_artifact, get_relationships, get_context, get_diagnostics, get_coverage, get_rules, get_policies, get_guidance and refresh. |
| M5.1-A10 | Use typed JSON input and structured, versioned output; advertise input/output schemas and validate against the defined schemas. |
| M5.1-A11 | Use a common response envelope distinguishing call status, data availability, snapshot freshness and pagination. |
| M5.1-A12 | Use the initial numerical bounds in the MCP design (20/100 artifacts and diagnostics, 50/200 edges, depth 1/5, 1,000 nodes, 5,000 edges, 16 KiB request, 64 KiB business response, 100 associated documents, 1 MiB per document and 20 MiB aggregate). Confirm calibration during detailed design. |
| M5.1-A13 | Use deterministic pagination and opaque continuation tokens bound to snapshot, query and scope. |
| M5.1-A14 | Expose authorized documentation only by catalogue identifier; never accept an arbitrary path or URL as a tool argument. |
| M5.1-A15 | Use the official Python MCP SDK as an optional dependency confined to CMP-012; select exact compatible version through feasibility investigation. |
| M5.1-A16 | Expose tools via local stdio only; defer resources and predefined prompts, exclude sampling and remote transport. |

See [MCP detailed design](../architecture/m5-1-mcp-design.md) and its [draft schema catalogue](../architecture/m5-1-mcp-contracts.json). The additional concrete field choices, cursor implementation approach, and detailed defaults are proposed design refinements for review, not additional owner approvals. Exact nested schema composition, SDK compatibility, identity serialization and calibration remain design work. No implementation authorization.

## Engineering Change Set design decisions A17–A24

On 2026-12-14 the owner agreed to A17–A24 and authorized formalizing the schema before defining snapshot and preview identities.

Owner authorization (verbatim):

> Je valide les décisions de conception M5.1 suivantes : A17, A18, A19, A20, A21, A22, A23, A24. Enregistre-les et formalise le schéma des Engineering Change Sets, puis poursuivons avec les identités des snapshots et previews.

| ID | Owner-agreed direction |
| --- | --- |
| M5.1-A17 | Support YAML and JSON proposal documents with a versioned JSON Schema 0.1 and released safe input decoding/parsing rules. |
| M5.1-A18 | Require change_set_version, base (project and snapshot_id) and operations; optional title. |
| M5.1-A19 | Restrict operations to create_artifact, update_artifact, add_relationship and remove_relationship. |
| M5.1-A20 | Use @-prefixed temporary IDs; deterministic allocation by namespace, artifact type and temporary ID, using current-file next-id rules. |
| M5.1-A21 | Use explicit set and remove for field replacement and optional-field removal; no generic patch language. |
| M5.1-A22 | Reuse artifact schemas 0.1 and 0.2, including version-specific authored fields and final validation. |
| M5.1-A23 | No destination path or write authorization in the AI proposal; trusted invocation selects all destinations and envelope versions. |
| M5.1-A24 | Initial maximums: 1 MiB proposal, 500 operations, 64 characters per temporary ID including @; one writable repository. |

See [Change Set detailed design](../architecture/m5-1-change-set-design.md) and [draft proposal schema](../architecture/m5-1-change-set-0.1.schema.json). Additional exact syntax and defaults remain reviewable design refinements. The schema does not authorize destinations or replace engineering validation. No implementation authorization.

## Identity and preview design decisions A25–A32

On 2026-12-14 the owner agreed to A25–A32 and authorized formalizing the identity and preview contracts before CLI design.

Owner authorization (verbatim):

> Je valide les décisions de conception M5.1 suivantes : A25, A26, A27, A28, A29, A30, A31, A32. Enregistre-les et formalise les contrats d'identité et de preview, puis poursuivons avec les commandes CLI.

| ID | Owner-agreed direction |
| --- | --- |
| M5.1-A25 | Distinguish snapshot_id, change_set_id and preview_id, independently of Git commit identity. |
| M5.1-A26 | Use SHA-256 over versioned canonical JSON with identity-kind domain separation. |
| M5.1-A27 | Bind snapshot identity to observed inputs, effective configuration, authorized documents and observed provenance. |
| M5.1-A28 | Exclude physical path spelling and local authorization from the logical snapshot ID; bind physical authority separately. |
| M5.1-A29 | Hash normalized change-set proposals independently of YAML/JSON spelling; normalize independent operation ordering, preserve authored values. |
| M5.1-A30 | Bind preview ID to the snapshot, proposal, independently selected physical authority and destinations, candidate mapping and simulated result. |
| M5.1-A31 | Introduce a versioned preview result contract, preview_version 0.1. |
| M5.1-A32 | Independently reconstruct/check the eligible reviewed plan before applying; no digest alone grants authority. |

See [identity and preview detailed design](../architecture/m5-1-identities.md) and [draft preview result schema](../architecture/m5-1-preview-0.1.schema.json). Exact manifest normalization, local native identities and review report projections remain design review items. The report and digest are not authority. No implementation authorization.

## CLI design decisions A33–A40

On 2026-12-14 the owner agreed to A33–A40 and authorized formalizing CLI contracts before writing and recovery design.

Owner authorization (verbatim):

> Je valide les décisions de conception M5.1 suivantes : A33, A34, A35, A36, A37, A38, A39, A40. Enregistre-les et formalise les contrats CLI, puis poursuivons avec les mécanismes d'écriture et de récupération.

| ID | Owner-agreed direction |
| --- | --- |
| M5.1-A33 | Introduce only mcp, changeset preview and changeset apply as new operational commands. |
| M5.1-A34 | Use explicit --project and independently selected --documents for associated Markdown authorization. |
| M5.1-A35 | Separate the untrusted proposal from the independently selected writable source and destination mapping via --selection. |
| M5.1-A36 | Use create and append destination modes; existing artifacts remain in their original authorized files. |
| M5.1-A37 | Provide text and JSON preview and application reports, text by default. |
| M5.1-A38 | Require the complete reviewed --preview-id for apply; independently reconstruct and verify the plan, with no bypass option. |
| M5.1-A39 | Retain exit codes 0, 1 and 2, with explicit structured outcomes. |
| M5.1-A40 | Preserve existing commands and configuration versions; no new reqspindle.yaml version. |

See [CLI design](../architecture/m5-1-cli.md) and [draft CLI schema catalogue](../architecture/m5-1-cli-contracts.json). Exact selection file bounds, external storage and existing-parent refinement, output shapes and error precedence are reviewable design refinements. Native writing and recovery mechanisms remain subsequent design work; no implementation authorization.

## Writing and recovery design decisions A41–A48

On 2026-12-14 the owner agreed to A41–A48 and authorized formalizing the writing and recovery design, then proceeding with implementation planning.

Owner authorization (verbatim):

> Je valide les décisions de conception M5.1 suivantes : A41, A42, A43, A44, A45, A46, A47, A48. Enregistre-les et formalise les mécanismes d'écriture et de récupération, puis poursuivons avec le plan d'implémentation.

| ID | Owner-agreed direction |
| --- | --- |
| M5.1-A41 | Prepare complete intended file bytes and digests before first mutation; use identical simulated and written content. |
| M5.1-A42 | Preserve unrelated artifact values and limit changes to existing file presentation; exact formatting preservation is best effort. |
| M5.1-A43 | Establish durable recovery journal with original and expected contents before any project mutation. |
| M5.1-A44 | Keep private recovery information outside selected repositories and engineering inputs. |
| M5.1-A45 | Use individually atomic publication where native safety permits, without claiming multi-file atomicity. |
| M5.1-A46 | Coordinate cooperating ReqSpindle writers using an exclusive per-repository lock, supplemented by confinement and expected-state checks. |
| M5.1-A47 | Restore conditionally; preserve concurrent edits and report unresolved state rather than unsafe overwrites. |
| M5.1-A48 | Document manual recovery after interruption and refuse new apply while a prior transaction for the repository is unresolved. |

See [writing and recovery design](../architecture/m5-1-writing-recovery.md) and [draft implementation plan](m5-1-implementation-plan.md). The native candidates, private state details, manual receipt and work-package sequencing are reviewable design refinements. No implementation authorization or native feasibility evidence.

## Implementation organization and contract consolidation

On 2026-12-15 the owner confirmed the six work packages and requested consolidation and a single Codex feasibility/validation intervention.

> Je valide l'organisation du plan d'implémentation en six Work Packages. Consolide les contrats et schémas JSON restants, puis prépare une intervention unique de Codex pour la validation déterministe et les expérimentations de faisabilité.

See [implementation plan](m5-1-implementation-plan.md) and [consolidation note](../architecture/m5-1-contract-consolidation.md). Work-package organization is agreed; detailed design/plan approval and implementation authorization remain separate. No feasibility result is claimed.

## Consolidated feasibility evidence (2026-12-15)

See [revision-bound validation and feasibility record](../reviews/m5-1-design-feasibility.md) for the owner-supplied Codex results at `e1e0212f4ff009414b63736bd885819c98f72b0e`, source hashes and limitations. Engineering PASS (675 artifacts, 102 allocations, 285/285 approved definition coverage, zero diagnostics). S1 exact-string schema anchors and D1 untracked-file wording corrected in this documentation successor; targeted S1 checks passed on proposed fix, not a full successor vector rerun. General-purpose Claude Desktop prototype demonstrated; ChatGPT not verified. Native N1 concurrency/pathname displacement and metadata strategy remain open; no implementation authorization. Further owner decision and independent review required.

## Post-feasibility decisions A49–A52

2026-12-15. Owner authorization (verbatim):

> Je valide les décisions de conception M5.1 suivantes : A49, A50, A51, A52. Finalise les contrats, identifie les éventuels amendements nécessaires aux spécifications approuvées et prépare la revue indépendante de conception.

| ID | Owner-agreed direction |
| --- | --- |
| M5.1-A49 | Cooperative concurrency contract: operator keeps selected context quiescent during apply and recovery; retain detected conflicting versions, stop and explicitly require recovery. A race may displace a conflicting file from its original name; no absolute pathname isolation. |
| M5.1-A50 | Inspect, preserve and verify relevant native file metadata; refuse before mutation when preservation cannot be established. |
| M5.1-A51 | Reuse PyYAML with explicit string representation and strict reparse; preserve unrelated authored values and exact no-op bytes. |
| M5.1-A52 | Use official Python MCP SDK 1.26.0 as initial compatibility reference and Claude Desktop as first general-purpose acceptance client; no provider dependency. |

See [proposed concurrency specification amendment](../reviews/m5-1-concurrency-amendment.md) and [independent design review packet](../reviews/m5-1-design-review-candidate.md). A49 resolves the design direction, not the formal functional baseline or verification of native guarantees. The original proposal covered REQ-329/331 and TST-314; the revised proposal now covers REQ-329/330/331 and TST-307/314, none applied. REQ-332 and TST-313 remain unchanged. No implementation authorization.

## Independent design review round one

Verdict CORRECTIONS_REQUIRED at 3843ef371b499f5b1463915b43f010c8e1511b1c. See [response](../reviews/m5-1-design-round-1-response.md) and [revised proposed amendment](../reviews/m5-1-concurrency-amendment.md). Proposed corrections cover H1–H3/M1–M4/L1–L2. The A49 proposal now includes REQ-329/330/331 and TST-307/314; none applied. Global per-user apply coordination, bounded fail-closed discovery and initial metadata restriction are proposed design refinements, not additional owner decisions. Corrected schema vectors and bounded Linux feasibility remain before implementation authorization. Targeted independent re-review and explicit amendment approval remain outstanding.

## Independent design review round two

CORRECTIONS_REQUIRED at d6d56f550f0d45ac7659672440b4979d95dd4044: five round-one findings closed, four residual contract corrections. See [round-two response](../reviews/m5-1-design-round-2-response.md). The reviewer confirmed the normative scope REQ-329/330/331 and TST-307/314; the TST-307 wording alone is reconciled with TST-314. Private target observations, transfer-role lifecycle, aborted_before_mutation terminal state and exact private Git observation binding are design refinements for independent review, not new owner-approved decisions. Corrected conformance and Linux-native feasibility gates remain pending. No approved record modified or implementation authorized.

## Independent design review round three and formal amendment approval

READY_FOR_AMENDMENT_APPROVAL at 049d9caf2d7b40a83a30ea1ef04c8464d8ebee15, tree 34310e0aa4b328fc5dac3ffbc6e9709ac649c886. The independent reviewer closed all four residual findings and confirmed the exact normative scope; see [review record](../reviews/m5-1-design-round-3-review.md). On 2026-12-15 the owner explicitly approved the exact amendment and authorized integration. See [human amendment approval](../reviews/m5-1-concurrency-amendment-approval.md). The approved descriptions of REQ-329/330/331, TST-307/314 acceptance changes and functional Change Set contract are integrated in the same commit. Earlier sections describe historical review states. All IDs, lifecycle statuses and allocation edges remain unchanged; six architecture artifacts remain draft. Executable validation, Linux feasibility, architecture/plan approval and implementation authorization remain separate gates.

## Remaining definition

The functional direction D01–D30 is agreed. Round-one corrections passed reported deterministic validation and targeted independent review. The owner formally approved the functional specification and authorized promotion of 69 artifacts in [the approval record](../reviews/m5-1-specification-approval.md). Architecture direction A01–A52 is agreed; component and interface definitions remain draft. Detailed allocations are approved and integrated; MCP wire, Change Set syntax, identity, preview, CLI and writing/recovery designs are recorded as draft, together with a proposed implementation plan. Contract schemas and normalization are consolidated as draft; basic MCP client feasibility was demonstrated, S1/D1 corrected and A49–A52 direction agreed. Formal concurrency amendment is approved and integrated; targeted successor conformance, engineering validation and Linux-native feasibility remain pending. Round-three independent design review closed all design blockers. Limit calibration and implementation verification remain applicable; separate architecture/plan approval is outstanding. Architecture approval and implementation authorization remain separate.

Reuse the existing engineering model, validation rules and policies, M4 coverage semantics and M5 federation contract. The new actor, use cases, requirements and acceptance cases have definitive IDs and are approved; the six new architecture artifacts remain draft pending architecture review and approval. The detailed commands, schemas and implementation techniques have passed targeted independent static review; they remain draft pending executable checks and separate architecture/plan approval.

Related: [roadmap](roadmap.md), [M5 federation contracts](../architecture/m5-federation.md), [AI execution policy](../ai-execution-policy.md).
