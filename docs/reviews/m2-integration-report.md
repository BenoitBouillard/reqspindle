# ReqSpindle M1/M2 integration report

## Inputs and merge

Both remote refs were fetched and verified as annotated tag objects with the expected peeled commit IDs.

| Input | Tag object | Target commit |
| --- | --- | --- |
| `v0.1.0` | `cdd4cfd6fa3a4299cc56f198792097842f55c338` | `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f` |
| `m2-spec-approved` | `10192d0c0d992c35024b882ee7f462410ccaf230` | `c8f7ac10488265e5a23d8e4b556a10219d145355` |

`integration/m2` started at `v0.1.0`. Merge commit `9ca1044127267f5a22b1f3f6b53bb98fd48f2374` has the M1 target as its first parent and the M2 target as its second parent. The merge retains both histories. This report is a documentation follow-up to the tested merge.

## Conflict resolution and artifact preservation

The only conflict was [the roadmap](../planning/roadmap.md). The resolution retained M1's accepted row and its acceptance evidence, used the approved M2 row and gate verbatim, and updated the status narrative to record both approvals and the M1 release. The README now links to both baselines and retains the M1 installation and verification instructions. No arbitration was needed.

The integrated requirements and use-case catalogues, component definitions, five M2 architecture contracts, three approved ADRs, decision register, schemas, approval record and M2 acceptance definitions are byte-identical to their counterparts at `m2-spec-approved`. This preserves all 24 approved M2 requirements, decisions M2-D01 through M2-D21 and all 15 definitions RSP-TST-019 through RSP-TST-033. The approval record links to the independent review closing all 17 findings. [M2 approval](m2-baseline-approval.md)

The M1 source, build scripts, verification workflow, executable test suite, fixtures, published 0.1 schemas and acceptance evidence match `v0.1.0`. The checker also compared all pre-existing catalogue records and confirmed the expected nine revisions on the M2 side. The M1 requirement set and historical contracts are preserved. The wheel's existing schema glob includes the new specification schemas as data. The M1 schema registry still loads the three 0.1 schemas. [M1 implementation evidence](m1-implementation-report.md) · [M1 acceptance](m1-acceptance.md)

## Local verification

The following commands reproduce the checks on the merge revision in an ordinary clone. The output directory and environments are outside the project. Set `repo` to the absolute path of the clone checked out at the merge commit and `d` to an empty temporary directory.

```sh
git ls-remote origin 'refs/tags/v0.1.0*' 'refs/tags/m2-spec-approved*' refs/heads/review/m2
git cat-file -t v0.1.0
git cat-file -t m2-spec-approved
git rev-parse 'v0.1.0^{commit}' 'm2-spec-approved^{commit}'
git show -s --format='%H %P' HEAD
git diff --exit-code m2-spec-approved HEAD -- docs/architecture/components.yaml \
  'docs/architecture/m2-*.md' 'docs/decisions/adr-00[678]-*.md' \
  docs/planning/m2-decisions.md docs/requirements/requirements.yaml \
  docs/use-cases/use-cases.yaml schemas tests/acceptance/m2.yaml docs/reviews/m2-baseline-approval.md
git diff --exit-code v0.1.0 HEAD -- .github src pyproject.toml setup.py MANIFEST.in \
  reqspindle.yaml 'docs/reviews/m1-*.md' tests/conftest.py tests/unit tests/integration \
  tests/acceptance/m1.yaml tests/acceptance/test_cli.py examples

python -m venv "$d/build"
"$d/build/bin/python" -m pip install 'build>=1.2,<2'
"$d/build/bin/python" -m build --wheel --outdir "$d" "$repo"
python -m venv "$d/install"
"$d/install/bin/python" -m pip install "$d"/*.whl 'pytest>=8.4,<10'
(cd "$repo" && "$d/install/bin/python" -m pytest -q -ra --junitxml="$d/pytest.xml")
(cd "$d" && "$d/install/bin/reqspindle" validate --project "$repo" --format json > self-validation.json)
"$d/install/bin/python" -c 'import json,sys; from reqspindle.schema import SCHEMAS,validator; validator(SCHEMAS["report"]).validate(json.load(open(sys.argv[1], encoding="utf-8")))' "$d/self-validation.json"
```

