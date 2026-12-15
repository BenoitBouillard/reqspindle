# M5.1 — Architecture and requirement allocation proposal

Status: draft architecture candidate. The owner agreed to the architectural direction A01–A08 on 2026-12-14 and authorized recording six draft component/interface definitions and defining detailed allocations. The approved functional specification is bound to commit `af65494b50afd7d66f8b663f452a68783e92c605`; its status transition was recorded in `1fd7b7916792ec0e40d46588860b644767823d1a`. The owner confirmed the detailed allocation table on 2026-12-14; its 102 typed edges are integrated into the approved requirement records. The remaining architectural design and artifact definitions are draft; this is not full architecture approval or implementation authorization.

## Architectural decisions

| ID | Owner-agreed direction | Rationale, alternative and consequence |
| --- | --- | --- |
| M5.1-A01 | One shared engineering collection, validation and coverage engine. | Avoid a second MCP or simulation validator with divergent semantics. Reuse existing evaluator and collection rules. |
| M5.1-A02 | Add CMP-011, CMP-012 and CMP-013 only. | Separate protocol-independent consultation, protocol adapter and change-set processing; avoid making every internal module an engineering component. |
| M5.1-A03 | Add IFC-006, IFC-007 and IFC-008. | Explicit boundaries for queries, CLI change-set control and authoritative evaluation/simulation; IFC-008 specializes/reuses IFC-001 rather than replacing it. |
| M5.1-A04 | Confine the optional MCP SDK dependency to CMP-012. | Keep normal CLI, portal, evaluator and change-set workflows independent of optional MCP. No provider SDK dependency in the core. |
| M5.1-A05 | Keep the snapshot and query service protocol-independent. | Reuse immutable observation and query semantics without tying them to MCP transport. No mandatory portal or existing CLI migration. |
| M5.1-A06 | Keep planning, simulation, eligibility, application and recovery within CMP-013, with internal separation. | Avoid a separate transaction product or excessive component decomposition. Independent CLI invocation and read/write boundaries remain mandatory. |
| M5.1-A07 | Store proposals, previews and recovery information outside collected inputs without unintentionally changing Git cleanliness. | Prefer explicitly selected confined storage outside selected checkouts; an ignored uncollected location is possible only if it preserves authorization, provenance, recovery and cleanliness contracts. Exact location and lifecycle are design tasks. |
| M5.1-A08 | Reuse existing components without changing approved responsibilities unless explicitly justified. | No speculative portal refactor, schema migration or new evaluation semantics. Identify any material responsibility change for separate review. |

## Components and interfaces

The [component catalogue](components.yaml) contains the six new draft records. CMP-001 remains the CLI boundary, CMP-002 the confined collection owner, CMP-003 the authoritative engineering evaluation owner and CMP-004 the reporting/restitution owner. CMP-007/008 retain the current static portal pipeline and CMP-010 retains package and verification integration. Do not activate deferred CMP-005/006/009 for M5.1.

```mermaid
flowchart TD
    H[Engineer] --> CLI[CMP-001 CLI]
    AI[General-purpose AI client] --> MCP[CMP-012 MCP adapter]
    CLI -->|Launch stdio| MCP
    CLI -->|IFC-007 preview and apply| CS[CMP-013 Change set processor]
    MCP -->|IFC-006 read only| SQ[CMP-011 Snapshot and query]
    CS -->|IFC-006 reference observation| SQ
    SQ -->|IFC-008 observed input| CORE[CMP-002/003/004 existing engine]
    CS -->|IFC-008 virtual and actual evaluation| CORE
    CORE -->|Existing portal pipeline| PORTAL[CMP-007/008 Portal]
    CORE -->|Confined reads| GIT[Selected repositories]
    CS -->|Authorized change-set writes only| GIT
    CS -->|Durable recovery data| REC[Confined operational storage]
```

This diagram does not require the existing portal to consume CMP-011. The CLI continues to orchestrate existing commands through existing contracts. CMP-011 may reuse common internal selection code without moving existing public interfaces. CMP-013 evaluates simulated input through the same collection eligibility, schema and graph/policy/coverage semantics as actual collection, including complete blocking diagnostic identity populations; serialized clipped reports are not an eligibility oracle. IFC-008 must not be a second independent graph representation with different authority. CMP-013 is the sole new artifact mutation owner, and CMP-012 cannot access its write path. Ordinary init/docs functionality remains unchanged. The precise module/package structure and integration seam require targeted code feasibility review before implementation authorization.

## Approved detailed allocations

Primary responsibility and complementary responsibility are design annotations here. Both identify actual obligations to be satisfied, not mere call-graph dependencies. The existing `allocated_to` edge does not encode primary versus secondary; the union of each row's component IDs is materialized as explicit typed edges, with no duplicate targets. Do not automatically add an interface allocation merely because a component consumes it. The interface contracts document the exchanges; no new relationship type is needed.

