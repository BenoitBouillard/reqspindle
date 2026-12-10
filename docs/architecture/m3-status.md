> **Historical original M3 contract — not an active requirement for reduced M3.** See the [reduced portal contract](m3-portal.md) and [scope decision](../planning/m3-scope-reduction.md). The following original content is retained for reference.

# M3 engineering status and completeness — normative draft

D04, D07, D12–D14, D16–D18, D25, D40, D43, D46 and D47. Use only committed [normalized input](m3-normalized-input.md) and [build results](m3-build.md). This is a presentation contract, not a new engineering assessment.

## ST-01 — Mandatory facts

The dashboard and persistent page-level status summary shall provide portal mode, engineering integrity, policy compliance, validation outcome, blocking validation errors, evaluation completeness, diagnostic restitution completeness, projection completeness, and source provenance. The dashboard additionally exposes exact available aggregate counts and links to the diagnostics, rules/policies and waiver views. These facts remain accessible with JavaScript disabled and in both modes. Preferences cannot hide or change them. Publication eligibility and its effective policy are displayed independently when established for the generated payload; technical eligibility is not authorization. Do not embed build transport or activation claims in staged content: the portal displays the policy qualification conditional on successful activation, and the CLI result supplies actual activation and eligibility. Do not label a preactivation qualification as final publication eligibility.

| Fact | Authoritative source | Required distinction |
| --- | --- | --- |
| Portal mode | qualified handoff | engineering / diagnostic_only |
| Integrity | M2 integrity | valid / invalid / not_evaluated |
| Compliance | M2 policy_compliance | compliant / compliant_with_waivers / non_compliant / not_evaluated |
| Validation outcome | M2 status and exit | success / invalid / failure; failure cannot yield a newly generated portal |
| Evaluation complete | M2 evaluation_complete | true / false |
| Blocking errors | M2 summary.errors and stage facts | exact detected error count; partial count if evaluation incomplete, not evidence of zero overall |
| Diagnostics restitution | M2 diagnostic counts | detected / exported / omitted; completeness iff omitted=0 |
| Projection completeness | actual projection inventory | visible versus omitted records and details, separate from M2 clipping |
| Diagnostic detail completeness | M2 details_complete and projection omissions | per-record original completeness and additional omissions |
| Provenance | retained project/source facts | source key, full HEAD and clean/dirty; unavailable when not established |
| Publication qualification | effective build policy and established facts | conditional on activation; not authorization |

Display status with explicit text, not color alone. No numerical quality score, test coverage, implementation completeness, verification success or inferred approval. A dirty HEAD does not identify exact collected content. Clean engineering provenance does not prove that authorized media bytes are committed; display separate resource provenance and immutable resource digest inventory as defined by m3-output-publication.md. Where no source facts are established, use unavailable/unknown rather than a synthetic clean state or revision.

## ST-02 — Populations and counters

For a normal complete evaluation use exact M2 aggregate counts, regardless of record clipping. Let D be M2 detected, E exported, O omitted; D=E+O, D=errors+warnings+infos+waived. All M2-selected records are retained; P (whole-record projection omissions) is always zero in M3, V (visible records)=E. Do not remove any released report diagnostic field: the released schema and M2 standardized messages, logical locators, safe structured details and explicitly authored rationale are the allowlist. Retain all fields present in that representation without additional detail suppression. Exclude private evaluator ledger and incidental operational fields outside the released representation; they are not selected diagnostics and not counted as projection omissions. If the handoff cannot safely provide a conforming released record, fail generation; do not silently omit it. Original details_complete and related counts remain independent of restitution. Projection completeness indicates whether all expected released fields/records were faithfully projected; a successful build requires this to be complete. D40 authored fidelity applies to every representation. Total detected records not visible equals O, not the number of related explanatory details omitted within records.

D/E/O are exact for the reliably detected population even when evaluation incomplete; do not describe them as the total number of issues in the project when evaluation incomplete. An empty selected array means no selected records, not necessarily no issues. A complete applicable population requires complete evaluation where relevant, complete restitution (or independently established exact scoped completeness), and complete relevant projection; detail completeness must additionally hold for any predicate depending on those details. For an individual known matching record, positive existence can be established even when other records are omitted. Negative existence requires complete applicable evidence. Do not infer missing diagnostic resolution, unused waiver, or no issues from clipping or unavailable facts.

Use these population states consistently:

| State | Meaning |
| --- | --- |
| complete | full applicable population established |
| partial | established subset/counts with known or possible omissions |
| unavailable | no reliable applicable data or function |
| not_applicable | population not defined for this context |
| empty | zero in an established complete applicable population (not a substitute for complete) |

Empty is a display description of a complete zero, not a separate completeness status. For an incomplete evaluation with zero detected, display "0 detected; evaluation incomplete". If a search index cannot be loaded, display unavailable, not zero matches. For a diagnostic-only portal show artifact catalogue, graph and decomposition as unavailable, not empty. A graph may contain isolated vertices and complete zero outgoing relations; these are established empty direct populations. No partial authoritative graph.

## ST-03 — Evaluation views