- **Installed wheel, Linux x86-64, Python 3.12.14.** The full M1 suite returned 79 passed, zero failed and one skip for the Windows junction fixture. An initial run under the command sandbox returned 78 passed, one failed and one skipped because the offline-network test could not open a loopback socket. Rerunning the unmodified suite with loopback access resolved the failure.
- **Installed-package self-validation.** From outside the clean clone, the entry point returned exit 0. The installed report schema accepted the JSON. Report 0.1 recorded 16 files, 141 artifacts, zero diagnostics and clean provenance for the merge SHA. The managed sparse checkout had returned exit 2 with `GIT_INSPECTION_FAILED`. Its Git configuration uses `extensions.worktreeconfig`, which the M1 Git input contract rejects. An ordinary local clone at the same SHA resolved the environment issue.
- **M2 specification checker.** The final checker from `review/m2` at `48bc8ef112921167e0255ed2df97f61644feb0c4` ran with the merge tree as the candidate and the released M1 tree as the historical baseline. The revision-specific adaptation was to supply those trees as inputs. The checker source and its assertions ran unchanged. The run returned exit 0 and verified 141 unique IDs, 349 resolved typed edges, traceability for all 24 M2 requirements, 16 byte-identical historical files and 237 relative Markdown links with zero missing targets. All seven schemas passed their meta-schema checks, 64 local references resolved and all 122 instance probes produced the expected outcomes. The run also passed the checker’s semantic and diagnostic-restitution assertions. [Pinned checker](https://github.com/BenoitBouillard/reqspindle/blob/48bc8ef112921167e0255ed2df97f61644feb0c4/docs/reviews/m2-specification-check-final.py)

```sh
review=48bc8ef112921167e0255ed2df97f61644feb0c4
merge=9ca1044127267f5a22b1f3f6b53bb98fd48f2374
git show "$review:docs/reviews/m2-specification-check-final.py" > "$d/m2-spec-check.py"
mkdir -p "$d/m1" "$d/integrated"
git archive v0.1.0 | tar -xf - -C "$d/m1"
git archive "$merge" | tar -xf - -C "$d/integrated"
"$d/install/bin/python" "$d/m2-spec-check.py" "$d/integrated" "$d/m1"
```

## Cross-platform CI

The push triggered the existing M1 verification workflow. GitHub Actions reported `integration/m2` and head SHA `9ca1044127267f5a22b1f3f6b53bb98fd48f2374` for the run. Each successful job built a wheel, tested an isolated installation, ran the installed CLI against the integrated catalogue, and validated the JSON against the installed 0.1 report schema. [GitHub Actions run 48340558587](https://github.com/BenoitBouillard/reqspindle/actions/runs/48340558587)

All six Linux and Windows jobs passed on attempt 1. GitHub cancelled both macOS jobs on that attempt at 16:01:29 UTC after approximately 15 minutes in the runner queue. Neither had an assigned runner. A failed-jobs rerun requested only those two jobs on the same merge revision.

| Runner | Python | Installed M1 tests | Installed self-validation |
| --- | --- | --- | --- |
| ubuntu-latest | 3.11 | 79 passed, 0 failed, 1 skipped | Passed |
| ubuntu-latest | 3.12 | 79 passed, 0 failed, 1 skipped | Passed |
| ubuntu-latest | 3.13 | 79 passed, 0 failed, 1 skipped | Passed |
| ubuntu-latest | 3.14 | 79 passed, 0 failed, 1 skipped | Passed |
| windows-latest | 3.11 | 77 passed, 0 failed, 3 skipped | Passed |
| windows-latest | 3.14 | 77 passed, 0 failed, 3 skipped | Passed |
| macos-latest | 3.11 | Deferred. Both attempts cancelled in the runner queue | Unverified |
| macos-latest | 3.14 | Deferred. Both attempts cancelled in the runner queue | Unverified |

Linux skips the Windows-only junction fixture. Windows skips the POSIX FIFO fixture and two POSIX mode-bit fixtures. GitHub Actions published the JUnit and self-validation artifacts for the six successful jobs. The owner directed that macOS verification be deferred while runner availability is impaired. The eight-target workflow remains in place. The report commit adds this review document only and uses `[skip ci]` to keep the verification record tied to the integration merge.

## Readiness

**READY_FOR_M2_IMPLEMENTATION_PLANNING.** The integrated revision preserves the approved M2 specification and accepted M1 executable. The specification checker, local M1 regression and catalogue self-validation, and the six executed CI jobs passed. The two macOS CI results remain outstanding under the owner's temporary planning exception. M2 runtime acceptance remains unexecuted, including resource measurements, transport fault checks and cross-platform reproducibility.
