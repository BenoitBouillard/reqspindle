# M4 candidate verification

## I1 Mixed-version authoring

Baseline 2544ec11346ad46774a5fca27dbd1c6dcfa59fe0. On Cloud Linux x86_64, Python 3.12.14, installed the source-built wheel in an isolated virtual environment. Ran `python -m pytest -q -rs tests/m4/test_authoring.py tests/m2/test_integrity.py tests/m32/test_next_id.py`. Result 99 passed, one native Windows junction case skipped under the approved platform amendment. The authoring cases cover mixed typed endpoints, duplicate identity across versions, YAML/Markdown precedence, ordered references and representative syntax refusals, and installed next-id 0.1. The separate historical `tests/unit/test_parsing.py` could not collect because it imports the removed `Report` class. It is outside the adopted M2/M3/M3.2 regression inventory.

Pending integration assertions for RSP-TST-217/218/228/232: I3 owns current graph serialization and readback of mixed records; I5 owns portal procedure presentation, configured links, dirty HEAD disclosure, inert reference behavior, and no-probe/no-prefetch evidence. I6 owns final wheel and baseline compatibility evidence.

## I2 Authoritative coverage and policy

On the same Cloud environment, installed the I2 wheel and ran `python -m pytest -q -rs tests/m4/test_coverage.py tests/m2/test_integrity.py`. Result 24 passed. Checked exact diamond rows and method masks, evidence invariance for all four outcomes, integer rounding boundaries, waiver/config identities in 0.2/0.3, independent coverage and policy settings, context/bypass, and clipping of a 1,002-diagnostic run with an exact invisible waiver and an invisible error. Retained the original root configuration and test lifecycle states.

I3 owns installed wire contracts and readback, recovery/null facts, waiver reason and diagnostic scope joins, and agreement between the selected diagnostic prefix and the same run's receipt. I4/I5 own scope and display parity. I6 owns complete baseline reconciliation and D11.

## I3 Versioned producer boundaries

On Cloud Linux x86_64/Python 3.12.14, installed the development wheel, refreshed the corrected package and schema files, and ran `python -m pytest -q -rs tests/m4 tests/m2/test_integrity.py`. Result 75 passed. Covered installed validate 0.3, rules 0.2 (44), policies 0.2 (16), build-result 0.2, proof v2 and portal 0.2. Observed complete policy rejection with retained facts, each publication policy with the requested gate, occupied-destination byte preservation, diagnostic-only generation, and null coverage on restitution recovery with retained policy totals. The planning build-result prototype described unreleased fields; the packaged schemas follow the reduced executable envelope with only the version and diagnostic contract changing.

Remaining candidate assignments include packaged wheel rerun, independent historical stage readback, rehashed kind, slot and range mutations, actual split assembly, diagnostic clipping/receipt tampering, finite-volume/resource measurements, and browser consumption of portal 0.2 in I5.

## I4 Traceability CLI and exports

On Cloud Linux x86_64/Python 3.12.14, ran `python -m pytest -q -rs tests/m4/test_traceability.py` against the refreshed development installation. Result 20 passed. Verified direct and expanded populations for all eight selectors, exact facet normalization, equivalent JSON and parsed CSV identities, canonical JSON bytes, guarded titles, complete empty output, option and selection exits, both formats and matrices rejecting last-target omission/substitution before stdout, positive short writes, and injected interruption after a prefix.

Remaining candidate assignments include assembled-wheel parity, non-mocked transport interruption, finite-volume spool failure and cleanup, producer-only memory and near-budget measurements, and browser/spreadsheet parity.

## I5 Portal and installed guides

Cloud Linux x86_64/Python 3.12.14, Node 24.22.3 and Chromium. Built from the locked frontend dependencies and installed a source-built wheel. The nested local-only Chromium smoke checked four byte-equivalent CLI/browser downloads, canonical ordering after changing view sort, a filtered projection with absent and hidden targets, the cross-matrix and keyboard navigation into the approved-covered catalogue. No outbound requests or uncaught page errors were observed. Frontend typecheck and build succeeded, and the 12 Node tests passed with loopback enabled. `reqspindle docs` exported the Quick Start with Linux/macOS coverage, the historical Windows boundary and M4 consultation instructions.

