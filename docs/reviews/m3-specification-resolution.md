# M3 specification review resolution tracker

First independent review of `08950fbff7d5b6d9ef0e414fc5f161357aa9132e`: `M3_SPECIFICATION_NOT_READY_FOR_APPROVAL`. Report supplied by project owner in design discussion. This is a summarized tracker, not the original review report or closure evidence.

Human decisions D01–D51 completed on 2026-12-10; [decision register](../planning/m3-decisions.md). 25 findings (2 critical, 20 major, 2 minor, 1 observation); 22 blocking. All remain OPEN pending specification correction and independent verification. No implementation authorized.

| Finding | Severity | Subject | Required correction / verification direction | Status |
| --- | --- | --- | --- | --- |
| M3-SR-001 | Major | Component ownership and trace allocation | Clarify CMP-004/007–010 and ADR003/009, assign original requirements and use cases; internal handoff is not a new public graph contract. | OPEN |
| M3-SR-002 | Major | Requirement atomicity and acceptance oracles | Split compound obligations or give independently identified acceptance criteria; positive, negative, boundary fixtures with independent expected results; trace every decision, UC and component. | OPEN |
| M3-SR-003 | Major | Configuration compatibility | D42: specify 0.3 schema, command-specific validation, precedence and migration; legacy regression. | OPEN |
| M3-SR-004 | Major | Single-run normalized handoff | Specify immutable handoff, authoritative waiver usage independent of clipped diagnostics/hygiene, authorized resources and restitution failure gate; preserve M2 public contracts. | OPEN |
| M3-SR-005 | Major | Build outcome contract | D43: exact state matrix, schema, reason codes, exit/transport and destination outcomes. | OPEN |
| M3-SR-006 | Major | Completeness and status semantics | Separate evaluation, restitution, detail completeness and established zero from absent; mandatory nonhideable indicators. | OPEN |
| M3-SR-007 | Critical | Disclosure boundary | D40: explicit authored vs operational projection, confidentiality responsibility, exact publication authorization and canary tests. | OPEN |
| M3-SR-008 | Major | Rendering and resource safety | D45: Markdown/URL allowlist, confinement, limits, dirty provenance links, all-surface tests and CSP assumptions. | OPEN |
| M3-SR-009 | Major | Static consultation completeness | D46: exact static per-type sections, exhaustive pagination, status and no-JS acceptance. | OPEN |
| M3-SR-010 | Major | Portable artifact routes | Define collision-safe identity-derived bounded path and fragment encoding for all valid IDs including 308-byte fixture; no new engineering validity ceiling. | OPEN |
| M3-SR-011 | Major | Hosting and generation consistency | D46: compatible resources incl late loads, cache assumptions, static limitations, relocation and offline tests. | OPEN |
| M3-SR-012 | Major | Managed output and recovery | D44: exact inventory, ownership, path overlap/alias locking, staging/recovery and ignored output behavior. | OPEN |
| M3-SR-013 | Major | Search and traversal semantics | D47: exact normalization/ranking/filter/URL/traversal rules and independent fixtures. | OPEN |
| M3-SR-014 | Major | Accessibility and performance | D48: applicable WCAG criteria, test matrix, workloads and measurement protocol; calibrate budgets before implementation authorization. | OPEN |
| M3-SR-015 | Major | Deterministic serialization and identity | Define UTF-8/LF, canonical serialization/order, numeric-looking strings, hash domains and noncircular inventory/generation identities; asset reproducibility. | OPEN |
| M3-SR-016 | Major | Trusted publication workflow | D43/D40: bind exact source/package/payload/audience/destination, separate privilege, stale concurrency, authorization and rehearsal tests. | OPEN |
| M3-SR-017 | Critical | Browser origin and project identity | D41: stable ID, trust boundary, legacy/diagnostic identity modes, explicit transfers and negative tests. | OPEN |
| M3-SR-018 | Major | Resource protection and persistence failures | D48: preparse bounds, ambiguity rejection, quota/denial/migration behavior, recovery and no mutation during preview. | OPEN |
| M3-SR-019 | Major | Workspace identity and merge | D49: schemas, immutable revisions, equality, restore/merge, deletion references, migration and transaction CAS. | OPEN |
| M3-SR-020 | Major | Target-specific comparison | D50: target identities, profile scope, completeness precedence, canonical vectors, immutable original context. | OPEN |
| M3-SR-021 | Major | Feedback round trip and authority | D51: exact response correlation, independent reviewers, missing/older revisions, handoff disclosure and authority tests. | OPEN |
| M3-SR-022 | Major | Phase gates and evidence | Define revision-bound review gates, independence, evidence, deviations/skips, human approval and separate publication authorization. | OPEN |
| M3-SR-023 | Minor | Scope boundaries and risk ownership | Clarify legacy/future boundaries and risk owners. | OPEN |
| M3-SR-024 | Minor | Editorial and verification corrections | Fix REQ-103 wording, TST-067 title, manual/automated distinction and historical qualifier. | OPEN |
| M3-SR-025 | Observation | Warning-only regression | Keep historical lifecycle records unchanged; verify warning-only noncompliance fixture and validated policy. | OPEN |

