# M1 to M2 transition (draft, D18)

The approved M1 baseline d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7 and its historical requirements, ADRs, schemas and tests remain unchanged. After explicit approval of the M2 baseline, the following specific obligations are superseded for the M2 executable only. No dual runtime mode. All unlisted M1 obligations remain in force.

| M1 obligation | M2 successor and exact change | Acceptance boundary |
|---|---|---|
| REQ-003, config 0.1 version dispatch | REQ-058: accept 0.1 and 0.2; retain one source, safe includes, Git and root rules for validate | TST-030; old supported input and unsupported versions remain regression cases |
| REQ-008, ADR-005, IFC-001, m1-report.md report version and stdout envelope | REQ-059, 061: report 0.2 only; one document for recoverable parsed invocations; transport/catastrophic failure exception documented | TST-030,032 replace version and envelope assertions in TST-009 |
| REQ-009, m1-report.md exit semantics | REQ-056: exit 1 also for cycles and unwaived error policies; exit 0 for info/warning/waived-only policy outcomes; operational failure precedence unchanged | TST-028,031; retain usage and operational regression tests |
| REQ-010, ADR-005, IFC-001, m1-report.md graph gate | REQ-057: complete graph on normal completed integrity-valid evaluation even with policy errors; no partial graph; normalized edges and reverse references unchanged | TST-024,028 replace success-only gate assertions in TST-009 |
| REQ-007 and ADR-005 M1 acceptance of non-self cycles | REQ-015 adds SCC invariant after structural integrity; existing endpoint/cardinality/self-link checks unchanged | TST-024 supersedes cycle acceptance in TST-013; retain DAG and self-link assertions |
| REQ-006 all duplicate declaration locations | REQ-060 permits explicitly counted omission of explanatory locations under byte budget; one detected diagnostic per duplicate ID retained | TST-031,032 supersede exhaustive restitution assertion only |
| REQ-042, m1-local-input.md and m1-report.md diagnostic cap, severity and emitted summary counts | REQ-053,056,060,061: info and waived outcomes; exact detected counts; no DIAGNOSTIC_LIMIT error; count and byte clipping independent of outcome; unchanged input bounds | TST-029,031,032 supersede cap and summary assertions of TST-015 |
| REQ-001 / M1 CLI unknown command | REQ-044,045: rules and policies recognized; validate options unchanged | TST-020,021; other usage errors retained |

Historical M1 test definitions are executed against M1 only for superseded assertions; run unchanged assertions as M2 regressions and use successor tests for changed behavior. Review each M1 executable fixture for dependencies on old envelopes, counts or graph gates, adapting only the M2 harness and recording its mapping. Do not edit historical test definitions. Consumers pin the old executable for report 0.1 or upgrade parsing to report 0.2, check process status plus document validity, and distinguish integrity from policy compliance. Configuration 0.1 needs no migration. New integrity findings can change results on otherwise compatible inputs.
