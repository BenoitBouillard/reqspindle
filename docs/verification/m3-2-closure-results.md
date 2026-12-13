# M3.2 targeted implementation closure verification

The corrected `0.3.2rc1` candidate is `8376f454df8fc9ebc78b1aca5202e7b31352ed31`, tree `1d148cb80c97d5f48d33c1d32a281ba8308295c9`. The initial corrective revision `aeb2e5039bab2122e6443e9f40b2e890bc664c85` differs only in the Quick Start text assertion, which now handles Windows CRLF while retaining the exact package-to-export byte comparison. The follow-up evidence commit changes verification and review records only. [Response to the independent review](../reviews/m3-2-implementation-review-response.md)

## Installed package and engineering collection

Built from a Git archive of the corrective candidate using `python -m build --no-isolation`, then installed the resulting wheel into the existing isolated candidate verification environment. The wheel was built from the sdist. The initial corrective Linux wheel SHA-256 was `16ba2fc7a4d06c455ca7b72c78e49b929089f0710105af677b8ffc1a2e4a419f` and sdist SHA-256 was `f265cb651d3fdc029e3bb18dade74e24796b36db09d4a27ef3232bbd441c5707`. All installed wheel entry names and bytes match between the corrective revisions.

| Distribution | SHA-256 |
| --- | --- |
| `reqspindle-0.3.2rc1-py3-none-any.whl` | `68fe37ed8d7ff62b8ce7fbab4bab7410e818d46d8e7040878f3bba062e56445c` |
| `reqspindle-0.3.2rc1.tar.gz` | `24d501b2df2cab6766f2b24854980c7a0bcab3e41884bf896d3090f064d2539e` |

All 29 schema, static asset/template, guide and French example resource files agreed byte for byte between source, sdist, wheel and installed package. The corrected modules were also compared across all four forms. Compared to the reviewed wheel, the changed entries were `cli.py`, `git_source.py`, `onboarding.py`, `guides/quick-start.md` and the wheel's `RECORD`.

The installed validator ran `reqspindle validate --project <ordinary Git materialization of the corrected tree> --format json`. It returned exit 0 and valid integrity for 445 artifacts across 28 files, with zero errors and 81 existing warnings. The graph, counts and diagnostics matched the reviewed collection. The 28 approved requirements, three approved use cases and fourteen draft acceptance definitions match the approved baseline `8c04bbe61668ef04e757eae567e1a05ade09e835` byte for byte.

## Linux targeted execution

Linux x86_64, Python 3.12.14, pytest 9.2.0. Git 2.39.5 was built from the upstream v2.39.5 source archive, SHA-256 `5090a469864c489308f6cef2cc5b269d608fe32f19aea37895abd933742446ab`. Its binary was first on PATH for the compatibility run. The modern run used Git 2.56.1. The two Linux runs below exercised the initial corrective revision. At the final corrective revision the affected installed Quick Start and first-commit test passed once with each Git version.

```text
# Git 2.39.5
python -m pytest -q -rs tests/m32/test_onboarding.py -k '201 or 202_worktree or prerequisites'
23 passed, 25 deselected in 6.62s

# Git 2.56.1
python -m pytest -q -rs tests/m32/test_onboarding.py tests/m32/test_next_id.py tests/m32/test_cli.py tests/m32/test_onboarding_portal.py::test_209_starter_first_records_adoption_and_french tests/m2/test_output_semantics.py tests/m3/test_portal_build.py
151 passed, 2 skipped in 47.93s
```