## Correction and acceptance gates

1. Reconcile all 51 decisions with draft requirements, use cases, architecture and independently identifiable acceptance criteria; preserve M1/M2 approved artifacts and public contracts.
2. Formalize functional contracts and state matrices, resolve every finding with exact file/section references and expected verification results. Track deferred implementation choices and their approval gates. Numerical budgets require calibration and approval before implementation authorization.
3. Validate the corrected specification using an identified installed M2 baseline; record actual results and revision, never claim unexecuted tests. Do not edit historical lifecycle records to remove warnings.
4. Independent second specification review checks each finding against corrected revision; no automatic closure. Human specification approval follows resolution of blockers and explicit disposition of remaining findings.
5. Prepare implementation plan, independent plan review and explicit human authorization before product implementation. Independent implementation verification and human acceptance precede release. Official publication requires separately authorized exact content and destination.

This tracker records correction work still required; it is not a corrected normative baseline, approval record, or verification report.

## Correction lot 1 — architecture and responsibility

Proposed corrections for SR-001, SR-004 and SR-023; findings remain OPEN pending independent verification.

| Finding | Changed normative draft sections | Remaining closure evidence |
| --- | --- | --- |
| SR-001 | architecture/components.yaml; architecture/architecture.md; ADR-009; requirements/requirements.yaml (only draft M3 entries); requirements/m3.yaml; verification/m3-traceability.md ownership reconciliation; architecture/m3-normalized-input.md ownership table | Lot 9 full obligation/test trace and independent review of component responsibilities and historical output preservation |
| SR-004 | architecture/m3-normalized-input.md: record, waiver usage, resources, consistency and NI-01–07; architecture/m3-portal.md authority flow | Exact resource/rendering details in lot 3; build outcomes in lot 2; verify internal handoff and independent test oracles, then runtime evidence after authorization |
| SR-023 | architecture/architecture.md and components.yaml future allocations; requirements/requirements.yaml REQ-020; risks/risks.yaml RSK-006–009; verification/m3-traceability.md negative boundary criteria | Complete cross-check of use cases and roadmap at lot 9; independent review |

The architecture changes are specification-only. No M3 runtime implementation, executed acceptance cases or formal finding closure is claimed.

## Correction lot 2 — configuration, build and status

Proposed corrections for SR-003, SR-005 and SR-006; findings remain OPEN pending independent verification.

