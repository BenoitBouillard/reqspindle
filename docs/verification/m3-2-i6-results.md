# M3.2 I6 installed candidate and regression

The executable candidate is `10c5ddd93d41b5d1487c8952811fb29ff5c02f56`, tree `1c82de6f3f158b2f1794c49ab6fcfcba3062f1fd`, version `0.3.2rc1`. The follow-up evidence commit changes verification records only.

| Distribution | SHA-256 |
| --- | --- |
| `reqspindle-0.3.2rc1-py3-none-any.whl` | `c09086aa6e8d9712f4c023f8a4daae2ba8d5fae875b5b3fb53d514091032d296` |
| `reqspindle-0.3.2rc1.tar.gz` | `1bc5dd37696cd17d281ab524740904d232aee3ce2cd71fc5ad0ec9affafb1640` |

`python -m build --no-isolation` built the source distribution from a Git archive of the candidate and built the wheel from the source distribution. A fresh virtual environment installed the wheel and verification dependencies during setup. Runtime checks used the installed entry point and independent fixtures. The 29 expected schema, guide, French example and static asset/template resources matched across source, sdist, wheel and installed package. The package reports `0.3.2rc1`. The dependency metadata for the resolved versions admits Python 3.11–3.14. Executed runtime evidence covers Python 3.12 with the operating systems and runners below.

## Engineering collection

The installed candidate validated the collection in an ordinary Git repository materialized from the candidate tree. Exit 0, valid integrity, 445 artifacts across 28 files, zero errors and 81 warnings for approved requirements linked to unapproved use cases. Running the pinned v0.3.1 reference on the same collection produced the same graph and diagnostic identities. The requirement, use-case and acceptance definition files match the approved M3.2-20 revision `8c04bbe61668ef04e757eae567e1a05ade09e835`. All 28 M3.2 requirements and three use cases remain approved. The 14 acceptance definitions remain draft.

## Runtime and acceptance selection

Captured [1,182 unique collected nodes](m3-2-i6-evidence/pytest-nodes.txt) from `python -m pytest --collect-only -q tests/m2 tests/m3 tests/m32`. Verified each expected test module was present, including all five M3.2 modules. The reference wheel setup used the pinned v0.3.1 Git release at `8cb014b81d9d76e8d335f57e81ce8156e78f0e6a`. The regression used `RSP_BASELINE_PYTHON` pointing to that installed reference. Linux x86_64, Python 3.12.14, Git 2.56.1, pytest 9.2.0.

The final `python -m pytest -q -rs tests/m2 tests/m3 tests/m32` run passed 1,180 of the 1,182 nodes in 154.21 seconds. The skips were the Windows-only legacy junction fixture and the Windows-only sharing assertion on Linux. Exact-candidate Windows evidence separately exercises the write-path junction and sharing behavior. Both zero and nine-bundle empty portals, the partial portal and the diagnostic-only portal passed their two Chrome mount checks.

The first installed regression exposed a sandbox loopback restriction in the legacy remote-inertness test and a historical portal fixture with stale rule catalogue text. The loopback test passed with its local sentinel enabled. Both current regression fixtures now supply the installed catalogue at the evaluator handoff. Their historical diagnostic and inventory oracles remain intact. The nine affected static/staging checks passed after the fixture change.

| Procedure | Evidence |
| --- | --- |
| 200, 204, 213 | Installed command syntax and streams, authoritative concise and verbose validation, legacy and current policy/catalogue capability checks, and pinned old versus candidate schema behavior. |
| 201, 202, 210, 211 | Exact starters, worktree prerequisites, non-overwriting writes, managed export/check/update/force, fault injection, sharing and reparse/link protection, interruption and recovery. [I4 results](m3-2-i4-results.md) |
| 203 | Zero discovered files, nine selected empty YAML bundles, nonempty successor, complete empty reports and waiver hygiene oracles. [I1 results](m3-2-i1-results.md) |
| 205–208 | Exact arithmetic, filesystem-only admission and limits, rechecked state and bounded JSON delivery. The final regression also exercises the exact parser-depth boundary and a JSON frame at the byte ceiling. [I3 results](m3-2-i3-results.md) |
| 209, 212 | French example, bounded adoption, guide reading and policy escalation, 24 empty publication combinations, valid partial and diagnostic-only controls and Chrome output. [I5 results](m3-2-i5-results.md) |

## Frontend, inventory and canonical readback

Node 24.22.3 and npm 11.19.1 passed frontend type checking, deterministic asset regeneration and all 12 Node tests. The regenerated committed assets had identical bytes.

`scripts/m3_acceptance_fixture.py` created the mixed, paginated and clipped repositories. All three fixtures were committed before their final build. Integration verified each installed build report and inventory using `scripts/verify_m3_output.py`. The consumer refused the intentionally invalid build under the validated publication policy. The clipped control had 1,004 detected, 1,000 exported and four omitted diagnostics. The [browser records](m3-2-i6-evidence/chrome.json) are from Google Chrome 159.0.8154.58 with external browser requests blocked.

`python scripts/m3_canonical_evidence.py <wheel> <output>` ran the five selected canonical receipts across the installed Python reader and exact-source Node reader, all passing. The historical matrix counted 2,681 other obligations outside this vector-only invocation. Their existing regression or historical evidence remains in its respective scope. [Canonical totals](m3-2-i6-evidence/canonical-totals.json)

## Exact-candidate native filesystem writes

Both jobs in the [exact-candidate native run](https://github.com/BenoitBouillard/reqspindle/actions/runs/49024822371) built and installed `0.3.2rc1` from the exact candidate SHA and repeated the I4 native operations on Python 3.12.10 and pytest 9.2.0.

| Native host | Observed outcome | Installed wheel SHA-256 |
| --- | --- | --- |
| [macOS 15 arm64, APFS](https://github.com/BenoitBouillard/reqspindle/actions/runs/49024822371/job/150794769380) | 34 passed, one Windows-only sharing assertion skipped | `53ffcf4d2e5b15b724d08b3368bb4a46f5109f762bf3c102d5d65e171cd94f77` |
| [Windows Server 2025 x64, NTFS](https://github.com/BenoitBouillard/reqspindle/actions/runs/49024822371/job/150794769640) | 35 passed, zero skips | `16d07cb6a94ff77b4db781cb798b1b1689f96df0d407c6cff296a43d39e494fe` |

The exact-candidate results confirm the corrected Windows ancestor pin, reparse and junction refusal, guide and manifest interference controls, no-clobber publication, and hard-link/interruption behavior. The [I4 record](m3-2-i4-results.md#native-execution) preserves the initial failure and corrective rerun. Chrome and the complete M2/M3/M3.2 regression used Linux under the approved execution policy.

Candidates remain advisory and concurrent modifications can escape observed filesystem checks. Independent implementation review and owner acceptance remain separate gates.

## Independent implementation review follow-up

The independent review returned REVISION_REQUIRED on this evidence. The [targeted response](../reviews/m3-2-implementation-review-response.md) describes the four corrections. The [closure verification record](m3-2-closure-results.md) binds the reruns, native results and package hashes to the corrected revision and identifies the earlier evidence that still applies.