- **Finding 1.** Both Git versions ran fresh `git init`, starter creation and first commit, followed by installed validation of nine bundles with zero artifacts. Before the commit, validate and build refused unresolved HEAD. Negative controls covered invalid loose, packed, all-zero packed and dangling symbolic refs, a nonbranch HEAD, detached unresolved HEAD, and unauthorized worktree layouts. The start-up fixture compared Git metadata before and after init.
- **Finding 2.** All five installed command modes used real pipes with the read end closed before launch. Each exited 2 with no Python shutdown error or traceback. Stderr contained the delivery diagnostic and the corresponding recorded outcome. The tests inspected preserved outputs, guide hashes and manifests, checked read-only behavior for `docs --check`, and asserted that init and docs continued to preserve unrelated files.
- **Finding 3.** Verified the Linux/macOS portal prerequisite immediately above the installed Quick Start build command and matched installed guide bytes to the export. Ran the existing first-records, bounded adoption, policy progression and French example onboarding procedure.
- **Finding 4.** The two Linux skips were the Windows sharing and Windows junction oracles. Those checks use native Windows evidence below.

## Native installed verification

The [initial native run](https://github.com/BenoitBouillard/reqspindle/actions/runs/49037206848) at `aeb2e5039bab2122e6443e9f40b2e890bc664c85` passed on macOS with 47 passes and one skip. Windows passed 47 tests, including the five closed-stdout modes, and failed the guide text assertion because the checkout used CRLF. The direct junction step was skipped in that run after the assertion failed. The initial native wheel hashes were `cb17d9f933eef8a0d7bd7a558b5ab6af4ea3910de3effcc85b7b387a353498aa` on macOS and `25df4a6e7ba8e3e8236a977eb36927d5cd848ade2fed72bbf22353ea6b5b1150` on Windows.

The [final native run](https://github.com/BenoitBouillard/reqspindle/actions/runs/49037461995) rebuilt and installed the final corrective tree on each host with Python 3.12.10 and pytest 9.2.0. Both jobs ran `python -m pytest -q -rs tests/m32/test_onboarding.py`.

| Host | Observed outcome | Installed wheel SHA-256 |
| --- | --- | --- |
| [macOS 15 arm64, APFS, Git 2.56.1](https://github.com/BenoitBouillard/reqspindle/actions/runs/49037461995/job/150835650055) | 47 passed, one Windows sharing assertion skipped | `cc8f8d394116ddaf714892ff08dee9b3912588bd38878eca876bd5536811c59e` |
| [Windows Server 2025 x64, NTFS, Git 2.56.1.windows.2](https://github.com/BenoitBouillard/reqspindle/actions/runs/49037461995/job/150835649628) | 48 onboarding passes, then one direct installed junction pass | `636679a0c58203c4e4f6302e83ce81a4fc7748e60a274b61ba8ec09d5685834a` |

The Windows-only command `python -m pytest -q -rs tests/m32/test_next_id.py::test_207_installed_windows_junction` passed in 0.76 seconds. It created a native junction to a separate directory and confirmed its mount-point reparse tag. Outside Git, the installed CLI returned exit 1 and `INPUT_PATH_UNSAFE` with incomplete inspection, null candidate and null maximum. The diagnostic named only the logical junction path. The before/after inventory matched on directory entries, identities and bytes both inside and outside the project. Removing the junction restored candidate `DEMO-REQ-008`.

## Evidence retained and scope

The reviewed [I6 record](m3-2-i6-results.md) remains the reference for the 1,182-node full installed selection and its 1,180 passes, Node and Chrome checks, canonical vectors, resource inventory and publication grid. The correction changes command delivery, the init-only branch check and one guide. The shared confined filesystem, Windows handles, write protocol, artifact parser, next-id runtime, schemas, portal renderer, frontend code and publication decisions have unchanged bytes. The affected onboarding, publication prerequisites, CLI output and candidate checks were rerun as listed above. The full Python regression, full browser campaign, Node suite, canonical receipt run and unrelated platform checks were reused under the verification policy. The native run covers the affected onboarding commands and the new installed Windows junction fixture.

The Git compatibility result is for the executed Git 2.39.5 and modern Git binaries. Filesystem rechecks retain their observed-state limits, and next-id candidates remain advisory. Independent closure review and formal owner acceptance remain separate gates.