| Requirement | Primary component(s) | Complementary component(s) | Allocation rationale |
| --- | --- | --- | --- |
| RSP-REQ-302 | CMP-012 | CMP-001, CMP-010 | Optional MCP integration and lazy entry point; packaging and installed compatibility checks. |
| RSP-REQ-303 | CMP-012 | CMP-001 | Local stdio protocol boundary and documented CLI launch. |
| RSP-REQ-304 | CMP-011 | CMP-001, CMP-002, CMP-012 | Trusted startup selection, confined root admission, immutable read-only session and adapter enforcement. |
| RSP-REQ-305 | CMP-011 | CMP-002 | Logical snapshot identity from complete observed collection and document state; collection owns safe input facts. |
| RSP-REQ-306 | CMP-011 | CMP-002, CMP-012 | Whole-context recheck/refresh, freshness and immutable responses; adapter exposes status. |
| RSP-REQ-307 | CMP-012 | CMP-011 | Versioned MCP envelope; query service supplies scope, availability and continuation facts. |
| RSP-REQ-308 | CMP-011 | CMP-002, CMP-003, CMP-004 | Project projection from authoritative provenance, collection and evaluation facts. |
| RSP-REQ-309 | CMP-011 | — | Literal matching, exact metadata filters and deterministic order. |
| RSP-REQ-310 | CMP-011 | CMP-003 | Exact artifact detail and authoritative absence/availability; graph owns canonical record identity. |
| RSP-REQ-311 | CMP-011 | CMP-003 | Bounded traversal over canonical edges and derived incoming references supplied by graph. |
| RSP-REQ-312 | CMP-011 | — | Targeted context projection and traversal limits. |
| RSP-REQ-313 | CMP-011 | CMP-003, CMP-004 | Available graph and diagnostic projections; evaluator owns facts, report component owns omission/completeness restitution. |
| RSP-REQ-314 | CMP-011 | CMP-003, CMP-004 | Reuse authoritative M4/M5 coverage and scope projections; no second coverage evaluator. |
| RSP-REQ-315 | CMP-011 | CMP-002, CMP-003 | Authorized captured documents and installed guidance; confined reads and authoritative rule/policy/waiver facts. |
| RSP-REQ-316 | CMP-011 | CMP-012 | Bounded selection, summary/detail and continuation; adapter enforces final encoded response limits. |
| RSP-REQ-317 | CMP-013 | CMP-001 | Versioned untrusted change-set parsing and rejection; CLI input and result boundary. |
| RSP-REQ-318 | CMP-013 | CMP-003 | Four operation effects and final schema/relationship validity using existing evaluation. |
| RSP-REQ-319 | CMP-013 | — | Protected fields, excluded operations and processor-owned lifecycle/disposition. |
| RSP-REQ-320 | CMP-013 | CMP-001, CMP-002, CMP-003 | Trusted single-source write selection, namespace ownership, admitted roots and cross-source edge validation. |
| RSP-REQ-321 | CMP-013 | CMP-001, CMP-002 | Independent destination mapping, source eligibility, schema format and confined path facts. |
| RSP-REQ-322 | CMP-013 | CMP-001, CMP-002 | Deterministic temporary-ID mapping over shared current-file discovery semantics, not reservation. |
| RSP-REQ-323 | CMP-013 | CMP-003 | Lifecycle/disposition transitions and no-ops; authoritative resulting lifecycle policy evaluation. |
| RSP-REQ-324 | CMP-013 | CMP-011, CMP-002, CMP-003 | Independent current reference comparison, coherent observation and complete closed graph/evaluation. |
| RSP-REQ-325 | CMP-013 | CMP-002, CMP-003, CMP-004 | Virtual post-change input, authoritative evaluation and reviewable differences without writes. |
| RSP-REQ-326 | CMP-013 | CMP-003 | Eligibility from both complete blocking identity sets; authoritative evaluation produces identities before clipping. |
| RSP-REQ-327 | CMP-013 | CMP-011, CMP-002 | Preview binding to logical reference, physical authorization, destinations, mapping and reviewed result. |
| RSP-REQ-328 | CMP-013 | CMP-001 | Separate explicit CLI invocation and independent reconstruction/check of eligible reviewed plan. |
| RSP-REQ-329 | CMP-013 | CMP-002, CMP-011 | Reference recheck, confined target identity checks and per-write conflict detection. |
| RSP-REQ-330 | CMP-013 | CMP-002 | Preflight and coherent safe writes using confined destination and actual eligibility facts. |
| RSP-REQ-331 | CMP-013 | — | Durable recovery records, conditional restoration, interruption and explicit recovery outcomes. |
| RSP-REQ-332 | CMP-013 | CMP-002, CMP-003, CMP-004 | Recollect and evaluate actual result, compare authoritative facts with preview, report or recover. |
| RSP-REQ-333 | CMP-013 | CMP-001 | No Git management from CLI or change-set processing; preserve explicit user control. |
| RSP-REQ-334 | CMP-012 | CMP-001, CMP-011 | Installed usage/disclosure documentation and safe authorized context selection. |
| RSP-REQ-335 | CMP-001, CMP-010 | CMP-002, CMP-003, CMP-004, CMP-007, CMP-008, CMP-011, CMP-012, CMP-013 | Preserve applicable public commands and installed compatibility; each affected subsystem preserves its existing contracts, CMP-010 coordinates integration verification. |
| RSP-REQ-336 | CMP-011, CMP-012, CMP-013 | CMP-001, CMP-010 | End-to-end retrieval, proposal, reviewed CLI application and real-client acceptance integration. |
| RSP-REQ-337 | CMP-011, CMP-012 | CMP-010 | Targeted retrieval and reuse of unchanged snapshots; measure actual transmitted payloads and representative workflow evidence. |

