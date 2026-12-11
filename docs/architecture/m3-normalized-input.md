> **Historical original M3 contract — not an active requirement for reduced M3.** See the [reduced portal contract](m3-portal.md) and [scope decision](../planning/m3-scope-reduction.md). The following original content is retained for reference.

# M3 normalized portal input — normative draft

Applies to D12–D16, D19, D24–D25, D38, D40, D43, D45 and D50; resolves the design questions in SR-001/004. All requirements remain draft. M2 [report](m2-report.md) and [CLI](m2-cli.md) semantics are the authority; the internal handoff is not an additional public report, nor a report-import API.

## Ownership and stage boundary

| Interface | Producer / contract owner | Consumer | Boundary |
|---|---|---|---|
| IFC-001 | CMP-002 collection, CMP-003 evaluator; CMP-004 report owns public restitution | CMP-001 and CMP-004 | Existing M1/M2 contracts unchanged |
| IFC-002 | CMP-003 evaluator owns engineering facts; CMP-004 qualifies restitution; CMP-002 owns authorized resource collection; CMP-001 assembles | CMP-007 | One immutable build input |
| IFC-003 | CMP-007 | CMP-008 | Versioned static and interactive projections, no public authoritative graph API |
| IFC-004 | CMP-008 provides identity/context; CMP-009 owns personal model | CMP-009 and CMP-008 | No personal information enters authoritative generation |
| IFC-005 | CMP-001 owns invocation/result; CMP-007 supplies activation/inventory facts | CMP-010 | Provider-neutral build results, not deployment authority |

The build shall invoke the M1/M2 evaluation exactly once per applicable invocation. Early invocation or portal configuration failure may stop before evaluation. CMP-003 commits only established stage facts at termination; CMP-004 performs normal M2 restitution and qualifies graph availability under M2. A normal invalid input can qualify for diagnostic-only output; operational evaluation or restitution failure cannot qualify for successful generation even if integrity was established valid. The assembler shall reject inconsistent or unqualified facts as operational failure, not repair them by reevaluation. No browser, renderer, or publication workflow may compute engineering policy outcomes or waiver applicability again. The evaluator attaches known scope metadata to selected stable diagnostics during the same run, without exposing omitted diagnostics or a candidate-result ledger. Scope evidence for comparison is limited to these attached facts, complete retained graph identities/lifecycle facts and exact released effective context settings; no query back to evaluator or candidate inference from aggregate counts. Unknown scope stays unavailable.

## Internal record

The following is a logical typed contract, not a mandated on-disk encoding. Required groups exist even when their values are unavailable. Unknown is not an empty collection. Deep immutable values (or equivalent ownership isolation) are required: modifying a producer buffer after commitment cannot change the consumer input; consumers cannot mutate the committed state or later report. The internal contract version is 1.

| Group | Logical fields and availability | Owner |
|---|---|---|
| evaluation | M2 status, exit, integrity, evaluation_complete, policy_compliance; qualified normal restitution flag | CMP-003/004 |
| provenance | project/config facts and logical source provenance exactly when established under M2; full HEAD, cleanliness, logical paths, no checkout absolute path | CMP-002/003 |
| graph | full normalized authored records and exact resolved typed edges plus logical locations, or unavailable; only normal complete valid-integrity evaluation with qualified restitution | CMP-003/004 |
| catalogue | full installed rule definitions and policy definitions; independent of project validity | CMP-003 |
| settings | complete effective engineering settings and origins, or unavailable; full declared waivers, or unavailable; same availability as M2 | CMP-003 |
| results | all 15 policy aggregate rows exactly when evaluation_complete, otherwise unavailable | CMP-003 |
| diagnostics | exact M2 detected counts by severity/outcome and selected ordered exported records with detail completeness, total related counts and structured identity; detected/exported/omitted, diagnostics_complete | CMP-004 |
| diagnostic_scope | For each selected stable policy/hygiene diagnostic, evaluator-established rule/candidate key and exact applicability context discriminator used by M2 (including lifecycle/status where used), and origin/availability of that fact; otherwise explicitly unavailable. For complete retained effective settings publish the exact context keys and activation values; no arbitrary per-candidate results or preselection diagnostic ledger. | CMP-003 |
| waiver_usage | declaration key to used/unused/unknown, as specified below; unavailable when declarations not established | CMP-003 |
| portal_options | validated effective settings and origins, stable logical project ID or absent, publication policy and clean requirement | CMP-001 |
| resources | immutable authorized resource records as specified below; generation diagnostics separate | CMP-002 |

Engineering provenance and configuration values retain M2 availability: retained project/settings/waivers together only after configuration resolution, source facts only after successful Git inspection. Complete results include exact aggregates independent of diagnostic clipping. Do not copy raw diagnostic ledger or the raw operational report into the portal. The set of individual engineering diagnostics available to M3 is exactly the M2-selected population, with all released fields retained as specified in m3-status.md; no whole-record or additional released-detail omissions. M3 shall not recover omitted individual diagnostics from policy internals; usage facts below are a separate committed declaration-level projection, not reconstructed diagnostic rows.

