# ReqSpindle M3 independent implementation plan review · Round 2

**M3_IMPLEMENTATION_PLAN_NOT_READY_FOR_APPROVAL**

Two Major findings remain open, M3-PLAN-002 and M3-PLAN-007. The follow-up closes the other six Major findings and the Minor wheel-gate finding at the planning level. P09 remains open on the trusted result consumer. P10 remains open on publication-case coverage and evidence rollup. No new functional decision is required.

## Baseline and reproduction

Reviewed remote `spec/m3` commit `89562994655addf4c3f79c020fd12c4b1db773da`, tree `b5ba7db6e368bc72ecf1130782a8d25140fca378`, in a separate clean clone. Its direct parent is round-one archive `6da6de9e728a9456b3212043db1c0437f7ff20f3`. All 44 changes from that parent are in the implementation plan and its companion directory. The pinned approved specifications, released runtime, historical evidence and round-one review are preserved.

Reused the isolated executable built from released M2 `v0.2.0` in round one, then independently ran validate, rules and policies in JSON mode twice in a clean clone of the revised candidate. All six commands exited 0 with byte-identical repeats by command. Validation recorded 339 artifacts, 797 relationships, 23 files, zero errors and 68 warnings, with valid integrity, complete evaluation and noncompliant policy. Its facts match the reviewed engineering baseline except source HEAD provenance. The round-one M1/M2 regressions remain prior evidence.

Reproduced the correction probes, including all 56 reported build-stage controls, six corrected released-M2 fixture roots, two identical 54-file fixture materializations, portable digest verification of the full 19-part row, and exact 6,449/6,450 annotation counts around the token limit. Rebuilt and checked the package workload manifest, ran the canonical Python/JavaScript controls, and reproduced the overlayfs discovery and native probes. Independently counted 2,244 unique proposed observations across 140 criteria. All remain NOT_RUN. [Reproduced probes](m3-implementation-plan-review-evidence/round-2/reproduced-probes.txt) · [Baseline results](m3-implementation-plan-review-evidence/round-2/released-baseline.txt)

## Dispositions

| Finding | Disposition | Review result |
| --- | --- | --- |
| M3-PLAN-001 | Closed at plan level | Fixed discoverable ancestor journal, durable intent and precommitted identity ordering cover previously missing parents. The split bootstrap table identifies crash and restart observations. Closing descendant verifier handles before NTFS rename is explicit. |
| M3-PLAN-002 | **Open · Major** | Terminal-stage negatives now reject. The consumer still accepts coherent repeated facts prohibited by D52. See below. |
| M3-PLAN-003 | Closed at plan level | Same-run origin, exact identity and context, selected ordinal and post-reduction digest bind the evidence across projection. |
| M3-PLAN-004 | Closed at plan level | Closed local wrapper admits private predicates and checks workspace references. Share projects only the public subobject, with an exact encoded control. |
| M3-PLAN-005 | Closed at plan level | Exact tuple and optional digest/reviewer binding, graph-wide late contradiction handling and predecessor controls cover the reported counterexamples. |
| M3-PLAN-006 | Closed at plan level | Parent-bound assembly, bounded contiguous fragments, exact row binding and portable bundled SHA-256 specify the original missing mechanism. Plain HTTP and cancellation still need runtime execution. |
| M3-PLAN-007 | **Open · Major** | Fixture, reviewer selection and manual axis corrections improve traceability. The required build-policy product and evidence binding remain incomplete. See below. |
| M3-PLAN-008 | Closed at plan level | B45 separates its secondary ceiling from the integrated token boundary. Fixed workload manifests and measurement endpoints, separate safety cells and measured 2 GiB target address the finding. Numerical values still require human approval. |
| M3-PLAN-009 | Closed | The final asset-bearing WP09 checkpoint now depends on WP06 and WP08. |

## M3-PLAN-002 · Trusted result consumer accepts impossible D52 facts

The approved D52 lane requires both integrity and policy compliance to be `not_evaluated`. Independently changed each field in a separate schema-valid fixture to `integrity=invalid` or `policy_compliance=compliant`. Recomputed the generation proof, inventory, content fingerprint and exact manifest digest to bind each payload to its result. Both ran through the revised consumer as successful, eligible deliveries. Equality across repeated records proves they agree while leaving the underlying D52 invariant unchecked. The revised 56 controls mutate stages, envelope status, exit, eligibility and selected bindings, with neither of these contradictory validation facts covered.

Make the value constraints for each BLD-02 row executable at the trusted boundary, including the complete D52 rejection facts. Add independent synthetic controls with each prohibited field changed separately, then repeat against the version with consistently recomputed payload hashes. Exercise actual raw stdout admission separately for malformed and multi-document output, since the current proof takes an already parsed result. Trace remains D17/D18/D31/D32/D43/D52, REQ-081/082/095/096/107, BLD-A04/A08 and R2-01. WP01/02/09. [Controlling D52 facts](../architecture/m3-build.md#L32) · [Consumer](../planning/m3-implementation/evidence/semantic_contracts.py#L115) · [Independent results](m3-implementation-plan-review-evidence/round-2/independent.txt)

## M3-PLAN-007 · Fill the policy case product and bind actual evidence receipts

The revised BLD-A04 expands the same 15 build rows. There is still no dirty case for `integrity_valid` or `diagnostic_allowed`, among other applicable combinations. Consequently the registry cannot provide affirmative coverage of the approved policy/status/cleanliness product. Separately, the sample rollup accepts a receipt labeled PASS for a different wheel. It also accepts two receipts with different actual results and the same PASS label. The verification prose requires wheel identity and actual evidence fields, while the machine rule omits the wheel and the sample only compares receipt statuses after candidate/fixture/environment filtering. The probe tests absence, failed/skipped/errored statuses and a wrong candidate. It never tests wrong wheel, same-label conflicting actuals or independently approved exclusions.

Generate the applicable build decision product from an independent table, marking unreachable combinations explicitly. Keep every combination tied to exact process status, eligibility, reasons and new active generation. Make rollup compare the entire required receipt binding, including wheel and full observation address, and validate actual/expected evidence and allowed applicability exclusions before aggregating. Include negatives for these two reproduced counterexamples. Trace remains D34/D43/D48, REQ-081/082/098/149, BLD-A04, QA-07 and R2-46. WP02/09/10. [Approved coverage](../architecture/m3-build.md#L83) · [Build cases](../planning/m3-implementation/fixtures/build-cases.tsv) · [Evidence gate](../planning/m3-implementation/evidence/revised_acceptance_probe.py#L17) · [Independent results](m3-implementation-plan-review-evidence/round-2/independent.txt)

## Remaining obligations

Resolve the two open findings before independent re-review of P09/P10 and human plan and budget approval. The review does not supply implementation authorization. Native ext4/APFS/NTFS, ordinary HTTP browser behavior, browser storage and D53 runtime confidentiality, physical accessibility and candidate performance remain legitimate future acceptance work. This follow-up report and evidence are local to the separate review checkout.
