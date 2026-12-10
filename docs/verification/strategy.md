# Verification strategy

Validate the specifications and examples before implementing the core. During implementation, use unit tests for parsing and validation rules, integration tests against temporary Git checkouts and acceptance tests against the installed package's public interface. Capture the tool version, environment, commit and result for each executed case. The original M1 specification was written before implementation; actual historical execution and acceptance are recorded separately. M3 acceptance cases are draft and unexecuted.

## M1 acceptance contract

The draft [command and report contract](../architecture/m1-report.md) defines the public invocation, exit statuses, JSON shape and codes. The [local input contract](../architecture/m1-local-input.md) defines the authorized root, Git and filesystem behavior, discovery, limits and reproducibility. Use the [minimal fixture](../../examples/minimal/) and the [all-types fixture](../../examples/all-types/) in temporary independent Git repositories. The [normative report examples](../../examples/reports/) cover all three exit categories.

The [M1 catalogue](../../tests/acceptance/m1.yaml) assigns parser and schema corner cases to focused unit checks, Git and filesystem behavior to integration checks, and packaging, public reports and exit semantics to installed-wheel acceptance checks. Reuse shared fixtures at each level and assert public behavior at the process boundary. Run on Windows, macOS and Linux with Python 3.11 and a current supported Python. Record unsupported OS-specific fixture mechanisms separately from passed cases. At the time of the original M1 specification these procedures were unexecuted; consult the historical M1 acceptance and release records for actual results.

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

## M3 phase gates and acceptance

| Gate | Required revision-bound evidence | Authority / outcome |
| --- | --- | --- |
| Corrected specification | All 51 decisions traced; proposed dispositions for SR-001–025, corrected contracts, draft artifacts; installed released M2 validation of exact corrected checkout, actual result and limitations | Independent reviewer assesses, no implementation |
| Independent specification review | Exact reviewed commit, full findings with closure evidence and blockers, preserve historical contracts and approved artifacts | Reviewer independent of author; no author self-closure |
| Human specification approval | Identified reviewed revision, resolved blocking findings, explicit disposition of remaining findings | Owner/designated maintainer records approval in Git; no inference from passing checks |
| Implementation plan | Exact approved spec revision, dependencies, schemas, fixtures, algorithms, security and resource protection, numerical budgets and environments, acceptance matrix, risk/verification strategy | Independent plan review; no product code |
| Implementation authorization | Reviewed plan revision, approved calibration/criteria and explicit authorized scope | Owner/designated maintainer; no inferred authorization |
| Implementation and verification | Candidate implementation SHA, installed wheel digest, exact test definitions/fixtures, results and logs, environment/versions, manual observations, risk-based OS/Python/browser matrix, regression and self-hosting | Record every applicable criterion pass/fail/skip/error/not-run; no fictional evidence |
| Independent implementation review | Candidate SHA and matching evidence; review all mandatory criteria and protected behavior, unresolved risks/deviations | Independent reviewer, blockers resolved before acceptance |
| Human acceptance | Exact verified implementation and review revisions, explicit remaining deviation disposition | Owner/designated maintainer, no inferred release |
| Release and publication | Accepted implementation retained unchanged, release tag/wheel and verified payload identity, separate disclosure/deployment authorization for exact audience/destination | Release authority; isolated test hosting is not official publication permission |

Do not alter an approved baseline silently. A skipped case is not passing evidence; justify applicability/skip and identify compensating evidence and human disposition. Evidence binds to exact revision and artifact; changes require impact assessment and re-verification of affected criteria. Keep automated and manual evidence distinct. No change to prior milestone accepted artifacts or public behavior except explicit approved M3 transition. No new engineering evidence assessment in M3; this is project acceptance governance only.

Reference [acceptance matrix](m3-acceptance-matrix.md) and [quality contract](m3-quality.md). M4 owns coverage/test traceability, M7 owns automated evidence applicability; the draft coverage/evidence policy above is not implemented by M3.
