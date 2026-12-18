# ReqSpindle Quick Start

## Install or update

Use Python 3.11–3.14 in a virtual environment and Git on PATH for project
initialization, validation and builds. Use an ordinary single-source Git worktree.
Linked worktrees and multi-source project configurations are outside this layout.
Activate your virtual environment. From the selected M4 source checkout,
install the package and confirm its version.

```sh
python -m pip install .
reqspindle --version
```

You can also install a wheel built from the same revision with
`python -m pip install /path/to/reqspindle.whl`. When updating, select the
reviewed revision, install with `--upgrade`, and verify the installed version.
Commands run offline after setup.

## Start a project

```sh
git init
reqspindle init --name "My Project" --namespace DEMO
git add reqspindle.yaml docs tests releases
git commit -m "Initialize engineering artifacts"
reqspindle validate
```

ReqSpindle M4 supports Linux and macOS. Windows support for initialization,
validation and guide management applies to the historical v0.3.2 release.

```sh
reqspindle build
```

Run init from the ordinary project root, even before its first commit, or pass
`--project PATH`. Use `--artifacts-dir engineering` to place the starter
collections under a different project-relative directory. Both layouts keep
`reqspindle.yaml` at the root and the guides in `docs/reqspindle`. A regular
project Markdown document directly inside a generated artifact directory is
selected by the configured includes and must use the artifact front matter
envelope. Keep prose-only documents outside those collections.

Validate and build require a Git commit. They can accept an empty collection
under the configured policy. Read the build report to confirm publication
eligibility. Review the portal locally with JavaScript enabled.

For live consultation, run `reqspindle serve --project . --port 8000` and
open `http://127.0.0.1:8000/`. Open pages refresh as project inputs change.
Complete diagnostic-only output is available for local review. On an
operational failure, the preview marks the last successful portal as stale
and retries after further edits. Press Ctrl+C to stop.

For a static copy, rerun `reqspindle build` in the same destination to replace
a complete verified portal. Use a fresh destination if the previous output
is incomplete or contains local edits or unrelated files.

## Add your first artifact

`reqspindle next-id --type actor` uses current configured project files, including
outside Git, and refuses a candidate if required inspection is incomplete. Use
`--namespace DEMO` if more than one namespace is authorized. A candidate is
advisory and reserves nothing. IDs absent from these files may exist in other
branches or history. See the Engineering Guide for allocation governance.

The installed package contains a separate runnable French draft example. Copy
it to a fresh directory, initialize and commit it, and validate it.

```sh
python -c "from importlib.resources import files; from shutil import copytree; from pathlib import Path; path = files('reqspindle').joinpath('guides', 'french-example'); copytree(str(path), Path('french-example'))"
git -C french-example init
git -C french-example add .
git -C french-example commit -m "Ajouter les exemples"
reqspindle validate --project french-example
```

## Review traceability

Run `reqspindle traceability --coverage` for direct test coverage and the
separate descendant indicator. Add `--id DEMO-REQ-001 --include-descendants`
to consult a requirement and its descendants. Use
`--matrix requirement-to-allocation` for explicit component and interface
links. The portal's Traceability page exposes both matrices and CSV and JSON
downloads. For spreadsheet review, import CSV with commas, double-quote
enclosure and every column set to Text, with formula evaluation disabled.

An approved test definition covers an approved requirement through a direct
`verifies` link. Review the objective, steps, expected observations and
relationship before approving a definition. Run the test and record execution
evidence separately. Artifact 0.2 can carry ordered `implementation_refs`
with literal repository paths and optional text selectors on either manual
or automated definitions.
Artifact 0.3 adds an optional `documents` list of repository Markdown files
for any item; see Engineering documents in the Engineering Guide.

## Maintain the guides

`reqspindle docs` exports the guides and manifest to `docs/reqspindle` outside
or inside Git. Set `--output-dir PATH` to select another destination.
Use `reqspindle docs --check` to inspect installed versus local state and
`reqspindle docs --update` to refresh unmodified guides or restore missing
ones. Local edits are preserved in an ordinary update. An explicit
`reqspindle docs --update --force` permanently discards recognized local edits
without prompting or making backups. Preserve edits elsewhere first. For an
invalid manifest, move the managed files and manifest aside, then export again.

For init, docs and next-id, exit 0 means success, 1 means refusal or action
required, and 2 means invalid input or an operational failure. Validate and
build also use 0 for success, 1 for rejection and 2 for operational failure.
Version, rules, docs and next-id have no Git prerequisite. Policies reads
project configuration and has no Git prerequisite.
