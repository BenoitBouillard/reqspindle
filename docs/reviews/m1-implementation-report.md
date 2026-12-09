# M1 implementation and verification

## Verdict

**M1 ready for human acceptance.** The 15 approved requirements are implemented. The installed-wheel suite and repository self-validation passed across the required Linux, Windows and macOS matrix. Product acceptance remains a human decision.

## Implementation

- `pyproject.toml`, `MANIFEST.in` and `setup.py` build and expose a single `reqspindle` wheel at development version 0.1.0. The build copies the canonical schemas into the wheel.
- `src/reqspindle/` contains CLI and report presentation, the validation pipeline, guarded discovery, Git provenance, strict parsing, offline schema lookup and relationship indexing. The approved requirements, ADR dispositions and schemas did not need normative changes.
- `tests/unit/`, `tests/integration/`, `tests/acceptance/` and `tests/conftest.py` exercise the existing acceptance definitions. Tests use independently defined expected codes, schema constraints, graph edges and normative reports.
- `.github/workflows/m1.yml` builds a wheel, installs it in a clean environment, runs tests and uploads JUnit and self-validation results. The workflow uses read-only repository permissions and writes reports outside the checkout.
- `LICENSE`, `AGENTS.md`, `docs/architecture/conventions.md` and `docs/planning/open-questions.md` record the Apache 2.0 and approval decisions. `README.md` and the roadmap document the delivered scope.

PyYAML supplies mature platform wheels and a bounded-checked parser with the explicit M1 scalar rules applied by ReqSpindle. jsonschema and referencing provide Draft 2020-12 validation and an offline schema registry. The small MIT-licensed RFC validators provide date-time and URI checking without pulling in unrelated format libraries. Git and the Python standard library supply local plumbing, process isolation, CLI parsing and JSON. PyYAML is MIT-licensed and jsonschema and referencing are MIT-licensed. Dependency ranges and the supported Python versions are in [pyproject.toml](../../pyproject.toml).

Git runs on a disposable projection, with an explicit worktree and metadata directory. It receives fresh configuration with only comparison settings retained, no remote access and no global or repository helper execution. The original checkout is opened by confined filesystem routines. The temporary projection requires enough space for local Git metadata and tracked content. Layouts relying on external object stores, linked or sparse worktrees, or unsafe metadata fail closed.

```bash
reqspindle validate
reqspindle validate --project .
reqspindle validate --project . --format json
```

[Local input contract](../architecture/m1-local-input.md) · [Report contract](../architecture/m1-report.md) · [Requirement catalogue](../requirements/requirements.yaml)

## Verification summary

Evidence was collected against implementation commit `18bc60c83dcdc1c3d7427ea4d1824112cf8f59e9` with Git 2.56.1, Linux x86-64, and the same `reqspindle-0.1.0-py3-none-any.whl` installed into four freshly created virtual environments. Wheel SHA-256 `e1a5c49f71097f10f88733d7023ab35fe4b5b21c325c961d5eac410a83e0b0e0`. The build ran in an isolated build environment and the wheel included the three schemas and license.

| Interpreter | Unit, integration and installed CLI results | Self-validation |
| --- | --- | --- |
| Python 3.11.18 | 79 passed, 1 skipped, 0 failed | Exit 0 |
| Python 3.12.14 | 79 passed, 1 skipped, 0 failed | Exit 0 |
| Python 3.13.5 | 79 passed, 1 skipped, 0 failed | Exit 0 |
| Python 3.14.10 | 79 passed, 1 skipped, 0 failed | Exit 0 |

All four runs skipped only the Windows junction procedure. They passed the Linux symlink, FIFO, non-root unreadable input, nested Git, executable canary and loopback evidence checks. Both successful and invalid JSON results were byte-identical across equivalent project roots. Clean self-validation was run from outside the source checkout. It validated 12 files and 97 artifacts without errors or warnings on all four interpreters. All four reports conformed to the report schema and had SHA-256 `1ac1de3c26f51bd64840d15935ba6988d0bef3b7a3d213d2701a074a8b352dbb`. The minimal and all-types examples passed via the installed command. ApiScale returned exit 1 with `SOURCE_COUNT_UNSUPPORTED`.

