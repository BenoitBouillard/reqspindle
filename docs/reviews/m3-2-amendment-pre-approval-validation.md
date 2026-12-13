# M3.2-18 amendment pre-approval validation

**Disposition — READY_FOR_OWNER_APPROVAL**

Validated on 2026-12-12. The supplied independent review concluded `READY_FOR_APPROVAL` at `318153da8094cc70eb686aaedc6acf85e9e3349e`. The validated commit adds only the F37 roadmap correction and is the direct parent of the evidence commit on `work-m3.2`.

| Revision | Commit | Tree |
| --- | --- | --- |
| Validated amendment with F37 correction | `f0afb771b24f5df6e26fe78c10610c0cebc79805` | `5e0502c9cd0dbfc52dcfc576bca105c2fe6e53a9` |
| Previous approved engineering baseline | `3d2a7e8a0f8a93541a749e94901ce91d094b1952` | `f943285c0f4b87b7cd53a9a4a958ea622910c650` |

## Structural validation

The installed ReqSpindle wheel reported `0.3.1` in Python distribution metadata and in both validation reports. The wheel matched the published v0.3.1 release checksum `811bce46c5f2f5161ed5d2b995136dba8c1f7a4e370f6d5eecd57f2c7aa01dd1`. The release tag resolves to `5d34895ddcc8baf87bba279481fd09f6034d6b5f`. Validation ran on Linux x86_64 with Python 3.12.14.

Initial runs in linked Git worktrees returned exit `2` with `GIT_ROOT_INVALID`. Both runs were repeated in ordinary local clones pinned to the same commits. Each clone was clean before and after the command, and each JSON report identified the expected source commit and a clean workspace.

The command ran from each clone's root. The output filenames below show the amendment run. The baseline run used `baseline-ordinary` in place of `amendment-ordinary`.

```sh
e=/workspace/scratch/m32-validation
"$e/venv/bin/reqspindle" validate --project . --format json >"$e/amendment-ordinary.json" 2>"$e/amendment-ordinary.stderr"
```

| Observed result | Approved baseline | Amendment with F37 |
| --- | --- | --- |
| Process exit code and stderr | `0`, empty | `0`, empty |
| JSON report version and status | `0.2`, `success` | `0.2`, `success` |
| Structural integrity | `valid` | `valid` |
| Collection | 27 files, 431 artifacts, 1,181 relationships | 27 files, 431 artifacts, 1,181 relationships |
| Errors / warnings / infos / waived | 0 / 81 / 0 / 0 | 0 / 76 / 0 / 0 |
| Diagnostics detected / exported / omitted | 81 / 81 / 0 | 76 / 76 / 0 |
| Policy compliance | `non_compliant`, evaluation complete | `non_compliant`, evaluation complete |
| JSON SHA-256 | `999a8f216b4a97152577e0e9f2d6e15be6207384331c0692d6e1e69e5cf58da2` | `aa7024f4d954c2d4c66a9a850b6ac4ed5daa1dddd71b25fc674852d200b02fb9` |

Executable regression and browser suites were outside this specification-stage validation under the [verification execution policy](../verification-execution-policy.md).

## Policy-warning comparison

Every warning in both runs was `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`. The amendment retained 76 identical diagnostics with zero additions. The 70 warnings outside M3.2 persisted (68 in `docs/requirements/requirements.yaml` and two in `docs/requirements/m3-1.yaml`). M3.2 warnings went from 11 to six.

Five existing `addresses` edges stopped triggering the warning because their source requirements moved from `approved` to `in_review`.

| Source | Targets (all still `draft`) |
| --- | --- |
| `RSP-REQ-207` | `RSP-UC-002`, `RSP-UC-011` |
| `RSP-REQ-212` | `RSP-UC-002` |
| `RSP-REQ-227` | `RSP-UC-001`, `RSP-UC-003` |

The graph retained every typed relationship and the effective policies were identical. The decrease reflects policy applicability at the new lifecycle statuses. The comparison found zero genuine consistency improvements or regressions in the diagnostics.

## Lifecycle and scope

The committed YAML and validator graph both matched all 28 requirement IDs (`RSP-REQ-200` through `RSP-REQ-227`) and all three use-case IDs (`RSP-UC-026` through `RSP-UC-028`). Requirements 207, 208, 209, 212, 220, 221, 226 and 227 and use case 027 are `in_review`. The other 20 requirements and use cases 026 and 028 remain `approved`.

The approved-baseline diff was confined to the M3.2 amendment specification and review, plus the F37 roadmap correction. Production code, schemas, historical contracts, tests, and previous approval and verification records match the approved engineering baseline. The diff from the independently reviewed revision to the validated revision contains only the one-line roadmap correction. Git whitespace checks passed.

Decision M3.2-18 records selected commit snapshot inspection and the accepted A4 and A5 arbitrations. The original owner approval applies to its recorded revisions. Amendment approval and any subsequent lifecycle changes require explicit owner approval. Implementation planning remains suspended.