All 36 requirements are included; 102 approved component allocation edges, 10 distinct responsible components. The owner confirmed this table at architecture candidate `61d8afc36e73ef372bb79ac650ab9ab39b522c3b`; only these edges have been added to the approved requirement records. No functional descriptions, statuses, derives_from, addresses, mitigates or verifies links change. The approved normative requirement definitions are retained. Revalidate the promoted specification plus the architecture state using the released validator, compare complete diagnostic identities against the applicable baseline, and explicitly disposition any allocation/lifecycle findings; do not change policies simply to silence warnings.

## Next design work

Define exact MCP tools and response schemas, change-set schema, trusted CLI selection and command results, snapshot/preview identity serialization, finite resource limits, deterministic allocation order, native confinement and recovery storage/operations, and a proportional implementation and verification plan. Preserve the [approved functional MCP contract](m5-1-mcp.md) and [change-set contract](m5-1-change-sets.md). Verify real local stdio client feasibility before implementation authorization; no network fallback or provider-specific feature dependency. Architectural artifact lifecycle approval, design review, implementation authorization, acceptance and release are separate.

## MCP detailed design

A09–A16 are owner-agreed directions, recorded in the [decision register](../planning/m5-1-decisions.md). The [draft MCP tool contract](m5-1-mcp-design.md) and [schema catalogue](m5-1-mcp-contracts.json) refine IFC-006/CMP-012 without changing approved functional definitions. Exact reused nested schemas and SDK feasibility remain open for design review.

## Engineering Change Set detailed design

A17–A24 are owner-agreed directions, recorded in the [decision register](../planning/m5-1-decisions.md). The [draft Change Set design](m5-1-change-set-design.md) and [syntax schema](m5-1-change-set-0.1.schema.json) refine IFC-007/CMP-013. Semantic reference, authorization and final-state evaluation remain mandatory; snapshot/preview identities and trusted CLI destination selection remain subsequent design tasks.

## Identity and preview detailed design

A25–A32 are owner-agreed directions, recorded in the [decision register](../planning/m5-1-decisions.md). The [draft identity contract](m5-1-identities.md) and [preview result schema](m5-1-preview-0.1.schema.json) define separate logical observation, normalized proposal and locally bound eligible plan identities. Native confinement, CLI selection, exact nested evaluation projections and recovery storage remain subsequent design tasks.

## CLI detailed design

A33–A40 are owner-agreed directions, recorded in the [decision register](../planning/m5-1-decisions.md). The [draft CLI design](m5-1-cli.md) and [CLI schema catalogue](m5-1-cli-contracts.json) specify the three new commands, independent document/destination selection and result/exit contracts. Native write/recovery and exact nested projections remain subsequent design work.

## Writing, recovery and implementation planning

A41–A48 are owner-agreed directions, recorded in the [decision register](../planning/m5-1-decisions.md). The [draft writing/recovery design](m5-1-writing-recovery.md) specifies private durable recovery data, conditional native publication and restoration, cooperative locking and manual resolution. Native feasibility is not established; no blind overwrite or absolute multi-file atomicity claim. The [draft implementation plan](../planning/m5-1-implementation-plan.md) sequences consolidation, feasibility, independent review and authorized work packages. No implementation authorization.

## Consolidated contract baseline

The owner agreed to the six-work-package organization. [Contract consolidation](m5-1-contract-consolidation.md) completes draft nested projection composition, identity manifests and private recovery shapes. The remaining executable validation, native/client feasibility, and independent review are gates, not implementation authorization.

## A49–A52 post-feasibility design

See ../reviews/m5-1-design-feasibility.md for evidence and ../reviews/m5-1-concurrency-amendment.md for the proposed functional amendment. Cooperative concurrency, fail-closed metadata handling, strict PyYAML serialization and SDK/client reference are owner-agreed design directions. The writing/recovery and CLI contracts specify conditional candidate behavior; no amendment of approved normative records is implied. Preserve the six-WP organization and all existing allocation edges. Independent review, explicit amendment approval and subsequent architecture/plan approval remain separate gates.

## Current amendment and review gate (2026-12-15)

The round-three independent design review closed the remaining four findings and confirmed the amendment scope. The owner approved and authorized integration of the exact normative amendment at 049d9caf2d7b40a83a30ea1ef04c8464d8ebee15; see ../reviews/m5-1-concurrency-amendment-approval.md. Earlier proposed-amendment statements are historical. The six architecture artifacts remain draft and all 102 allocations remain unchanged. Executable conformance, engineering validation and Linux feasibility precede separate architecture/plan approval, promotion and final baseline validation; no implementation authorization.
