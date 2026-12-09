# ReqSpindle

ReqSpindle is a lightweight, Git-native requirements engineering, documentation and traceability toolkit for human developers and AI coding agents. It is designed to collect engineering artifacts from Git repositories, validate their structure and relationships, and generate an interactive static engineering portal.

The M1 engineering baseline has human approval. Implementation is gated on review and integration of the approval commit into `main`. [Approval record](docs/reviews/m1-baseline-approval.md) M1 defines one offline local validator packaged for Python 3.11 or later. The acceptance cases describe future checks and remain unexecuted. [Roadmap](docs/planning/roadmap.md) · [Bootstrap review disposition](docs/reviews/bootstrap-resolution.md)

## Review the baseline

| Topic | Location |
| --- | --- |
| Product vision and scope | [Vision](docs/vision/vision.md) |
| Actors and use cases | [Actors](docs/actors/actors.yaml), [use cases](docs/use-cases/use-cases.yaml) |
| Draft requirements | [Requirements](docs/requirements/requirements.yaml) |
| Artifact format and authoring rules | [Data model](docs/architecture/data-model.md), [conventions](docs/architecture/conventions.md), [JSON Schemas](schemas/) |
| Traceability and architecture | [Traceability](docs/architecture/traceability.md), [architecture](docs/architecture/architecture.md), [decision records](docs/decisions/) |
| M1 public contract | [Local input and Git](docs/architecture/m1-local-input.md), [CLI and reports](docs/architecture/m1-report.md), [report examples](examples/reports/) |
| Verification and M1 acceptance | [Verification strategy](docs/verification/strategy.md), [acceptance cases](tests/acceptance/m1.yaml) |
| Milestones, risks and review | [Roadmap](docs/planning/roadmap.md), [risks](docs/risks/risks.yaml), [open questions](docs/planning/open-questions.md) |
| Baselines | [Baseline definitions](releases/baselines.yaml) |

## Work with the repository

Start with [AGENTS.md](AGENTS.md) and review the affected requirements before proposing implementation changes. The [project configuration](reqspindle.yaml) points to this repository's own artifact directories. [Examples](examples/README.md) include a minimal project and a proposed ApiScale collection layout. They use independent namespaces.