Show all 43 installed rules, mandatory versus configurable, and exact 15 policy definitions/settings/results when available. Preserve policy activation, severity, setting origin, context gates, waiver capability, unit and five outcome counts (passed, violated, waived, disabled, not_applicable). Distinguish violation count from unwaived severity subtotals. Policy outcomes and compliance derive only from M2; no re-evaluation in UI. Policy results unavailable on incomplete evaluation; retained settings may still be inspected. Declared waivers use exact canonical declaration keys and authored rationale; usage independently consumes evaluator facts, not diagnostic availability. A waived violation is not an ordinary pass; retain original severity and waived designation. Artifactless diagnostics remain discoverable without inventing target artifacts. All projected diagnostics are navigable, copyable and selectively exportable with their applicable completeness information.

Diagnostic explorer uses the exact selected records and all released fields. Search across rule/code, standardized message, available structured detail strings, artifact IDs and logical locations; filters/grouping/sort by rule, category, severity, outcome, artifact and source/path, including explicit artifactless and unavailable values. For diagnostic records, the outcome facet and grouping distinguish released violated and waived values from an explicit No outcome bucket (selector no_outcome), meaning the released outcome field is known absent on that record. Selecting no_outcome matches exactly such records; a known present outcome does not match that selector. A normal outcome=violated or outcome=waived predicate on a known no-outcome record is not_applicable (A), not a confirmed match or negative. An unavailable or indeterminate field is not evidence of absence; use the corresponding five-state result. No outcome is a presentation selector/group label only, never an added M2 outcome field or aggregate policy outcome. Use five-state filter algebra in m3-consultation.md; absence in a clipped scoped population is not a confirmed negative. Default deterministic M2 order; explicit sort ties retain that order. Contextual dashboard/rule/artifact/graph links apply exact scoped filter; diagnostic row links available canonical artifact and related locations, does not invent targets. Copy exact selected record; export explicit selected record set and scope/completeness metadata, not omitted rows or unrelated private annotations. Personal annotation action is separate and targets the record identity defined by D50.

Rule/policy explorer exposes installed definitions including mandatory/configurable category, applicability/context, default activation/severity, allowed overrides, waiver capability, effective per-context settings and origins, and exact available aggregate outcome rows. Link rule to selected diagnostics with scoped completeness and available target artifacts. Distinguish zero count in complete row from unavailable results. Waiver explorer supports search rule/artifact/relationship/rationale, filter usage and rule/target, deterministic sort by declaration identity or chosen field (identity tie), links to rule/artifact/relationship and available matching waived diagnostics; hygiene diagnostics separate from matching waived and unwaived populations, no inference when clipped. All views retain static exhaustive navigation; interactive controls enhance it. See second-correction acceptance refinements for independent cases.

## Independent acceptance criteria (unexecuted)

| ID | Fixture / action | Expected oracle | Trace |
| --- | --- | --- | --- |
| ST-A01 | Complete evaluation with 0 errors, 57 warnings, 0 infos/waived, all violations unwaived | valid integrity, non_compliant, validation success/0, evaluation complete, detected=57; validated qualification true if clean; no quality/coverage score | REQ-068/076/077/081, UC-018/020/021, TST-037/045/046/050 |
| ST-A02 | Complete evaluation with one waived error and no unwaived violation | compliant_with_waivers, validation success/0, summary.errors=0, waived=1; row retains original error severity and waived outcome | REQ-068/077/078, UC-020, TST-037/046/047 |
| ST-A03 | Complete detected 1500, M2 selected 1000, one selected record has details_complete=false | D=1500 E=1000 O=500 P=0 V=1000; exactly 500 records not visible; original detail flag false and related counts retained; projection complete; no inference from absence | REQ-076/089, UC-020, TST-045/058 |
| ST-A04 | Early input rejection with zero completed policy rows, known 1 structural/input diagnostic | diagnostic_only, policy results unavailable, evaluation incomplete, detected count 1; catalogue/graph unavailable, not zero artifacts; no inferred compliant state | REQ-068/076/077/080, UC-018/020, TST-037/045/046/049 |
| ST-A05 | Missing index versus complete search with no match; isolated artifact with zero outgoing edges | unavailable search versus complete empty result; isolated artifact has established zero outgoing links | REQ-069/070/073, UC-018/019, TST-038/039/042 |
| ST-A06 | Disable JS, turn off every optional widget and change themes in both portal modes | mandatory status, provenance and completeness remain accessible as text; personal preferences never alter engineering data | REQ-068/084/091, UC-018/022, TST-037/053/060 |
| ST-A07 | Disable hygiene, clip waived diagnostic, two declared waivers with committed usage used/unused | both declared records retain rationale and exact usage; no reconstructed diagnostic, no inferred pass | REQ-078/083, UC-020, TST-047/052 |
| ST-A08 | Unknown source facts, dirty source, clean source; gate requested and rejected after activation | explicit unknown/dirty/clean states; no exact dirty revision claim; portal conditional qualification distinct from actual CLI gate/activation outcome | REQ-079/081/082, UC-017/021, TST-048/050/051 |

All criteria require independent expected results rather than the implementation's own output as oracle.