Remaining I6 checks include final frozen wheel/sdist parity, historical and current browser fixtures, source-link and assembly verification, browser resource/cancellation and large download measurements, and Calc text import.

## I6 Integrated review candidate

The executable and root configuration are pinned at `976aa4f6cede777dab817bd70757f549206d84d1`. Its distribution metadata is `0.4.0rc1` because the existing guide manifest admits release-candidate suffixes. The executable was built and installed from a fresh wheel on Codex Cloud Debian 13 Linux x86_64, Python 3.12.14 and Git 2.56.1, with Node 24.22.3 and Chromium 156.0.8078.79 for the portal. The run used two CPU quota equivalents and an 8 GiB cgroup memory limit. Validation of the project used an ordinary checkout at the pinned revision because ReqSpindle's released Git input boundary excludes linked worktrees.

| Distribution | SHA-256 |
| --- | --- |
| `reqspindle-0.4.0rc1-py3-none-any.whl` | `0ad9803ecf911a0270880b67c4952254305aa4a258a706c36d9c8c698d6471af` |
| `reqspindle-0.4.0rc1.tar.gz` | `c23da958d8294f4861a11b7d470de3a35e91668a4e9d59917a006e132beeebef` |

### Verification and coverage

- Ran the full approved Python campaign once at `a6ad7dc` with the installed wheel and the v0.3.1 reference interpreter. It collected 1,285 tests and returned 1,254 passed, 28 failed and three Windows-only skips. The failures were the sandbox loopback restriction, recovery expectations that retained M4 graph facts, the initial development-version spelling and old guide wording, and a Git auto-maintenance lock race in an inventory fixture. The loopback-enabled and corrected targeted run at `43abd15` returned 262 passed, one skipped and one remaining maintenance-race failure. The pinned rerun returned 94 passed, including the affected inventory, guide, offline schema and all M4 tests. The observed Windows-only skips were the two junction cases and one handle-sharing case. The pinned collection is 1,286, containing every node in the original 1,182-node inventory, 14 later inherited nodes and 90 M4 nodes. [Node delta](m4-candidate-evidence/pytest-node-delta.txt)
- RSP-TST-214–221, 228–229 and 232 exercise mixed collections, exact direct and descendant facts, execution invariance, context and override precedence, reference syntax and waiver usage. The installed clipped-coverage vector proved 1,002 detections, 1,000 selected records and two omissions. The proof retained the exact invisible waived identity and the final clipped error. Missing packaged artifact schema exited 2 with no stdout or local path disclosure.
- RSP-TST-222–225, 230–231, 234 and 241 exercise all eight selectors, complete and filtered populations, both matrices, exact format parity, zero rows, delivery failure, guarded titles and resource cases. Browser tests reached the final page at 101 rows and verified 101×51, 101×50 and 100×51 are unavailable in cross-matrix view while 100×50 renders all axes. On the candidate data, late cancellation removed stale results and a prior download URL was revoked on scope change. Calc 26.8.0.0.alpha0 imported 5,102 rows and 19 explicitly text columns with no formula cells and recovered the exact guarded values on CSV re-export. ODS serialization omitted U+0001 in the 51 repeated control-bearing title cells. [Calc observations](m4-candidate-evidence/calc.jsonl)
- RSP-TST-226–228, 233, 235 and 242 cover portal routes, coverage navigation, installed guides, source references and package compatibility. The pinned Chromium smoke observed all eight detail actions, keyboard navigation to approved covered requirements, two matrices in both formats with exact CLI bytes, filtered and empty outputs, a full 19-part assembly, committed-HEAD URL escaping, inert selector text and no outbound fetches. The earlier mounted root/prefix acceptance and explorer smoke passed, and the diagnostic-only generation passed on both mounts. The browser parser correction was verified with the assembled case and an 18 MiB canonical JSON string. Typecheck and bundle byte parity passed, and the final Node run passed 13 tests. An installed docs export and check passed. The installed French example validated and its traceability walkthrough ran. Wheel, sdist and installed bytes matched for 44 schema, guide and portal files. [Browser observations](m4-candidate-evidence/browser.jsonl)
- RSP-TST-229, 233 and 238–240 cover current producer and historical boundaries, eligibility, schema dispatch, complete policy-error validation, null recovery coverage and same-run policy results. Readback admitted historical proof v1 and current engineering, diagnostic-only and split-assembly proof v2 under manifest 0.1. Rehashed order, locator kind and slot mutations were refused. Occupied destinations stayed byte-identical. The full campaign retained the inherited CLI, read confinement, Markdown/image, limits, diagnostic clipping and output tests. [Stage observations](m4-candidate-evidence/stage.jsonl)
- RSP-TST-236/237 remain review and governance gates. RSP-TST-243 remains historical under the Windows platform amendment. RSP-TST-009/013/015 remain approved pending separate assertion-level successor adequacy, incoming-link review and owner retirement authorization.

