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

## Second independent review — dispositions and evidence

Reviewed exact commit 591f3761ec517b5bc0aff52cb609ad559a0a5e75, tree dcceff7fa2934b753d713ec3938edefd039e7bca. Owner supplied the complete report in the design discussion. Independent conclusion M3_SPECIFICATION_NOT_READY_FOR_APPROVAL. The following supersedes the earlier OPEN-only disposition for that reviewed revision; it is not an independent closure of the subsequent corrections.

Observed by independent reviewer using isolated released M2 0.2.0 on Linux CPython 3.12.14: corrected checkout 247 artifacts, 571 typed edges, 23 files, 0 errors, 57 warnings (identical diagnostic objects to released M2), integrity valid, policy_compliance non_compliant, evaluation complete, exit 0. Repeated report bytes identical, SHA256 b2ff2fc8c6ecca2b8c72f59f0b28814efbe62ce8c7b9a99be347e5b52cc5a45f. Released wheel digest 86a4383656e7524b6809f2f5f553f07f55095c725f4ad893f03a47e8ea767639. M2 regressions 990 passed, 1 skipped; M1 79 passed, 1 skipped, both skips Windows-only junction fixtures. No M3 runtime evidence. Historical runtime, schemas, CI and approved artifacts preserved. These results belong to the reviewed SHA only. Full report was supplied externally; this is a summary, not a copy of the complete review.

| Finding | Second independent disposition | Blocks at reviewed SHA | Proposed correction since review |
| --- | --- | --- | --- |
| SR-001 | RESOLVED | No | Preserve ownership and verify no regression |
| SR-002 | PARTIALLY_RESOLVED | Yes | Lot F: REQ-104–149 and TST-076–121, R2-01–46; independently audit semantic coverage, not just IDs |
| SR-003 | RESOLVED | No | D52 compatible with released validate/policies; recheck |
| SR-004 | RESOLVED | No | Align normalized input with exact released diagnostics and authorized resource bytes |
| SR-005 | PARTIALLY_RESOLVED | Yes | Lot A: configuration/build D52 stages and failed-build eligibility; R2-01–05 |
| SR-006 | PARTIALLY_RESOLVED | Yes | Lot B/C: status and normalized input, no selected-record omissions, scoped filter logic; R2-08/20 |
| SR-007 | PARTIALLY_RESOLVED (Critical) | Yes | Lot B: REQ-079/089 D40 qualifier, rendering disclosure, R2-09/10 |
| SR-008 | PARTIALLY_RESOLVED | Yes | Lot B: exact media bytes, workspace inert origin, URL encoding; R2-11/12 |
| SR-009 | RESOLVED | No | Preserve static completeness; extend oracle R2-14/23/28–31 |
| SR-010 | RESOLVED | No | Preserve digest routes |
| SR-011 | RESOLVED | No | Preserve generation compatibility |
| SR-012 | PARTIALLY_RESOLVED | Yes | Lot A: project ownership compatibility and prior recovery; R2-06/07 |
| SR-013 | PARTIALLY_RESOLVED | Yes | Lot C: five-state predicates, graph state/collapse, coordinated views; R2-18–22/24–27 |
| SR-014 | RESOLVED | No | Preserve mandatory plan calibration gate |
| SR-015 | RESOLVED | No | Preserve noncircular identities, resource provenance addition |
| SR-016 | RESOLVED | No | Preserve authority and trusted release ordering, pin media inputs |
| SR-017 | RESOLVED (Critical) | No | Preserve same-origin trust boundary; R2-32 |
| SR-018 | RESOLVED | No | Preserve bounded ingestion and degraded persistence |
| SR-019 | PARTIALLY_RESOLVED | Yes | Lot D: canonical immutable equality, all-ingress tombstones and reference-preserving merge; R2-34–36 |
| SR-020 | PARTIALLY_RESOLVED | Yes | Lot E: per-target existence/applicability before fingerprint comparison; R2-38–40 |
| SR-021 | PARTIALLY_RESOLVED | Yes | Lot D: D53 typed attributed disclosure projection, response correlation, authority; R2-41–43 |
| SR-022 | RESOLVED | No | Preserve phase gates |
| SR-023 | RESOLVED | No | Preserve future boundaries; R2-45 |
| SR-024 | PARTIALLY_RESOLVED | No | Lot F: separate manual evidence and synchronize trace prose; R2-46 |
| SR-025 | RESOLVED | No | Preserve historical warning-only behavior |
| SR2-001 | NEW Major | Yes | Lot D: durable groups and receipt membership; R2-37 |
| SR2-002 | NEW Major | Yes | Lot B: resource provenance, supplemental immutable inputs and separate release authorization; R2-13 |

