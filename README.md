# ReqSpindle

ReqSpindle is a lightweight, Git-native requirements engineering, documentation and traceability toolkit for human developers and AI coding agents. It is designed to collect engineering artifacts from Git repositories, validate their structure and relationships, and generate an interactive static engineering portal.

The M1 release introduced offline validation of a single local Git project with YAML and Markdown artifacts, typed relationships and deterministic reports. Its original input and report formats were both version 0.1. M2 superseded the report format, and the M3 series added the interactive static portal and project onboarding. M5 adds collection across multiple repositories; evidence interpretation remains a future milestone. [Approval record](docs/reviews/m1-baseline-approval.md) · [Roadmap](docs/planning/roadmap.md)

M2 adds decomposition-cycle checks, configurable completeness and lifecycle policies, and exact waivers. The M2 executable accepts artifacts 0.1 and configurations 0.1 and 0.2. It emits validation report 0.2 and discovery reports 0.1. Independent review and explicit owner acceptance are separate from implementation. [M1 acceptance](docs/reviews/m1-acceptance.md) · [M2 specification approval](docs/reviews/m2-baseline-approval.md)

ReqSpindle v0.5.8 improves the Documents catalogue with source sections, project documents first in List, and a locally remembered List or Tree preference. [v0.5.8 release notes](releases/v0.5.8.md)

ReqSpindle v0.5.7 adds safe regeneration of verified managed portals and an optional live local preview with automatic browser refresh. [v0.5.7 release notes](releases/v0.5.7.md)

ReqSpindle v0.5.6 updates the bundled Mermaid diagram engine to 13.0.0, with no change to authored diagrams or supported data formats. [v0.5.6 release notes](releases/v0.5.6.md)

ReqSpindle v0.5.5 makes the Engineering Portal easier to scan and print: diagnostic status icons in artifact catalogues, individually removable filter selections, a native Print / PDF action with a print layout, and no empty diagnostics section. [v0.5.5 release notes](releases/v0.5.5.md)

ReqSpindle v0.5.4 improves reading and navigation in the Engineering Portal: pages without a permanent sidebar, an optional compact navigation, remembered column selections and tables that stay readable on narrow screens. [v0.5.4 release notes](releases/v0.5.4.md)

ReqSpindle v0.5.3 adds Project Documents: a source configuration can declare repository Markdown documents for the whole project, listed on the portal overview. [v0.5.3 release notes](releases/v0.5.3.md)

ReqSpindle v0.5.2 adds item-declared engineering documents with list and tree catalogues, cross-document navigation and global search, and compact Mermaid action and wheel-zoom controls. [v0.5.2 release notes](releases/v0.5.2.md)

ReqSpindle v0.5.1 adds locally bundled Mermaid diagrams, source and consultation controls, SVG/PNG export, and BFCache restoration. [v0.5.1 release notes](releases/v0.5.1.md)

ReqSpindle v0.5.0 adds federated collection with per-source provenance. [v0.5.0 release notes](releases/v0.5.0.md)

ReqSpindle v0.4.0 adds requirement-to-test and requirement-to-allocation matrices, direct coverage reporting, and matching CLI and portal exports. [v0.4.0 release notes](releases/v0.4.0.md)

## Install and validate

Use Python 3.11–3.14 and a local Git installation on Linux or macOS. Windows is outside the supported runtime scope beginning with M4. From a ReqSpindle checkout:

```bash
python -m pip install .
reqspindle validate
reqspindle validate --project .
reqspindle validate --project . --format json
reqspindle rules --format json
reqspindle policies --project . --format json
```

