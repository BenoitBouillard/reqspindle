# ReqSpindle

ReqSpindle is a lightweight, Git-native requirements engineering, documentation and traceability toolkit for human developers and AI coding agents. It is designed to collect engineering artifacts from Git repositories, validate their structure and relationships, and generate an interactive static engineering portal.

M1 implements offline validation of a single local Git project, including YAML and Markdown artifacts, typed relationships and deterministic JSON reports. The approved input and report formats are both version 0.1. The project owner accepted M1, released as `v0.1.0`. Later milestones cover multiple repositories, test evidence interpretation and portal generation. [Approval record](docs/reviews/m1-baseline-approval.md) · [Roadmap](docs/planning/roadmap.md)

M2 adds decomposition-cycle checks, configurable completeness and lifecycle policies, and exact waivers. The M2 executable accepts artifacts 0.1 and configurations 0.1 and 0.2. It emits validation report 0.2 and discovery reports 0.1. Independent review and explicit owner acceptance are separate from implementation. [M1 acceptance](docs/reviews/m1-acceptance.md) · [M2 specification approval](docs/reviews/m2-baseline-approval.md)

## Install and validate

Use Python 3.11–3.14 and a local Git installation on Linux, Windows or macOS. From a ReqSpindle checkout:

```bash
python -m pip install .
reqspindle validate
reqspindle validate --project .
reqspindle validate --project . --format json
reqspindle rules --format json
reqspindle policies --project . --format json
```

The project directory must be the top level of an ordinary Git worktree with a resolvable HEAD and a root `reqspindle.yaml`. The current directory and text output are the defaults. Exit 0 means success, 1 means invalid project data or an unwaived policy error, and 2 means invocation or operational failure. Rules discovery works outside a project. Policy inspection reads the root configuration without using Git or opening artifacts. The project root and its artifacts are read-only to the validator. File links, nested repositories and external Git metadata are outside the authorized source layout. Git is inspected in a disposable, local projection with sanitized settings. Use a temporary location outside the project with enough room for the Git metadata and tracked content. [Local input contract](docs/architecture/m1-local-input.md) · [M2 report contract](docs/architecture/m2-report.md)

## Build and consult the M3 portal

Use an installed wheel with Git and Python on Linux or macOS. By default, the build writes to the new or empty `build/portal` directory beneath the project. Serve the result over local HTTP from its root or a nested path.

```bash
reqspindle build --project . --output-dir build/portal --format json
python -m http.server 8000 --bind 127.0.0.1 --directory build/portal
```

Open `http://127.0.0.1:8000/`. The catalogue, detail pages and selected diagnostics are available as HTML. Search, filters and graph controls load local assets. The output tree is a standalone artifact. A second build requires another new or empty directory.

For a CI gate, pass `--require-publishable`, capture stdout outside the project, and inspect both the exit code and the build result. Exit 0 means verified generation and a successful requested gate. Exit 1 means a verified local artifact with a rejected gate. Exit 2 means invocation, configuration, generation or result delivery failed. Verify the manifest digest, content fingerprint and inventory before consuming eligible output. The [restricted GitHub Actions rehearsal](.github/workflows/m3-checkpoint.yml) runs the same checks, keeps accepted and rejected review output distinct, and serves the accepted tree at root and nested paths. For GitHub Pages, an explicitly authorized release workflow would upload only the independently verified eligible tree and deploy from a protected environment.

## Develop and verify

To work against the same packaged schemas as users, build and install the wheel after changing Python code or schemas. In a development virtual environment:

```bash
python -m pip install build pytest
python -m build --wheel
python -m pip install --force-reinstall dist/reqspindle-0.3.0-py3-none-any.whl
python -m pytest -q tests/m2 tests/m3
reqspindle validate --project . --format json
```

When changing browser sources, use Node 24.22.3 and npm 11.19.1. Run `npm --prefix frontend ci`, `npm --prefix frontend run typecheck`, `npm --prefix frontend run test` and `npm --prefix frontend run build` before rebuilding the wheel. The installed build command uses the packaged assets.

For a clean-install check, install the wheel in a separate fresh virtual environment and invoke its `reqspindle` entry point from outside the source checkout. The tests commit isolated copies of the example layouts before validating them. Direct self-validation uses the ordinary configured worktree. Keep redirected reports outside it so they do not affect its Git state. The M2 suite reuses applicable M1 assertions through the current output contract. Run the historical suite with its installed wheel and checkout at `v0.1.0`. The [M2 verification records](docs/verification/m2/) identify the exact tested revisions.

## Review the baseline

| Topic | Location |
| --- | --- |
| Product vision and scope | [Vision](docs/vision/vision.md) |
| Actors and use cases | [Actors](docs/actors/actors.yaml), [use cases](docs/use-cases/use-cases.yaml) |
| Requirements | [Requirements](docs/requirements/requirements.yaml), [M3 requirements](docs/requirements/m3.yaml) |
| M3 approved specification | [Reduced scope](docs/planning/m3-scope-reduction.md), [portal contract](docs/architecture/m3-portal.md), [acceptance cases](tests/acceptance/m3.yaml) |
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
