# M2 implementation review follow-up

**READY_FOR_INDEPENDENT_IMPLEMENTATION_REVIEW**

The follow-up addresses evidence findings from the independent review at 224177ed2d94ff714721c77c1d9444abbf7674c5. The tested implementation-branch commit is 00ca0fee380e4173330a35753409db2e3699c044. The executable, build inputs, approved specifications and historical M1 tests are identical to the reviewed implementation tree. The changes are in test oracles, fixtures and CI comparison. [Independent review](https://github.com/BenoitBouillard/reqspindle/blob/224177ed2d94ff714721c77c1d9444abbf7674c5/docs/reviews/m2-implementation-independent-review.md) · [Tested revision](https://github.com/BenoitBouillard/reqspindle/commit/00ca0fee380e4173330a35753409db2e3699c044)

| Finding | Follow-up |
| --- | --- |
| F1 · RSP-TST-032/033 | Platform evidence complete. Both macOS targets succeeded on the pinned M1 integration merge and the M2 follow-up head. The full eight-target M2 comparison also succeeded. See the December 10 verification below. |
| F2 · RSP-TST-022/023 | Added independent alternatives for origin, allocation, component use and decision subjects. Exercised mixed eligible and obsolete links, explicit off, interface-only default activation and alternate lifecycle endpoints. An installed fixture checks all 15 policy rows with obsolete-reference, maturity and completeness findings present together. Its indirect allocation does not satisfy the originating requirement. |
| F3 · RSP-TST-020/026/029/030 | The semantic oracle joins each finding to its graph location, owning edge, effective severity and applicable declaration. It checks row uniqueness and order, diagnostic identity uniqueness and exported outcome subtotals. The independent location mutation passes the approved schema and now fails the semantic check. Additional tests cover absent edges, altered rationales, catalogue capability mutations, rejected waiver forms at both CLI consumers and every operational code under each forbidden report status. |
| F4 · RSP-TST-024/028/031/032 | Added a reference selector that re-encodes each candidate and prefix fit probe. Differential cases exercise the actual byte budget, count boundaries, pre-reduction ties, omission followed by continued selection, permanent stop before a smaller item and mixed real policy detections. CLI fault cases cross compliant, blocking and incomplete reports with selection, construction, encoding, zero-byte writes, partial delivery and failed recovery. Each delivered recovery is compared to the full independently derived envelope and a schema-valid arithmetic mutation is rejected. An injected second SCC failure preserves the first complete cycle detection. |
| F5 · RSP-TST-033 | The native Unicode fixture checks tied logical locations and exact bytes after reversing artifact and relationship order. CI records observed logical paths and Git facts, then compares equivalent groups separately. The December 10 comparator included both macOS targets. |
| F6 · RSP-TST-032 | Retained a runnable dense-report oracle and replayed the full retained payload, checking its schema, canonical bytes, reverse joins and digest. The fixture and original measurement remain attributed to their producer revision. Separate phase profiling and a high-violation dense resource variant remain unmeasured. |


The regression sources provide the stimuli and expected outcomes separately from the execution evidence. [Policies](../../tests/m2/test_policy_acceptance.py) · [Configuration and catalogue](../../tests/m2/test_configuration.py) · [Semantic joins and SCC retention](../../tests/m2/test_output_semantics.py) · [Selection](../../tests/m2/test_selection_acceptance.py) · [Restitution](../../tests/m2/test_restitution.py) · [Native byte fixture](../../scripts/m2_ci_fixture.py)

## Local evidence

The installed wheel was built from the pinned follow-up commit. Its SHA-256 is `0e6af69061f23e1ada9d6437b6366aea3664e8f45d723f4be0678fd5dde1ec39`. Linux 6.18.64 x86-64, CPython 3.12.14, Git 2.56.1 and pytest 9.2.0 returned 990 passed and one Windows-only skip in 20.87 s. The historical M1 results remain attributed to their original execution revisions. [JUnit](../verification/m2/evidence/review-follow-up/linux-00ca0fe.junit.xml)

The original review script from the pinned review commit also passed against the follow-up wheel. It matched the 65,490-byte clipped diagnostic with 759 retained edges and digest `5bc147ea9087e51ee6847bb0d89898328457b2cd27d4c7e141b0110640b0beda`. It repeated the discovery gate and identical-root checks. A separate replay of the review's F3 reproduction rejected the wrong path in the semantic oracle after validating it against the approved schema. [Pinned review script](https://github.com/BenoitBouillard/reqspindle/blob/224177ed2d94ff714721c77c1d9444abbf7674c5/docs/reviews/m2-independent-check.py)

To reproduce the dense case and check the saved report, run the following with the installed wheel's Python. Supply its source revision and wheel path, and use an unused working directory. To check a retained report, use its matching measurement JSONL in the second command.

```sh
python scripts/m2_resources.py dense work/dense "$candidate_sha" "$wheel" > dense.jsonl
python scripts/m2_dense_oracle.py work/dense/stdout.json dense.jsonl
```

[Dense generator](../../scripts/m2_resources.py) · [Dense oracle](../../scripts/m2_dense_oracle.py) · [Original measurement](../verification/m2/evidence/dense-local.jsonl)

## GitHub Actions

### Initial follow-up at 00ca0fe

[Follow-up run for 00ca0fe](https://github.com/BenoitBouillard/reqspindle/actions/runs/48391516248)

| Runner | Python | Installed-wheel result |
| --- | --- | --- |
| ubuntu-26.04 | 3.11.18 | 990 passed, 1 skipped |
| ubuntu-26.04 | 3.12.16 | 990 passed, 1 skipped |
| ubuntu-26.04 | 3.13.18 | 990 passed, 1 skipped |
| ubuntu-26.04 | 3.14.10 | 990 passed, 1 skipped |
| windows-2025-vs2026 | 3.11.9 | 987 passed, 4 skipped |
| windows-2025-vs2026 | 3.14.10 | 987 passed, 4 skipped |
| macos-latest | 3.11 and 3.14 | Deferred in this run |

Linux skipped the Windows junction case. Windows skipped the POSIX closed pipe, FIFO and two mode-bit cases. The comparator succeeded on the six executed targets. It verified the portable outputs together and the native Unicode outputs within groups with matching observed paths and Git facts. The artifact records which targets belong to each native group. [Comparison job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48391516248/job/148617799201) · [Local native output digests](../verification/m2/evidence/review-follow-up/local-native-comparison.json)

The replay oracle checked all 2,002,225 forward and reverse edges and matched the original raw report digest. This replay used the saved report attributed to 2c042cd7bc9d85ce8c5b4b3a5337e69d6185134d and the follow-up wheel’s installed schemas. The original payload is also available as dense-report.json.gz in the task's downloadable files. Its compressed SHA-256 is `9e1ea6c3f111f24a3f20fbfaf9388a76adb22832892ad906700ac3a738dcb45a`. [Replay result](../verification/m2/evidence/review-follow-up/dense-replay.json)

The follow-up Ubuntu resource job succeeded for all 13 fixtures, including a new installed run of the 2,002,225-edge DAG at 00ca0fee380e4173330a35753409db2e3699c044. The workflow published machine-readable observations, fixture hashes and exact runner evidence. [Resource job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48391516248/job/148616350042) · [Raw measurements](https://github.com/BenoitBouillard/reqspindle/actions/runs/48391516248/artifacts/16327969767) · [CI excerpts and artifact digests](../verification/m2/evidence/review-follow-up/ci-00ca0fe.json)


### December 10 macOS verification

| Tested revision | Runner | Python target | Installed-wheel result |
| --- | --- | --- | --- |
| M1 integration · 9ca1044127267f5a22b1f3f6b53bb98fd48f2374 | macos-26-arm64 | 3.11 | 79 passed, 1 skipped · [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48340558587/job/148856232333) |
| M1 integration · 9ca1044127267f5a22b1f3f6b53bb98fd48f2374 | macos-26-arm64 | 3.14 | 79 passed, 1 skipped · [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48340558587/job/148856232188) |
| M2 · 7798578993cdaca6fa4e5934c99b8f359029433b | macos-26-arm64 | 3.11.9 | 990 passed, 1 skipped · [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48395300168/job/148851657547) |
| M2 · 7798578993cdaca6fa4e5934c99b8f359029433b | macos-26-arm64 | 3.14.10 | 990 passed, 1 skipped · [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48395300168/job/148851658939) |

Each macOS job skipped the Windows-only junction test. The latest M1 integration attempt shows both macOS successes alongside the six Linux and Windows successes. The earlier cancelled attempts remain part of the CI history. [M1 integration run](https://github.com/BenoitBouillard/reqspindle/actions/runs/48340558587)

M2 passed on all eight targets. The byte comparison passed for the shared fixtures and the native Unicode groups with equivalent observed paths and Git facts. The dedicated resource job also succeeded. This completes the platform evidence for F1. The updated evidence is ready for independent follow-up review. Human acceptance remains a separate decision. [M2 run](https://github.com/BenoitBouillard/reqspindle/actions/runs/48395300168) · [Byte comparison artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48395300168/artifacts/16360073301) · [Job records and artifact digests](../verification/m2/evidence/review-follow-up/macos-ci.json)
