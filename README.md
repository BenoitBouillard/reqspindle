# ReqSpindle

ReqSpindle is a lightweight, Git-native requirements engineering, documentation and traceability toolkit for human developers and AI coding agents. It is designed to collect engineering artifacts from Git repositories, validate their structure and relationships, and generate an interactive static engineering portal.

M1 implements offline validation of a single local Git project, including YAML and Markdown artifacts, typed relationships and deterministic JSON reports. The approved input and report formats are both version 0.1. The project owner accepted M1, released as `v0.1.0`. Later milestones cover multiple repositories, test evidence interpretation and portal generation. [Approval record](docs/reviews/m1-baseline-approval.md) · [Roadmap](docs/planning/roadmap.md)

This baseline combines the M1 executable with the approved M2 specification for engineering consistency and configurable policies. M2 implementation acceptance is pending. [M1 acceptance](docs/reviews/m1-acceptance.md) · [M2 approval](docs/reviews/m2-baseline-approval.md)

## Install and validate

Use Python 3.11–3.14 and a local Git installation on Linux, Windows or macOS. From a ReqSpindle checkout:

```bash
python -m pip install .
reqspindle validate
reqspindle validate --project .
reqspindle validate --project . --format json
```

The project directory must be the top level of an ordinary Git worktree with a resolvable HEAD and a root `reqspindle.yaml`. The current directory and text output are the defaults. Exit 0 means success, 1 means invalid project data, and 2 means invocation or operational failure. The project root and its artifacts are read-only to the validator. File links, nested repositories and external Git metadata are outside the authorized source layout. Git is inspected in a disposable, local projection with sanitized settings. Use a temporary location outside the project with enough room for the Git metadata and tracked content. [Local input contract](docs/architecture/m1-local-input.md) · [Report contract](docs/architecture/m1-report.md)

## Develop and verify

To work against the same packaged schemas as users, build and install the wheel after changing Python code or schemas. In a development virtual environment:

```bash
python -m pip install build pytest
python -m build --wheel
python -m pip install --force-reinstall dist/reqspindle-0.1.0-py3-none-any.whl
python -m pytest -q tests/unit
python -m pytest -q tests/integration
python -m pytest -q tests/acceptance
reqspindle validate --project . --format json
```

For a clean-install check, install the wheel in a separate fresh virtual environment and invoke its `reqspindle` entry point from outside the source checkout. The tests commit isolated copies of the example layouts before validating them. Direct self-validation uses the ordinary configured worktree. Keep redirected reports outside it so they do not affect its Git state. The [implementation report](docs/reviews/m1-implementation-report.md) records observed platform results and remaining verification.

## Review the baseline

| Topic | Location |
| --- | --- |
| Product vision and scope | [Vision](docs/vision/vision.md) |
| Actors and use cases | [Actors](docs/actors/actors.yaml), [use cases](docs/use-cases/use-cases.yaml) |
| Requirements | [Requirements](docs/requirements/requirements.yaml) |
| Artifact format and authoring rules | [Data model](docs/architecture/data-model.md), [conventions](docs/architecture/conventions.md), [JSON Schemas](schemas/) |
| Traceability and architecture | [Traceability](docs/architecture/traceability.md), [architecture](docs/architecture/architecture.md), [decision records](docs/decisions/) |
| M1 public contract | [Local input and Git](docs/architecture/m1-local-input.md), [CLI and reports](docs/architecture/m1-report.md), [report examples](examples/reports/) |
| M2 specification | [Functional decisions](docs/planning/m2-decisions.md), [M1-to-M2 transition](docs/architecture/m2-transition.md), [M2 acceptance definitions](tests/acceptance/m2.yaml) |
| Verification and M1 acceptance | [Verification strategy](docs/verification/strategy.md), [acceptance cases](tests/acceptance/m1.yaml) |
| Milestones, risks and review | [Roadmap](docs/planning/roadmap.md), [risks](docs/risks/risks.yaml), [open questions](docs/planning/open-questions.md) |
| Baselines | [Baseline definitions](releases/baselines.yaml) |

## Work with the repository

Start with [AGENTS.md](AGENTS.md) and review the affected requirements before proposing implementation changes. The [project configuration](reqspindle.yaml) points to this repository's own artifact directories. [Examples](examples/README.md) include a minimal project and a proposed ApiScale collection layout. They use independent namespaces.

ReqSpindle uses the [Apache License 2.0](LICENSE).
