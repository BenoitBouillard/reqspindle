# Verification strategy

Validate the specifications and examples before implementing the core. During implementation, use unit tests for parsing and validation rules, integration tests against temporary Git checkouts and acceptance tests against the installed package's public interface. Capture the tool version, environment, commit and result for each executed case. Acceptance cases in [M1](../../tests/acceptance/m1.yaml) are draft procedures. Product execution evidence is pending implementation.

## M1 acceptance contract

The draft [command and report contract](../architecture/m1-report.md) defines the public invocation, exit statuses, JSON shape and codes. The [local input contract](../architecture/m1-local-input.md) defines the authorized root, Git and filesystem behavior, discovery, limits and reproducibility. Use the [minimal fixture](../../examples/minimal/) and the [all-types fixture](../../examples/all-types/) in temporary independent Git repositories. The [normative report examples](../../examples/reports/) cover all three exit categories.

The [M1 catalogue](../../tests/acceptance/m1.yaml) assigns parser and schema corner cases to focused unit checks, Git and filesystem behavior to integration checks, and packaging, public reports and exit semantics to installed-wheel acceptance checks. Reuse shared fixtures at each level and assert public behavior at the process boundary. Run on Windows, macOS and Linux with Python 3.11 and a current supported Python. Record unsupported OS-specific fixture mechanisms separately from passed cases. All cases remain draft and unexecuted.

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