### D11 identity reconciliation

Released v0.3.2 reconstructed 169/169 direct coverage at `df8e7c0` and 199/199 at the owner-amended, pre-implementation `2544ec1`. The latter retains the authorized departure of obsolete RSP-REQ-254 from the prior 200-ID approved set. The unfiltered candidate export and report retained 199/199, with precisely the 199 amended approved IDs, the same eligible test links for each, 123 approved tests, 503 artifact IDs, 1,490 typed edges and empty diagnostic identities. Compared with the original set, 30 requirements entered and zero left. Fifteen already-approved requirements gained eligible links. At closure the config moved from 0.1 to 0.2 with the new rule set to error for approved status. The other 15 policies, source selection and empty waiver declarations matched exactly. No individual waiver is present. [D11 identities and provenance](m4-candidate-evidence/d11-reconciliation.json)

### Resource observations and remaining gates

| Installed workload | Observed producer outcome |
| --- | --- |
| 5,000-node chain | Both formats exact, 12.5–14.0 s and 79.1 MiB peak reported by `wait4` |
| 500-node dense DAG, 124,750 edges | Both formats exact, 32.0–41.2 s and 406.4 MiB process high-water mark |
| 2,002-node near-budget DAG, 2,002,225 edges | JSON matched each descendant count at 88,834,364 authored bytes, 960.3 s and 1,739.2 MiB peak reported by `wait4`. The optional same-input CSV replay was stopped after both formats had passed on the smaller dense DAG |
| Exactly 100 MiB authored input | Both formats exact, 2.0–2.7 s and 138.1 MiB peak reported by `wait4` |
| 100×51, 5,100 links with long titles | 26,188,210 JSON bytes and 26,358,675 CSV bytes, 3.7–6.2 s and 44.6 MiB process high-water mark |
| Chromium 100×51 | 26,188,210-byte download matched CLI hash in 7.4 s. Peak sampled JS heap was 95.0 MiB. Maximum renderer RSS was 427 MiB before export, 581 MiB during export and 561 MiB when sampled after revocation |

Producer memory excludes the separate consumer read. Chromium renderer RSS includes browser work beyond Blob storage. The observed revocation and UI cleanup establish URL lifetime. Native Blob backing-store reclamation and a candidate replay of the design's 75.5 MB source-shard scan remain unmeasured. The real interrupted consumer received a 137-byte prefix, exited 2 and received one sanitized stderr line. A kernel-limited 32 KiB spool and a staged write routed to Linux `/dev/full` observed EFBIG and ENOSPC respectively. Both exited 2 with empty stdout and removed their private spool. Cloud denied mounting a disposable finite filesystem, so the end-to-end full-volume control remains open. Linux confinement passed its applicable regression. The unchanged historical macOS APFS native-write evidence remains applicable to that inherited code, and a native macOS M4 execution remains open. [Producer measurements](m4-candidate-evidence/producer-resources.jsonl)

Submit the pinned software and this evidence for independent implementation review with the open measurements and platform verification identified above. Human acceptance and any release, publication, merge or retirement decision remain separately controlled.
