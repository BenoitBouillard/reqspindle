# M3.2 specification validation before owner approval

**Disposition — READY_FOR_OWNER_APPROVAL**

Validation ran on 2026-12-12 against `edcf2f5bf7a97e3e96e9ee639c4def2665f381d1` (tree `e82f6bdaffa37f93f796a54b303f3a3178b9db9d`). After fetching from GitHub, the local `work-m3.2` branch and `origin/work-m3.2` resolved to that exact commit. The worktree was clean before and after the command. The accepted executable baseline `v0.3.1` resolves to `5d34895ddcc8baf87bba279481fd09f6034d6b5f`, the merge base with the reviewed revision.

The supplied third independent functional review concluded `READY_FOR_APPROVAL` with zero blockers, zero major findings, zero minor findings and one design observation. F32 remains open for design review. Candidate inspection rechecks should include detached HEAD identity.

## Installed validator

The local environment was macOS 27.2 arm64, Python 3.11.7 and Git 2.54.0. The installed wheel in the existing project virtual environment reported version `0.3.1` through Python distribution metadata and the validation JSON's `tool_version` field.

The following command ran from the repository root with stdout and stderr captured outside the worktree.

```sh
.venv/bin/reqspindle validate --project . --format json >"$evidence_dir/validation.json" 2>"$evidence_dir/validation.stderr"
```

| Observed result | Value |
| --- | --- |
| Process exit status and stderr | `0`, empty stderr |
| JSON report | Version `0.2`, status `success`, integrity `valid` |
| Source provenance | `reqspindle`, exact reviewed commit above, workspace `clean` |
| Policy result | `non_compliant`, evaluation complete, 15 policies evaluated |
| Collection | 27 files, 431 artifacts, 1,181 typed relationships |
| Diagnostic summary | 0 errors, 70 warnings, 0 infos, 0 waived |
| Diagnostic coverage | Complete, 70 detected, 70 exported, 0 omitted |
| Captured JSON SHA-256 | `068457734460d545c7cbcb71ba72f4e9aba262b3af7a6de22f93a84e8ec51ae8` |

The graph contained 8 actors, 10 components, 11 decisions, 5 interfaces, 1 release, 213 requirements, 9 risks, 146 test cases and 28 use cases.

All 70 warnings were `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`. They concern existing `addresses` relationships from approved requirements to draft or in-review use cases. Of these warnings, 68 were in `docs/requirements/requirements.yaml` and 2 were in `docs/requirements/m3-1.yaml`. The requirement and use-case files for every diagnostic endpoint, along with `reqspindle.yaml`, matched the accepted baseline in the Git diff. These existing policy violations account for the `non_compliant` result. The validator reported zero structural errors and zero M3.2 diagnostics.

## Draft status and baseline comparison

| Reviewed bundle | IDs | Verified status |
| --- | --- | --- |
| [M3.2 requirements](../requirements/m3-2.yaml) | `RSP-REQ-200` through `RSP-REQ-227` | All 28 draft |
| [M3.2 use cases](../use-cases/m3-2.yaml) | `RSP-UC-026` through `RSP-UC-028` | All 3 draft |

A parsed check of both YAML bundles matched every expected ID, type and status to the corresponding entry in the validator graph.

`git diff --name-status v0.3.1 HEAD` at the reviewed revision showed ten new M3.2 specification and review files plus one new roadmap row. The full diff confirmed that historical contracts, schemas, implementation, configuration, test definitions, executable tests and historical verification records match `v0.3.1`. The whitespace check `git diff --check v0.3.1 HEAD` passed.

Executable regression and browser suites were outside this specification-stage check under the [verification execution policy](../verification-execution-policy.md). The structural result and independent functional review support the owner approval checkpoint. Artifact approval and implementation authorization remain separate owner decisions.