## Exact waiver usage

A declaration key is (rule, artifact, optional relationship type and target) using the existing canonical M2 declaration identity. Produce exactly one usage entry per retained declaration; duplicate declarations are not valid input. The evaluator commits whether that exact declaration matched a waived violation using its own authoritative adjudication state before disposal of private policy state. Hygiene is independent: a waiver is used when a matching violation was actually waived, not when merely eligible or present. For complete evaluation, used iff matched, unused otherwise; this is true when WAIVER_UNUSED is off and when individual diagnostics are omitted. For incomplete evaluation use unknown unless a definitive use was established and retained by the authoritative adjudication stage; absence of a match in an interrupted scan is never unused. If exact facts cannot be established, retain unknown; no successful complete evaluation with unknown declaration usage is permitted. No raw candidate ledger is exposed. Waiver usage is not an extra policy result, and does not change policy counts, waiver rationale, severity or M2 report serialization.

## Resource input

Only build may collect resources, through explicitly configured confined source-relative authorization and format/size controls under D45. The collector supplies immutable records keyed by canonical logical source-relative path and source key, with validated media type, exact authorized validated bytes, without transcoding or metadata removal, with resource provenance status and digest, content digest and explicit omission status. Omitted entries contain no unauthorized bytes. No local absolute path or remote resource fetch. The generator resolves authored references against their logical originating file and the supplied resource index; it cannot open the source filesystem independently. Resources are not engineering artifacts and resource errors do not modify engineering evaluation. Operational collection failures preventing safe generation are build failures; expected missing or disallowed references receive explicit inert fallback. Exact allowlist and numerical limits are specified in the rendering contract and plan calibration gate.

## Consistency and projection rules

Before rendering, check qualified mode, graph availability, unique canonical identities and exact edge endpoints, settings/results availability, declaration usage population, diagnostic arithmetic and retained identity references using established facts; this is contract checking, not rerunning engineering rules. Complete graph is mandatory for engineering mode; diagnostic-only contains no graph or reconstructed artifact catalogue. No raw operational fields, auto-discovered credentials, remotes, host data or absolute checkout paths in published projections. Explicitly authored values retain fidelity per D40. Distinguish M2 detected count, selected count, and visible count (equal to selected); projection whole-record omissions zero. Retain details_complete independently. Reject inconsistent or unsafe released representations rather than silently dropping fields or records. All available selected diagnostics including artifactless records remain inspectable with allowed structured details. Do not report a projection-visible zero as a complete authoritative zero unless the relevant population is established complete.

## Independent acceptance procedures (draft)

| Criterion | Fixture and independent expected result | Trace |
|---|---|---|
| NI-01 | Instrument one valid build: evaluation count 1, normal restitution count 1; isolated generator invoked with copied handoff and a filesystem/network guard sees zero source reads, zero evaluator invocations; mutating producer input after commitment leaves projected content unchanged. | REQ-083 / UC-017 / CMP-002/003/004/007 / TST-052 |
| NI-02 | Inject complete valid-integrity snapshot with one unwaived policy error: validation exit 1, graph present, engineering mode. Inject same established integrity with restitution failure: exit 2, graph absent, no successful activation. | REQ-080/083 / UC-017 / CMP-003/004/007 / TST-049/052 |
| NI-03 | Two valid declarations A and B; evaluator waives one violation with A and B never matches; disable hygiene. Expected usage A used, B unused, zero hygiene diagnostics. Repeat with selected waived diagnostic omitted: same usage, original diagnostic not reconstructed. | REQ-078/083 / UC-020 / CMP-003/004/007/008 / TST-047/052 |
| NI-04 | Interrupted adjudication before any match: both retained declarations unknown, policy results unavailable, no successful generation on operational failure. Corrupt complete handoff to omit B usage: reject operationally without re-evaluation. | REQ-078/083 / UC-017/020 / CMP-003/007 / TST-047/052 |
| NI-05 | Inject M2 detected=1500, selected=1000, omitted=500 with one selected detail incomplete; retain all 1000 selected records including the detail-incomplete one, exclude an incidental private evaluator field outside the released representation. Preserve detected/selected/omitted exactly (1500/1000/500), projection complete, no inference that absent subject has zero diagnostics. | REQ-076/089 / UC-020 / CMP-004/007/008 / TST-045/058 |
| NI-06 | Authorize one PNG under project resources and supply its immutable bytes; reference one unapproved sibling. Render only authorized resource with safe fallback for sibling, zero arbitrary source reads in generator; engineering output unchanged. | REQ-083/088 / UC-017 / CMP-002/007 / TST-052/057 |
| NI-07 | Compare validate/rules/policies outputs before and after M3 integration for identical supported inputs using pinned released M2 and candidate wheel; compare canonical bytes except documented executable-version provenance if present; no additional public graph format or policy. | REQ-083/097 / UC-025 / CMP-001/003/004/010 / TST-052/066 |

Execution evidence is pending implementation and independent review. These are separately identifiable acceptance criteria; the M3 acceptance matrix indexes them.
