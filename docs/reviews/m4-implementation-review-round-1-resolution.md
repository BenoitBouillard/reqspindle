# ReqSpindle M4 implementation review, Round 1 resolution

This resolution addresses [Round 1](m4-implementation-review-round-1.md) at `9fa268694817149cbe185fe2e0cdda053f340966`. The corrected software and build inputs are frozen at `01d04494e0dacf01e3534a3c3f81ef1c01f3ad7a`. The verification below follows the owner-approved [proportionality amendment](m4-verification-proportionality-approval.md).

## Corrections and installed results

| Finding | Correction and observed evidence |
| --- | --- |
| Tag admission, REQ-236/237/239/240 and TST-222/225/230 | The portal checks for a character outside Python's whitespace set, including Python's U+001C–U+001F whitespace distinctions. It keeps the original tag for matching and export. The artifact schemas and CLI predicate are unchanged. The installed CLI and Chromium agreed on exact identities and byte-identical JSON and CSV for five scopes covering U+FEFF, an ordinary Unicode tag, an authored tag with adjacent whitespace, an unmatched whitespace variant, and a repeated mixed selection. Both rejected four invalid scopes, including empty and whitespace-only tags and a valid tag combined with an empty tag. Each CLI refusal exited 2 with empty stdout and each portal refusal disabled both export formats. |
| Target dialog lifetime, REQ-240/248 and TST-225/226/242 | Each dialog owns its target reader and abort controller. Closing removes the scope abort listener, aborts the dialog's load and removes the dialog. Result and error updates check that the dialog is still open and its load is active. Chromium observed the scope-listener count return to zero after each of three open/close cycles, including Escape. With a held trace request, direct close and scope replacement both aborted the dialog's fetch, detached the dialog and left its list and status free of late updates. Reopening after cancellation successfully loaded the six targets. |

Executed on Debian 13 Linux x86_64 with Python 3.12.14, Node 24.22.3 and Chromium 156.0.8078.79. The product checks used `RSP_ROUND1=/path/to/installed/reqspindle node test/traceability-smoke.mjs` from `frontend`. The fixture is committed to a disposable Git repository and its installed portal is served only over loopback at a nested path. Typecheck passed, the locked rebuild matched the committed bundle, and all 13 Node tests passed.

## Regression crosswalk

The original campaign log and ordered collection were recovered, as were the `43abd15` targeted log and ordered collection and the later 94-pass log. Matching the pytest progress entries to the recorded node order recovered all 28 original identities. Of those, 27 had corresponding passes in the first targeted run. The remaining node was `test_201_exact_output[project records-True]`, where the fixture observed a disappearing Git maintenance lock.

The installed freeze reran all 28 exact nodes with loopback available, plus the 20 cases in `tests/m4/test_traceability.py`. All 48 passed. The [crosswalk](../verification/m4-round-1-resolution-evidence/failure-crosswalk.tsv) records the original result, first rerun and new frozen result per node. The original full campaign retains its recorded 28 failures. The new run directly covers the recovered gaps in evidence inertness, restitution, guide and native-write fixture behavior.

## Frozen package and evidence reuse

Built the wheel and sdist from a Git archive of the freeze using `python -m build` with `SOURCE_DATE_EPOCH` set to the commit timestamp, then installed the wheel in a fresh virtual environment. Compared all 44 schema, guide and portal resource paths and bytes across the repository, wheel, sdist and installed package. The installed registry also resolved each packaged schema ID locally.

| Archive | SHA-256 |
| --- | --- |
| `reqspindle-0.4.0rc1-py3-none-any.whl` | `5e7c100629f181afca707fa3f669035b2225a99c58cf2ed53438b1eaa768cc65` |
| `reqspindle-0.4.0rc1.tar.gz` | `5a7eef22c2bbd932afa65042d3560adab813cfe7c123298a2b6a74dccc563813` |

The exact archives and checksum manifests are preserved in the task's shared downloads under `reqspindle-m4-round-2/01d04494e0dacf01e3534a3c3f81ef1c01f3ad7a/`. The prior `976aa4f` wheel and sdist were also recovered and match the digests recorded before Round 1. They are preserved under `reqspindle-m4-round-2/976aa4f/`. The shared `pytest-evidence.tar.gz` contains both historical and new logs and the two historical collections. Its SHA-256 is `5780b4d15b3c1f3f92487961166a69cfadb6a969203820d7031ed8cd324fdf6e`.

Only the traceability frontend, its bundle and verification driver changed. The accepted portability, capacity, native error and cleanup, spreadsheet, stage/proof, and unaffected browser evidence remains applicable. The focused run covers the changed admission and dialog ownership behavior. It establishes application-level listener and dialog release and request cancellation. Browser-internal reclamation remains outside the amended verification scope.

The approved specification, engineering inputs and D11 configuration are byte-identical to the review revision. Installed validation and the unfiltered export in an ordinary clean checkout of the freeze reconciled **199/199** approved requirements, the same eligible test identities, 123 approved tests, 503 artifact IDs, 1,490 typed edges and empty diagnostic identities. The coverage rule still applies as an approved-status error with zero waivers. RSP-TST-009/013/015 remain approved pending separate owner retirement authorization.

The candidate is ready for targeted independent Round 2 review. Human implementation acceptance and later integration, release and publication remain separate decisions.