The project directory must be the top level of an ordinary Git worktree with a resolvable HEAD and a root `reqspindle.yaml`. The current directory and text output are the defaults. Exit 0 means success, 1 means invalid project data or an unwaived policy error, and 2 means invocation or operational failure. Rules discovery works outside a project. Policy inspection reads the root configuration without using Git or opening artifacts. The project root and its artifacts are read-only to the validator. File links, nested repositories and external Git metadata are outside the authorized source layout. Git is inspected in a disposable, local projection with sanitized settings. Use a temporary location outside the project with enough room for the Git metadata and tracked content. [Local input contract](docs/architecture/m1-local-input.md) · [M2 report contract](docs/architecture/m2-report.md)

## Configure a federated project

The M5 implementation uses explicit config 0.4 contexts for federation. Configure
each independent checkout as a `federated-source` and select the roots from a
`federated-project` integration directory. Use `--source KEY` on project
validation, policy discovery or traceability to select the applicable output.
See the installed Engineering Guide for configuration, ownership transfer,
wire formats and publication gates. [Engineering Guide](src/reqspindle/guides/engineering-guide.md)

## Initialize and maintain a project

ReqSpindle v0.3.2 adds empty starter projects, versioned guides and advisory identifier discovery. Run `reqspindle init --name NAME --namespace NAMESPACE` in an ordinary Git worktree, including an unborn branch. Commit the starter before validating or building. Use `reqspindle docs` to export the installed guides and `reqspindle next-id --type TYPE` to inspect the current configured files for a candidate identifier. Use `reqspindle validate --verbose` for policy details. [v0.3.2 release notes](releases/v0.3.2.md)

## Build and consult the portal

Portal generation with `reqspindle build` is supported on Linux and macOS. Serve generated output over HTTP for static browser consultation.

Use an installed wheel with Git and Python. By default, `build` targets `build/portal` beneath the project. It accepts a safe new or empty destination or replaces a complete, verified ReqSpindle portal, including one previously generated for a different project. Edited, incomplete and unrelated output is refused. A failed generation preserves the previous verified portal. Serve the result over HTTP from its root or a nested path.

```bash
reqspindle build --project . --output-dir build/portal --format json
python -m http.server 8000 --bind 127.0.0.1 --directory build/portal
```

Open `http://127.0.0.1:8000/`. The catalogue, detail pages and selected diagnostics are available as HTML. Search, filters and graph controls load local assets.

For live local review, run `reqspindle serve --project . --port 8000` and open the same URL. The foreground service listens on loopback and refreshes open pages as project inputs change. If a build fails operationally, the previous portal is marked stale until a successful rebuild. Press Ctrl+C to stop the service and remove its temporary output.

For a CI gate, pass `--require-publishable`, capture stdout outside the project, and inspect both the exit code and the build result. Exit 0 means verified generation and a successful requested gate. Exit 1 means a verified local artifact with a rejected gate. Exit 2 means invocation, configuration, generation or result delivery failed. Verify the manifest digest, content fingerprint and inventory before consuming eligible output. The [restricted GitHub Actions rehearsal](.github/workflows/m3-checkpoint.yml) runs the same checks, keeps accepted and rejected review output distinct, and serves the accepted tree at root and nested paths. The official GitHub Pages portal uses verified eligible output generated from the clean, explicitly authorized accepted release revision. [Official Engineering Portal](https://benoitbouillard.github.io/reqspindle/)

## Develop and verify

The [local development guide](docs/local-development.md) covers running the CLI from the checkout, previewing the portal, rebuilding the frontend and testing the installed wheel.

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

The [engineering approval process](docs/engineering-process.md), [AI execution policy](docs/ai-execution-policy.md) and [verification execution policy](docs/verification-execution-policy.md) govern ReqSpindle's own development, not projects using the tool. They are selected as Project Documents in the Engineering Portal.

Start with [AGENTS.md](AGENTS.md) and review the affected requirements before proposing implementation changes. The [project configuration](reqspindle.yaml) points to this repository's own artifact directories. [Examples](examples/README.md) include a minimal project and a proposed ApiScale collection layout. They use independent namespaces.

ReqSpindle uses the [Apache License 2.0](LICENSE).
