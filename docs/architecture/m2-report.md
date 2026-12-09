# M2 output contracts (draft)

## Validation report 0.2

Retain M1 normalized graph, logical locations, provenance, canonical JSON serialization and diagnostic code meanings except the superseded diagnostic limit behavior. Add integrity (valid, invalid, not_evaluated), policy_compliance (compliant, compliant_with_waivers, non_compliant, not_evaluated), evaluation_complete, diagnostics_complete, diagnostic_counts (detected, exported, omitted), effective_policies and policy_results. The installed tool version and report version are independent. Policy results and resolved settings use the same catalogue as rules/policies. No host paths, generated timestamps or raw error snippets.

| Outcome | Exit | Integrity | Policy compliance | Graph |
|---|---|---|---|---|
| Completed, no unwaived error | success / 0 | valid | derived below | complete |
| Completed, unwaived policy error | invalid / 1 | valid | non_compliant | complete |
| Structural or cycle invariant violation | invalid / 1 | invalid | not_evaluated | null |
| Invalid configuration or input limit preventing collection | invalid / 1 | not_evaluated | not_evaluated | null |
| Operational failure | failure / 2 | retain established integrity or not_evaluated | not_evaluated | null |

In table the first column describes status and exit. On completed policy evaluation: any violated unit -> non_compliant, else any waived -> compliant_with_waivers, else compliant (including no active policies). Only unwaived error blocks; warning/info do not. For early termination evaluation_complete=false unless all required stages completed, policy_results=null and graph=null; integrity is invalid if an invariant violation is established, otherwise valid only if all integrity checks finished. No partial graph. Configured settings may be present once resolved.

Each completed policy result has rule, unit, counts of passed, violated, waived, not_applicable, disabled and unwaived violations by severity. Sum of five counts equals candidate count. Counts of errors/warnings/infos in summary reflect all detected unwaived diagnostics, not only exported ones; waived count separate. Each emitted policy diagnostic retains code, severity, message, artifact_id and logical locations; adds stable unit identity, outcome violated/waived, rationale for waived, reason for unused waiver. Identity for artifact is rule and ID, edge adds type and target, waiver hygiene adds full waiver identity. A cycle includes sorted member IDs, internal edges and witness; locations correspond to members. Do not duplicate every passed/disabled/not_applicable unit. Diagnostic messages are explanatory, never required for machine interpretation.

## Truncation and resources

Keep M1 fixed file/count/total/depth limits. Select at most 1000 diagnostics, prioritized operational failure, invariant/config error, unwaived policy error, warning, info, waived; tie-break by M1 canonical ordering extended with stable identity and canonical details. No DIAGNOSTIC_LIMIT error for truncation in M2. detected=exported+omitted, diagnostics_complete iff omitted=0 for detected diagnostics; evaluation_complete separately reports whether full evaluation finished. Summary counts cover discovered diagnostics, partial on early termination, never imply full policy coverage. Compute outcome before selection. Preserve exact aggregate counts after completed evaluation. Use bounded selection rather than storing every diagnostic. Cycle membership/internal edges total bounded by input graph; do not enumerate cycles. Trusted proposed additional bounds: 1,000,000 artifacts, 2,000,000 edges and 100,000 waivers; exceeding any returns invalid, evaluation incomplete, graph null, RESOURCE_LIMIT with logical scope. These numerical bounds require review and stress verification before approval. An unexpected internal/resource failure returns failure, not success. No time-based output cutoff.

## Discovery reports 0.1

rules: rules_version, tool_version, status, rules (array or null), diagnostics. policies: policies_version, tool_version, project, sources, status, effective_policies (array or null), waivers (array or null), diagnostics. Settings enumerate effective severity per applicable status (global for WAIVER_UNUSED), origin built_in/global/status, and whether context is bypassed. Catalogue describes intrinsic and contextual predicates explicitly. Configuration validity is not artifact integrity. For failures retain only established metadata and no incomplete catalogue/settings.

All outputs use UTF-8 compact JSON, recursively sorted keys, one LF, Unicode code-point ordering, M1 normalized graph ordering. Sort rules/results/settings by code; waiver identities and relationship tuples lexicographically; diagnostics by selection priority and canonical tie-break. Equivalent normalized inputs, options, tool version and observed Git state produce byte-identical outputs across roots. No hidden network or environment-dependent policy decisions.
