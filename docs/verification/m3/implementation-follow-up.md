# M3 implementation review follow-up

The correction under review is `479fbe541b95925b80a4e04e179ede31fb2a5927` on `work`, tree `d7ab6e0069821e861a1ff66f430312efd4487ff6`. The installed verification wheel has SHA-256 `2a7aad31cbf1bb0971284e650afd8b5b411d86a92d50935aa151c6a810c6380c`. The findings were archived at `cae31058808b5d50691cf097118aef4d4118c50a`. The approved specification, case definitions and archived review are unchanged. [Independent implementation review](../../reviews/m3-implementation-independent-review.md)

## B1 · Hierarchy feedback and navigation

The hierarchy now collects unique IDs and directed edge tuples as it renders visible occurrences. The status, **Visible directed edges** list and catalogue selection use that population. The catalogue selection excludes the chosen roots. Occurrence collapse still applies only to the selected branch, and the exploration limits still apply.

The Chromium regression first failed against the reviewed wheel. After collapsing `ALL-REQ-002`, the edge list still included the hidden `ALL-REQ-004 → ALL-REQ-002` link. The corrected wheel passed the same regression, including the exact tuples and catalogue selection at every step. It also followed the catalogue link with both branches collapsed and found only `ALL-REQ-002` and `ALL-REQ-003`. [RSP-TST-043](../../../tests/acceptance/m3.yaml#L143) · [Browser regression](../../../frontend/test/portal-smoke.mjs)

| Diamond state | Unique IDs | Visible directed edges | Occurrences of `ALL-REQ-004` | Catalogue IDs |
| --- | ---: | ---: | ---: | --- |
| Both expanded | 4 | 4 | 2 | 002, 003, 004 |
| Only 003 expanded | 4 | 3 | 1 | 002, 003, 004 |
| Both collapsed | 3 | 2 | 0 | 002, 003 |
| Only 002 expanded | 4 | 3 | 1 | 002, 003, 004 |
| Both expanded again | 4 | 4 | 2 | 002, 003, 004 |

The installed fixture also passed the adjacent relationship and catalogue checks and the root/nested consultation matrix with JavaScript enabled and disabled. All four browser runs used Chromium 156.0.8078.79 on Linux and observed zero external requests. TypeScript type checking and all six frontend tests passed.

## N1 · Configuration schema and installed CLI

The shipped 0.3 `portal` schema now describes only `output_dir`, `publication` and `source_links`, and the CLI uses that subschema to validate authored fields. Committed-link template checks still validate placeholders and resolved URLs. The earlier planning schema stays in its archive.

The installed-wheel checks accepted the supported settings. Both the shipped schema and the CLI rejected `project_id`, `presentation` and `resources`, as well as invalid types, unknown fields and a blank output directory. The CLI returned `PORTAL_CONFIG_INVALID` without creating output for the rejected cases. The command-specific tests also confirmed that `validate` and `policies` preserve engineering behavior on a valid 0.3 envelope with invalid build-only settings. The targeted contracts and configuration run passed 29 tests. [RSP-TST-056](../../../tests/acceptance/m3.yaml#L364) · [Installed schema and CLI checks](../../../tests/m3/test_portal_configuration.py)

## N2 · Historical fixture determinism

Deterministic fixtures set `maintenance.auto=false` and `gc.auto=0` in the fixture repository before the first add or commit. On a mismatch, the assertion writes each invocation's exact stdout and stderr to the pytest temporary directory. The failure text includes those bytes and the exit codes, which lets the CI JUnit artifacts retain the comparison.

Twelve deterministic-report runs passed with four workers. Injected mismatches in the clean and invalid comparisons verified that the failure message and saved files captured the differing output. The released-M1 suite passed 79 tests with its Windows junction test skipped on Linux, using the same maintenance settings through Git's environment configuration. Eight installed-candidate M2 output files matched the released-M2 references byte for byte. The candidate's `validate`, `policies` and `rules` outputs also matched released M2 on the approved `b7a04ff` baseline. The earlier observed maintenance-lock race justifies the fixture change. The cause of every historical byte mismatch remains unconfirmed.

## N3 · Historical Safari attempt

The original job log was recovered through the GitHub connector. At `2026-12-11T04:19:43Z`, `frontend/test/safari-smoke.py:48` was sending `POST /session`. Its `urlopen(..., timeout=30)` call raised `TimeoutError: timed out` while waiting for the HTTP response. Session creation had yet to return, so the script had yet to navigate to a portal page or run its assertions. The same source SHA `86d425746020870513c3bd0ec722966f4ff9dc12` succeeded in the second attempt with Safari 27.2. The logs establish the failing operation. They leave the reason for the WebDriver session timeout unresolved. [Original failed job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48712215614/job/149738058594) · [Successful rerun](https://github.com/BenoitBouillard/reqspindle/actions/runs/48712215614/job/149738912851)

## Follow-up verification

Local runtime was Debian 13.7 x86-64, CPython 3.12.14, Git 2.56.1, Chromium 156.0.8078.79 and Node 24.22.3. The local installed-wheel M2 and M3 suite passed 1,062 tests with one Windows junction skip. Both hosted workflows passed on the correction commit. The M3 run passed the Linux, macOS and Windows wheel jobs, pinned Chromium, read-only hosting and Safari 27.2 with keyboard focus and script-blocked detail consultation. [M3 checkpoint](https://github.com/BenoitBouillard/reqspindle/actions/runs/48716337132) · [Historical compatibility matrix](https://github.com/BenoitBouillard/reqspindle/actions/runs/48716337120)

The correction and evidence are for a targeted independent follow-up review. Human acceptance and any release or publication decision remain separate.