| Finding | Changed normative draft sections | Remaining closure evidence |
| --- | --- | --- |
| SR-003 | architecture/m3-configuration.md CFG-01–04, CFG-A01–09; architecture/m3-portal.md | Review exact 0.3 common/portal boundary, legacy behavior, invalid overridden options and migration; derive schema fixtures before authorization; reconcile resource/presentation options in lots 3/6 |
| SR-005 | architecture/m3-build.md BLD-01–05, BLD-A01–08; architecture/m3-portal.md | Review every outcome/exit/transport/destination combination; finalize manifest and recovery in lot 5, structured schema and test fixture oracles before authorization |
| SR-006 | architecture/m3-status.md ST-01–03, ST-A01–08; normalized-input.md from lot 1 | Verify completeness arithmetic and nonhideable indicators; reconcile projection exclusions with lot 3, static contract with lot 4, and atomic trace with lot 9 |

Proposed technical decisions not separately approved: exact option names, UUID v4 syntax, build version 0.1 envelope, enumerated stage/reason names, default build/portal location subject to safe output authorization. No config migration, runtime code or released schemas changed. No validation or acceptance execution claimed.

## Correction lots 3–10 — proposed resolutions

All findings remain OPEN for independent review. The following locators identify corrections, not verified closure.

| Finding | Draft correction / independent criterion | Remaining evidence or review |
| --- | --- | --- |
| SR-007 | m3-rendering.md disclosure rule and SEC-01/06/07; m3-output-publication.md CI-02 | Review exact authored/operational boundary, canary and payload checks |
| SR-008 | m3-rendering.md rendering/resources and SEC-02–05 | Review format/URL/confinement contract and calibrated limits |
| SR-009 | m3-consultation.md static contract UI-01; ST-A06 | Verify every authored field and direct tuple reachable without JS |
| SR-010 | m3-consultation.md identity UI-02 | Independently assess hash route, collision and long ID fixtures |
| SR-011 | m3-consultation.md host/resource compatibility UI-03; DET-03 | Review cache assumptions, offline local HTTP and late shards |
| SR-012 | m3-output-publication.md managed destination FS-01–04 | Review ownership, physical overlap and recovery invariants |
| SR-013 | m3-consultation.md search/traversal UI-04–09 | Review deterministic semantic oracles and exact field/URL tables |
| SR-014 | verification/m3-quality.md QA-01–04/07, BASE-04 | Review metrics, workloads, accessibility and preauthorization calibration gate |
| SR-015 | m3-output-publication.md canonical bytes DET-01–03 | Review noncircular digest scopes and independent golden vectors |
| SR-016 | m3-output-publication.md CI-01–03, BASE-05 | Review exact authorization binding, least privilege and ordering |
| SR-017 | m3-workspace-identity.md identity/trust WS-01/02 | Review no-ID and origin boundaries, no false isolation claims |
| SR-018 | verification/m3-quality.md QA-05/06, WS-08/09 | Review bounds, atomic ingestion and degraded persistence |
| SR-019 | m3-workspace-identity.md logical schema/exchange/merge WS-03–10 | Review exact identity semantics, conflicts, deletion and CAS |
| SR-020 | m3-context-feedback.md target profiles/context CT-01–06 | Review per-target completeness and canonical digest fixtures |
| SR-021 | m3-context-feedback.md round trip FB-01–05 | Review revision correlation and independent engineering authority |
| SR-002 | verification/m3-acceptance-matrix.md 94 criteria; tests/acceptance/m3.yaml umbrella case oracle references; m3-traceability.md | Independent obligation-level audit; exact executable fixtures and any remaining splits |
| SR-024 | REQ-103 wording; TST-067 title and manual method; TST-073–075; verification/strategy.md historical qualifier | Check all procedure methods and editorial consistency |
| SR-025 | BASE-07 and ST-A01; historical approved artifacts preserved | Execute pinned historical and corrected checkout validation separately |
| SR-022 | verification/strategy.md M3 phase gates; BASE-06 | Exact revision-bound validation and independent review, human approval separately |

All ten correction lots have draft documentation and proposed criteria. Structural validation using released M2 has not been executed in this session. The independent reviewer must check whether the proposed criteria cover every mandatory obligation, resolve contradictions and decide which schema/fixture details must be fixed before specification approval rather than deferred. No finding closure, specification approval, implementation authorization, test pass or publication is claimed.
