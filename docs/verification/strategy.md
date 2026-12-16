# Verification strategy

Validate the specifications and examples before implementing the core. During implementation, use unit tests for parsing and validation rules, integration tests against temporary Git checkouts and acceptance tests against the installed package's public interface. Capture the tool version, environment, commit and result for each executed case. The original M1 specification was written before implementation; actual historical execution and acceptance are recorded separately. M3 acceptance cases are draft and unexecuted.

## M1 acceptance contract

The draft [command and report contract](../architecture/m1-report.md) defines the public invocation, exit statuses, JSON shape and codes. The [local input contract](../architecture/m1-local-input.md) defines the authorized root, Git and filesystem behavior, discovery, limits and reproducibility. Use the [minimal fixture](../../examples/minimal/) and the [all-types fixture](../../examples/all-types/) in temporary independent Git repositories. The [normative report examples](../../examples/reports/) cover all three exit categories.

The [M1 catalogue](../../tests/acceptance/m1.yaml) assigns parser and schema corner cases to focused unit checks, Git and filesystem behavior to integration checks, and packaging, public reports and exit semantics to installed-wheel acceptance checks. Reuse shared fixtures at each level and assert public behavior at the process boundary. Run in the single environment selected by the [verification execution policy](../verification-execution-policy.md). Record unsupported OS-specific fixture mechanisms separately from passed cases. At the time of the original M1 specification these procedures were unexecuted; consult the historical M1 acceptance and release records for actual results.

## Coverage and evidence policy proposal

For coverage, an eligible test case is an approved test case with a valid `verifies` link to the requirement. Count covered approved requirements independently of execution outcomes. Missing coverage remains observable even when draft cases exist. Treat automation and manual evidence by the same applicability rules.

For verification, assess the latest valid, applicable execution for each eligible case against the selected baseline. Match the test-definition commit and the tested software revisions. Match the hardware when the verification context requires it. Invalid, outdated and missing evidence remains visible with reasons. Skipped and errored executions do not satisfy a case. Do not silently use older passing evidence when the latest applicable execution was skipped or errored. If results at the same timestamp are inconsistent, mark assessment inconclusive and expose the conflict.

| Requirement verification state | Meaning |
| --- | --- |
| `not_assessed` | The requirement is outside the approved verification set. |
| `not_covered` | The approved requirement has no eligible case. |
| `unverified` | Every eligible case is missing applicable evidence. |
| `partial` | Some eligible cases have applicable passing evidence and the remaining cases lack applicable evidence. |
| `inconclusive` | The applicable evidence includes an unresolved error, skip or conflicting result, with no case currently assessed as failing. |
| `failed` | At least one eligible case has applicable failing evidence. |
| `verified` | Every eligible case has applicable passing evidence. |

The initial policy proposes conservative applicability checks. The team still needs to decide how to reuse evidence across unrelated source changes, how to identify acceptable hardware configurations and how to authenticate manual evidence before M7.

## Reduced M3 verification (historical)

The following records the reduced M3 workflow. Subsequent work follows the [engineering approval process](../engineering-process.md); explicit release and publication decisions remain required but may be recorded in the same approval message when their applicable conditions are satisfied.

Use the [23 active acceptance cases](../../tests/acceptance/m3.yaml) carrying milestone M3. Cases without that milestone are outside the current acceptance gate. The original matrix, refinement criteria, budgets and observation registry are historical. See [scope reduction](../planning/m3-scope-reduction.md).

- Combine specification and revised plan review, then record human approval and renewed implementation authorization.
- Verify the installed candidate wheel, M1/M2 regressions, representative fixtures, essential security and output safety, static and interactive consultation, self-hosting and hosting. Use the single selected environment and desktop Chrome; record actual environments and deviations. Measure practical performance without contractual latency thresholds.
- Record candidate revision, package identity, test results and manual observations. Unexecuted or skipped tests are not passes. Review relevant changed behavior independently before human acceptance. Release and official publication remain separate decisions.

M4 owns coverage/test traceability, M7 owns automated evidence applicability; the draft coverage/evidence policy above is not implemented by M3.