Reproduce with a clean wheel installation, `python -m pytest -q -ra --junitxml=/tmp/reqspindle-tests.xml` and `reqspindle validate --project PATH --format json`. This report records the local outcomes, while CI retains its own reports. The [GitHub Actions matrix](https://github.com/BenoitBouillard/reqspindle/actions/runs/48282234362) built fresh wheels and ran the installed tests against the same implementation revision. Earlier runs exposed a nonportable invalid-root fixture; the revised case constructs a directory without initializing Git. The second attempt completed successfully after the requester manually reran the failed macOS work. Both macOS jobs passed their installed-wheel tests and self-validation. JUnit and self-validation reports are preserved as workflow artifacts.

| Runner and Python | Installed suite | Self-validation | Job |
| --- | --- | --- | --- |
| macos-latest, 3.11 | 79 passed, 0 failed, 1 skipped | success | success |
| macos-latest, 3.14 | 79 passed, 0 failed, 1 skipped | success | success |
| ubuntu-latest, 3.11 | 79 passed, 0 failed, 1 skipped | success | success |
| ubuntu-latest, 3.12 | 79 passed, 0 failed, 1 skipped | success | success |
| ubuntu-latest, 3.13 | 79 passed, 0 failed, 1 skipped | success | success |
| ubuntu-latest, 3.14 | 79 passed, 0 failed, 1 skipped | success | success |
| windows-latest, 3.11 | 77 passed, 0 failed, 3 skipped | success | success |
| windows-latest, 3.14 | 77 passed, 0 failed, 3 skipped | success | success |

## Requirement implementation matrix

All IDs below use the `RSP-` prefix. A Linux pass refers to the tested revision and four environments above. The CI matrix above records the corresponding cross-platform results.

| Requirement | Implementation | Source modules | Catalogue cases | Verification and limitations |
| --- | --- | --- | --- | --- |
| REQ-001 | Implemented | cli, engine | TST-001, TST-009 | Linux pass. |
| REQ-002 | Implemented | pyproject.toml, setup.py, CLI | TST-001 | Wheel builds and clean installations passed across the hosted matrix. |
| REQ-003 | Implemented | engine, filesystem, git_source | TST-002, TST-011, TST-016 | Linux pass. |
| REQ-004 | Implemented | parsing | TST-003, TST-012 | Linux pass. |
| REQ-005 | Implemented | schema, graph, parsing | TST-004, TST-012, TST-013 | Linux pass. |
| REQ-006 | Implemented | graph, schema | TST-005, TST-014 | Linux pass. |
| REQ-007 | Implemented | graph | TST-006, TST-013 | Linux pass. |
| REQ-008 | Implemented | report, schema, cli | TST-005, TST-009, TST-010, TST-016 | Linux pass. |
| REQ-009 | Implemented | engine, report, cli | TST-009, TST-011, TST-015, TST-016, TST-017 | Linux pass. |
| REQ-010 | Implemented | graph, report | TST-007, TST-009, TST-013 | Linux pass. |
| REQ-011 | Implemented | git_source, filesystem | TST-002, TST-008, TST-017 | Linux pass. |
| REQ-012 | Implemented | report, graph, engine | TST-010 | Linux pass. |
| REQ-041 | Implemented | filesystem, git_source | TST-011, TST-018 | Linux confinement checks passed; Both Windows jobs passed their applicable confinement checks. |
| REQ-042 | Implemented | filesystem, parsing, report | TST-015 | Limit logic passed in scaled integration fixtures and exact-boundary guarded I/O probes. |
| REQ-043 | Implemented | git_source, engine, filesystem | TST-013, TST-017, TST-018 | Local Linux canaries and the full hosted matrix passed. |

## Acceptance execution matrix

Each row refers to revision `18bc60c83dcdc1c3d7427ea4d1824112cf8f59e9` and the Linux CPython 3.11.18, 3.12.14, 3.13.5 and 3.14.10 executions recorded above. The evidence column locates the executable check groups. `Passed on Linux` is an observed platform result, not a cross-platform acceptance claim.

| Case | Requirements | Execution method | Actual result | Evidence and omissions |
| --- | --- | --- | --- | --- |
| TST-001 | REQ-001, REQ-002 | Wheel build and installed process | Passed in the full hosted matrix | Installed normative reports, default CLI and wheel build above. |
| TST-002 | REQ-003, REQ-011 | Isolated filesystem fixture | Passed on Linux | Discovery eligibility and unique paths. |
| TST-003 | REQ-004 | Focused parser check | Passed on Linux | Markdown/YAML equivalence, empty body and CRLF. |
| TST-004 | REQ-005 | Focused schema and version checks | Passed on Linux | Structural precedence, version dispatch and RFC formats. |
| TST-005 | REQ-006, REQ-008 | Isolated duplicate fixture | Passed on Linux | Aggregate invalid sibling, repeated locations, and normative duplicate report. |
| TST-006 | REQ-007 | Focused relationship graph checks | Passed on Linux | Unknown type, endpoint precedence, missing/invalid/ambiguous targets, duplicates and cardinality. |
| TST-007 | REQ-010 | Isolated graph fixture | Passed on Linux | Incoming references for fan-in and an isolated artifact. |
| TST-008 | REQ-011 | Isolated Git state fixtures | Passed on Linux | Clean detached HEAD, ignored, untracked, staged and unstaged states. |
| TST-009 | REQ-001, REQ-008, REQ-009, REQ-010 | Installed process and warning-only check | Passed on Linux | Three normative reports, strict JSON, usage errors and warning-only exit mapping. |
| TST-010 | REQ-008, REQ-012 | Installed process in equivalent checkouts | Passed on Linux | Byte-identical successful and unsuccessful reports. |
| TST-011 | REQ-003, REQ-009, REQ-041 | Filesystem confinement and redirect checks | Passed in the full hosted matrix | Symlinks, unsafe path syntax, nested Git and FIFO cases passed. Windows CI passed. The Windows junction case is inapplicable on Linux. |
| TST-012 | REQ-004, REQ-005 | Focused parser checks | Passed on Linux | Encoding, tags, scalar rules, malformed front matter and bounded nesting. |
| TST-013 | REQ-005, REQ-007, REQ-010, REQ-043 | Installed all-types validation | Passed on Linux | All ten types and endpoint combinations; cycle left uninterpreted. |
| TST-014 | REQ-006 | Focused identifier tests | Passed on Linux | Canonical numeric suffixes, exact case and namespace admission. |
| TST-015 | REQ-009, REQ-042 | Resource boundary and report cap checks | Passed on Linux | 5 MiB file and depth-50 boundaries, 1,000 diagnostics. Scaled integration fixtures plus guarded I/O probes at 10,000 files and 100 MiB and one past each limit. |
| TST-016 | REQ-003, REQ-008, REQ-009 | Installed configuration failure cases | Passed on Linux | Missing, malformed, version, invalid, foreign, multi-source and permission errors. |
| TST-017 | REQ-009, REQ-011, REQ-043 | Installed Git and artifact failure cases | Passed on Linux | Unavailable Git, invalid root, unborn HEAD and unreadable artifact. |
| TST-018 | REQ-041, REQ-043 | Git and network canaries | Passed on Linux | No unexpected project writes, Git command canary did not execute, and loopback remote/evidence listener was not contacted. |

[Unit tests](../../tests/unit/) · [Local-input integration tests](../../tests/integration/test_local_input.py) · [Installed CLI tests](../../tests/acceptance/test_cli.py)

## Remaining verification

All eight hosted jobs completed with zero failures. Linux and macOS skip the Windows-only junction test. Windows skips the POSIX FIFO and two POSIX mode-bit fixtures. The exact file-count and cumulative thresholds passed focused guarded I/O checks. End-to-end limit tests use scaled fixtures. No changes to the approved requirement text or new architecture approvals are proposed. M2 work, release tagging and package publication are outside this checkpoint.

## Git checkpoint

The work branch started from `dc482319ba15b8b33ac70d81ab5e30877a8c5c3b`, the merge of the approved baseline into `main`. The annotated `baseline-m1` tag still identifies `d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7`.

| Development checkpoint | Commits |
| --- | --- |
| Governance and Apache 2.0 licensing | `ccabcc6` |
| Packaging, strict parsing and graph validation | `cea4808`, `067705a`, `dfa2441` |
| Local discovery, Git snapshot and wheel fixes | `59183a6`, `2364096`, `807ee22` |
| Acceptance cases, CI and usage documentation | `4c304c7`, `02f2284` |
| Initial evidence and CI summaries | `e4d1ea8`, `6c5f285`, `87a5af8` |
| Portability and native path hardening | `18bc60c` |

This verification update is documentation-only. The linked matrix run remains the verification reference for the implementation.