Totals at independently reviewed SHA: 14 resolved, 11 partial (10 blockers), two new Major blockers. D52 and D53 owner choices recorded in m3-decisions.md; all 53 human decisions complete. The six second-correction lots are recorded as proposed corrections, not verified dispositions. Third independent review must reassess the 12 blockers and nonblocking partial finding and check regressions in the 14 resolved findings. New candidate structural validation and independent assessment remain pending. No human specification approval, implementation authorization, runtime implementation or publication.

## Third independent review — disposition and third correction

The independent [round 3 report](https://github.com/BenoitBouillard/reqspindle/blob/870aa024177fccfe1899781b9412ce9891d84ee8/docs/reviews/m3-specification-review-round-3.md) and its evidence are archived separately on review/m3 at commit 870aa024177fccfe1899781b9412ce9891d84ee8. Subject specification 8d2af07a3a29fe8d02dbd91cdfebcb84d79334, tree 3ef774586f320b64a877dabb91497dd4684d0705. Independent conclusion M3_SPECIFICATION_NOT_READY_FOR_APPROVAL. Released M2 0.2.0 validated 339 artifacts, 797 resolved typed relationships, 23 files, 0 errors and 57 exactly unchanged warnings; integrity valid, policy_compliance non_compliant, complete evaluation/restitution, validation exit 0. Repeated report SHA256 031d5e10a707ac935819a8e4578c3794a15de3d75eb958f94d435dfeaefcfed3. Linux CPython 3.12.14: M2 990 passed, one Windows-only skip; first M1 run 78 passed, one failed due copied Git maintenance lock, one Windows-only skip; complete rerun 79 passed, one skip, additional lock-excluded control confirmed historical cause. No M3 runtime evidence. Preserve both initial failure and successful rerun as reported. These results belong to the exact reviewed SHA only.

| Finding | Independent round 3 disposition | Blocks at reviewed SHA | Third correction / preservation |
| --- | --- | --- | --- |
| SR-001 | RESOLVED | No | Preserve ownership |
| SR-002 | PARTIALLY_RESOLVED | Yes | Lot D: 24 existing R2 criteria updated with concrete separate subcases and synchronized YAML; R2-45B separate execution fixture; semantic coverage remains independently reviewable |
| SR-003 | RESOLVED | No | Preserve released configuration compatibility |
| SR-004 | RESOLVED | No | Preserve one run; narrow selected diagnostic scope metadata, no new evaluator |
| SR-005 | RESOLVED | No | Preserve D52; R2-01/02/04 and BLD-A04 paired clean gate and exact error codes |
| SR-006 | RESOLVED | No | Preserve complete selected diagnostics; R2-08 exact identity/field oracle |
| SR-007 | RESOLVED (Critical) | No | Preserve D40, R2-09 sentinel surfaces |
| SR-008 | RESOLVED | No | Preserve exact authorized raster and safe URLs |
| SR-009 | RESOLVED | No | Preserve static consultation |
| SR-010 | RESOLVED | No | Preserve digest routes |
| SR-011 | RESOLVED | No | Preserve generation compatibility |
| SR-012 | PARTIALLY_RESOLVED | Yes | Lot A: m3-output-publication.md requires verified original physical ownership association for no-ID output; R2-06 A–F/REQ-109 |
| SR-013 | PARTIALLY_RESOLVED | Yes | Lot B: m3-consultation.md separates occurrence-scoped hierarchy expansion and canonical graph controls; R2-25/27 extended diamond; preserve five-state operators |
| SR-014 | RESOLVED | No | Preserve quality gates; separate manual QA evidence |
| SR-015 | RESOLVED | No | Keep association outside generation; resource class replay as SR2-002 |
| SR-016 | RESOLVED | No | Preserve separate authorization and trusted workflow |
| SR-017 | RESOLVED (Critical) | No | Preserve origin trust; disabled/temporary no durable access in R2-32 |
| SR-018 | RESOLVED | No | Preserve protection bounds and transaction atomicity |
| SR-019 | PARTIALLY_RESOLVED | Yes | Lot C: projection body deletion/default, explicit retention, tombstones and all-ingress rules; R2-34–37 |
| SR-020 | PARTIALLY_RESOLVED | Yes | Lot B: exact selected diagnostic scope evidence from same evaluator and current retained facts, otherwise unavailable; R2-39/CT-04 |
| SR-021 | PARTIALLY_RESOLVED | Yes | Lot C: D53 field-level minimum, all additional original fields optional, no hidden digest; R2-41/42 |
| SR-022 | RESOLVED | No | Preserve approval/evidence gates |
| SR-023 | RESOLVED | No | Preserve scope, real synthetic execution display R2-45B |
| SR-024 | PARTIALLY_RESOLVED | No | Lot D: CI-03/QA-01 separate automated results, BASE-04/05 mandatory manual; historical prose corrected |
| SR-025 | RESOLVED | No | Preserve historical warning-only behavior and lock incident evidence |
| SR2-001 | RESOLVED | No | Preserve durable groups and receipt membership, R2-37 both import orders |
| SR2-002 | PARTIALLY_RESOLVED | Yes | Lot A: final reference classification before hashing, unknown-to-supplemental new exact authorization and same-class replay; R2-13 |

Round 3 totals: 19 resolved, eight partial (seven Major blockers and one nonblocking Minor); no new findings. Four third-correction lots propose resolution of all eight residual findings without additional human decisions or artifact/criterion IDs. D53 follows the approved minimum, not a new mandatory disclosure restriction. 53 decisions, 93 M3 draft requirements, 88 draft cases, 140 indexed criterion IDs remain. No independent closure claimed for new corrections. Structural validation of the new candidate and fourth independent review remain required. No specification approval, implementation authorization, runtime implementation or publication.

## Fourth independent review — disposition and targeted fourth correction

[Round 4 independent report](https://github.com/BenoitBouillard/reqspindle/blob/606f369ac8792c2a94de9543c3805995f8b9bacb/docs/reviews/m3-specification-review-round-4.md) archived on review/m3 at 606f369ac8792c2a94de9543c3805995f8b9bacb; subject 58fbf01004027c4e67a869c969200481729d951f, tree 4f42e798d4c8faf741f67acdc6aac7c873f19dc8. Independent conclusion M3_SPECIFICATION_NOT_READY_FOR_APPROVAL. Released M2 validated 339 artifacts, 797 relationships, 23 files, zero errors and the same 57 warnings, integrity valid, non_compliant, complete evaluation/restitution, exit 0. Repeat validation SHA-256 11c94be33115328a086ad674abfdc83c558f0ff0ab1cb27b425625ff1046845c. Linux M2 990 passed, M1 79 passed, one Windows-only skip each. These are historical observations for the reviewed SHA, not execution evidence for this correction or M3 runtime.

Round 4 independently resolved SR-013, SR-019, SR-020, SR-021 and SR2-002; the 19 prior resolved dispositions remain unchanged, including both Critical findings. The 24 resolved findings are SR-001, SR-003–011, SR-013–023, SR-025, SR2-001/002. Three residual findings remain partially resolved at the reviewed SHA:

| Finding | Blocks | Proposed fourth correction |
| --- | --- | --- |
| SR-012 Major | Yes | Explicit independently validated matching portal UUID permits D52 occupied managed replacement even without engineering identity; otherwise empty/nonexistent only; R2-06F retained. |
| SR-002 Major | Yes | R2-19 isolated algebra and supported facet-state round trip; R2-28 explicit no_outcome selector distinct from A; R2-44 selected personal review scope and opposite progress/disposition controls. Exact YAML counterparts synchronized. |
| SR-024 Minor | No | TST-067 consumes separately recorded automated CI-03/QA-01 evidence without direct operational criterion claims; BASE-04/05 remain mandatory manual evidence. |

No new finding or owner decision; no new engineering or criterion IDs. All 53 recorded decisions unchanged, 93 M3 draft requirements, 88 draft cases, 140 indexed criterion IDs. Targeted fifth independent review and released structural revalidation required before explicit human specification approval. No implementation authorization, M3 execution or publication.

## Fifth independent review and human approval

[Round 5 report](m3-specification-review-round-5.md) and [evidence](m3-review-evidence/round-5/) were archived at 6690094cf2fef4420d362c045dc8123aa7267106. Subject f923f8579c185fb8707a454774b288882520c8c9, tree ea4259a2556dad71f1e9546dbba83b2cf0c5bc66. Independent conclusion M3_SPECIFICATION_READY_FOR_HUMAN_APPROVAL. SR-012, SR-002 and SR-024 resolved; all 27 findings RESOLVED, zero blockers or new findings. Released M2 validation of the reviewed draft: 339 artifacts, 797 relationships, zero errors and 57 identical historical warnings, repeat SHA-256 8584080109991e7cb1eb8dd2672b58166e7165e691c6a21df0eba0514f6302d0. M2 990 passed, M1 79 passed, one Windows-only skip each. Human approval is separately recorded in [baseline approval](m3-baseline-approval.md) at 175e122941c319aa4d2f89b176bdf0f1fb8bf1ea. Subsequent lifecycle metadata promotion implements that explicit decision; no normative changes, M3 execution or implementation authorization. Revalidate the promoted baseline separately; the prior results belong to the reviewed draft SHA only.
