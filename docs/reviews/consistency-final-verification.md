# Engineering consistency verification

**Disposition: Accepted and validated for integration.** The project owner approved the final proposal at `2b56afa94a4279e5448eb2c709ea216f5b60c9d7`, including the documented evidence limitations. The [acceptance record](consistency-final-owner-acceptance.md) is in `765700aba0e9fc01249de091ace0b818d51e7838`. Atomic lifecycle commit `10f39d4e7c6a2f6d8db050385b84cf96ea6dbc22` approves TST-203 and makes TST-002 obsolete, retaining both complete definitions and their relationships. All fourteen M3.2 acceptance definitions are approved. [Historical record and successor](consistency-tst-002-approval.md)

## Final owner acceptance validation

Installed v0.3.2 ran `reqspindle validate --project <clean ordinary Git clone> --format json` on the atomic transition revision. It exited 0 with valid integrity, compliant policy outcome, complete evaluation and diagnostics, and 445 artifacts across 28 files. Errors, warnings, detected diagnostics, exported diagnostics, omitted diagnostics and waivers were all zero. The artifact identity set, incoming relationship index and effective policies match the reviewed baseline. TST-002 has no incoming artifact links. Comparison of normalized artifact records and the exact YAML diffs confirmed that the two authorized statuses are the only artifact changes. Requirements, policy defaults, acceptance criteria, executable tests and accepted runtime behavior match the reviewed baseline. `git diff --check` passed.

| Type | Approved | Draft | In review | Obsolete | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| Actor | 8 | 0 | 0 | 0 | 8 |
| Use case | 18 | 8 | 0 | 2 | 28 |
| Requirement | 169 | 44 | 0 | 0 | 213 |
| Component | 7 | 3 | 0 | 0 | 10 |
| Interface | 4 | 1 | 0 | 0 | 5 |
| Decision | 8 | 3 | 0 | 0 | 11 |
| Risk | 7 | 2 | 0 | 0 | 9 |
| Test case | 94 | 65 | 0 | 1 | 160 |
| Test execution | 0 | 0 | 0 | 0 | 0 |
| Release | 0 | 1 | 0 | 0 | 1 |
| **Total** | **315** | **127** | **0** | **3** | **445** |

Software verification evidence was reused under the approved execution policy because the changes are limited to lifecycle statuses and review records. Current direct Windows validate junction confinement remains unverified. Historical and separate Windows next-id and write evidence retains its original scope. The additional historical successors for TST-009, TST-013 and TST-015 remain deferred to the M4 requirements-to-test traceability review.

At the integration gate, fetched main matched the previously integrated revision `a683191e45ec4ff4c92a9fc6d36dd1ecd337afa4`. The owner authorized a non-fast-forward merge after validation, with the working branch retained. The acceptance has no corrective product release or official portal deployment. The updated bundled guides are scheduled for a future authorized release.

## Independent review and correction history

The correction report reached READY_FOR_SUCCESSOR_APPROVAL before final owner acceptance. The independent review of `679bb3f15e099a0665d94b4ede472d2b55165acc` concluded HUMAN_DECISION_REQUIRED. The [explicit owner approval](consistency-final-owner-approval.md) is in `81eb0debcb7f72aa384ae40aabc53cffa1a1d4a2`, followed by the status-only commit `19cea7572e59a544ab927d217697aa2993d0cb17`. The corrective and tested revision is `b45843dd1edf11c4b6c1b3ec03f945e52b22523a`.

## Final corrections and evidence

Exactly thirteen definitions, RSP-TST-200–202 and RSP-TST-204–213, moved from draft to approved. Their content, mandatory subcases and relationships are intact. Definition approval establishes neither execution success nor complete verification. The only other collected artifact difference is the proposed draft TST-203 revision. TST-002 and TST-005/009/011/013/015/028 retain their complete approved definitions.

Installed v0.3.2 ran `reqspindle validate --project <ordinary local clone> --format json` on the reviewed and corrected trees. Both exited 0 with valid integrity, 28 files, all 445 identical artifact IDs, zero errors and zero warnings. Both reports were compliant, without diagnostics, waivers or omissions. Comparison of normalized artifact records and of the approval and lifecycle commit trees confirmed the exact status-only changes and the preservation of every historical record. The corrected counts are 315 approved, 128 draft and two obsolete, with zero in review. `git diff --check` passed. Runtime, schemas, portal code and policy defaults are byte-identical to reviewed and accepted M3.2. The previously reconciled bundled guide text accompanies a future authorized release.

### TST-203 coverage

The [complete definition](../../tests/acceptance/m3-2.yaml) and [mandatory subcases](../verification/m3-2-subcases.md) cover REQ-003, REQ-011, REQ-203, REQ-204 and REQ-227.

| Obligation | Executable fixture and assertion |
| --- | --- |
| REQ-003 and REQ-011, inherited from TST-002 | `test_discovery_successor` invokes installed validate from the parent with explicit project selection and JSON. Overlap, unmatched includes, ignored untracked YAML, case mismatch and malformed out-of-scope YAML yield exactly the two expected records once. Source keys and logical forward-slash paths use exact spelling, and top-level source provenance matches full Git HEAD and clean or dirty state. With only eligible files removed, excluded files remain present and both dirty and committed runs return a complete empty graph without diagnostics. |
| REQ-203/204, successful collection and policy | `test_empty_graph_and_waiver_hygiene` checks committed zero- and nine-file inputs, zero graph populations, 15 policy rows with zero populations, zero diagnostics and compliant status. The absent-target waiver emits one warning, then a configured blocking policy error with exit 1 and valid integrity. The graph stays complete and empty. The nonempty legacy bundle yields its one expected declaration. |
| REQ-203/204, unavailable collection | `test_bad_input_is_not_empty` and `test_unborn_head_is_not_empty` cover malformed YAML, absent/scalar artifact sequences, empty/multiple Markdown records and unresolved HEAD with null graph. `tests/integration/test_local_input.py` supplies null-graph checks for unsafe includes, redirects, nested Git, POSIX FIFO and unreadable inputs. The native Windows validate junction obligation remains open as described below. |
| REQ-204/227, M3.2-19 compatibility | `test_installed_v031_compatibility` compares packaged and source schemas to the pinned v0.3.1 install, asserts that the only structural changes are the two minimum cardinalities, and checks version 0.2 reports. Both schemas accept nonempty and unavailable controls. The candidate schema accepts both complete empty reports and the pinned schema rejects their graph artifact cardinality. The old executable rejects the empty YAML bundles; strict Markdown handling is preserved. |

The historical zero-match failure in TST-002 applies through v0.3.1. Its approved successor TST-203 applies the M3.2 transition to current successful no-match discovery.

### Execution applicability

One Codex Cloud Linux x86_64 environment, Python 3.12.14, Git 2.56.1, pytest 9.2.0. Installed v0.3.2 from the correction branch and v0.3.1 from tag `v0.3.1` (commit `5d34895ddcc8baf87bba279481fd09f6034d6b5f`) in separate virtual environments. Set `RSP_BASELINE_PYTHON` to the reference interpreter.

- All 128 nodes selected from `tests/m32` ran or were explicitly skipped. **126 passed and two skipped** (Windows next-id junction and Windows write sharing), including the nine empty/compatibility nodes and the strengthened creation fault oracle. The initial command was `python -m pytest -q -rs tests/m32 tests/integration/test_local_input.py`. In addition to the M3.2 results, it reported 24 failures and one skip from directly invoking the archived M1 module against the current executable. The archived module expects the M1 report 0.1 and legacy APIs. Current evidence uses the repository's existing M2 adapter.
- `python -m pytest -q -rs tests/m2/test_regression.py -k 'unsafe_includes or refuse_symlinks or windows_junction or fifo or nested_git_root or unreadable or duplicates_aggregate or all_types or limit_boundaries'` returned **17 passed, one skipped, 56 deselected**. The skip was direct Windows validate junction confinement. No failures remained in the applicable selection.

- **TST-202 and TST-210.** The strengthened creation fault oracle checks full logical paths and ordered created, failed and remaining lists at every init and standalone export creation boundary. This covers 14 init paths and four guide export paths, with both a competing create and injected partial write at each. The failed path starts the remaining list. The test also checks the recovery message, exact partial-write identification and competing bytes. These injected cases establish outcomes for the exercised boundaries and observed faults. They do not establish atomicity, rollback, protection against unobserved interference or exhaustive native interruption coverage. The earlier macOS/Windows records remain tied to their tested revisions and earlier assertions. See [I4 results](../verification/m3-2-i4-results.md) and [M3.2 closure](../verification/m3-2-closure-results.md).
- **TST-011.** The Linux run applies to direct validate confinement on that host. Direct Windows validate junction refusal remains required and was skipped here. The M2 pass applies to its historical executable. M3.2 changed the shared Windows directory pin; Windows next-id and native write results are evidence for their respective commands and cannot satisfy the direct validate case. Current native validate verification is incomplete.
- **TST-005 and TST-028.** Duplicate diagnostics retain both locations, including the invalid sibling. Current budget and selection fixtures govern clipping and truthful counts. TST-028 remains approved; its historical NO_ARTIFACTS row applies to M2, and TST-203 covers successful empty discovery under M3.2. Genuine integrity and operational fault cases remain applicable.
- **TST-009/013/015.** Preserve the limitations in the historical table below. The additional successor definitions and traceability review are deferred to M4. Current executable regression evidence remains applicable only to its exercised obligations.

Earlier I6 and closure results apply to unchanged runtime, frontend, schemas and publication contracts, with revision and native limitations above. The full regression, Node/browser campaigns, manual checks and native runs were reused where applicable under the verification policy. The final correction run focused on the M3.2 Python tests and direct validate input fixtures. No corrective product release is planned.

## Revisions and merge before independent review

- Original common baseline: `3d2a7e8a0f8a93541a749e94901ce91d094b1952`.
- Reviewed working tip: `f7fdebc09399747d37a90757cf638485bef29d81`.
- Fetched and integrated main: `a683191e45ec4ff4c92a9fc6d36dd1ecd337afa4`.
- Two-parent merge and packaged/portal-tested tree: `05b52c265e26079929da0fa7e2931bd5f0e362a6`.
- Final engineering and test revision: `86c2d3bf63da48b483342ba500f00927d65f67d0`. The branch tip is the report-only commit containing this record. Resolve its SHA with `git log -1 --format=%H -- docs/reviews/consistency-final-verification.md`.

Git merged without unmerged files. In the two overlapping files, the roadmap kept the M3.2 acceptance and release information alongside the corrected lifecycle wording. The M3.2 requirements kept main's accepted text, allocation and status while retaining authorized mitigation links and the UC-003 → UC-018 redirects. The Git merge preserves both histories. No approved decisions required new arbitration during the merge.

## Pre-review decisions and traceability snapshot

| Decision | Verified disposition |
| --- | --- |
| CD-01 and CD-02 | UC-001/002/007/011 approved, with the approved CI validation and automation descriptions. UC-003/004 remain complete obsolete records. UC-018/019 carry the consolidated goals and redirected edges. UC-021 remains the separate publication scenario. Active requirement addresses edges reach current use cases, including redirects from draft requirements. |
| CD-03 | TST-001–018 approved as historical definitions. Comparison with main found status-only changes and identical verifies links. See applicability below. |
| CD-04 | All eight actors approved. ACT-006 and ACT-007 use the owner-approved role boundaries. A reviewer needs explicit authority and an agent cannot independently confer approval. |
| CD-05 | CMP-001–004/007/008/010 and IFC-001–003/005 approved. Collection owns provenance and input limits, evaluation owns engineering facts, restitution owns bounded serialization, and portal consumers preserve authoritative data. IFC-001 distinguishes available empty graphs from unavailable graphs. Requirements retain allocations and interfaces retain connects edges. CMP-005/006/009 and IFC-004 remain draft. |
| CD-06 | AGENTS, conventions and verification policy carry the six principles. The guides cover attributable approvals and deferred scope, semantic review, successor discipline, evidence applicability and stable diagnostic comparisons. README, roadmap and architecture distinguish historical milestones from active contracts. M3.2 contract headers point to owner acceptance. Guide export, fingerprint, update rules and version metadata stay as shipped. |
| CD-07 | RSK-001/003–005/007–009 approved with revised definitions for 001/003/005/007. RSK-002/006 stay draft. All existing links and severities are preserved; exactly 34 approved links were added. |

Mitigation review found specific contributions in each group. RSK-001 gains collision detection and bounded, explicitly advisory candidate selection. RSK-003 gains confined reads/writes, inert validation and constrained Markdown and raster rendering. RSK-004 gains repeatable reports and portal bytes. RSK-005 gains scope limits, proportionate verification and explicit transition boundaries. RSK-007 gains safe generation, init conflict and partial-result handling, and conservative managed-file updates. RSK-008 gains exact eligibility, transport and failure gates, CI integration, and separate disclosure authority. RSK-009 gains exact populations, completeness and omission accounting, faithful portal projections, and distinct complete-empty and unavailable results. These links record contributions; mitigation effectiveness and residual risk acceptance require separate evidence and decisions.

All 445 identities from main are preserved. Every approved requirement addresses an approved use case, has approved allocations and has at least one linked test definition. REQ-200–227 have draft test definitions only. CMP-005 covers deferred evidence assessment, CMP-006 future repository/baseline resolution, and CMP-009/IFC-004 future personal workspace. The remaining draft requirements comprise REQ-024–040 and 066/099–104/109–110/114/116/120/123/129/135–147. Draft use cases are UC-005/006/008–010/022–024. The 65 deferred M3 test definitions remain as inventoried in the [M3.2 regression record](../verification/m3-2-regression.md). ADR-003/004/010 and REL-001 also remain draft.

| Type | Approved | Draft | Obsolete |
| --- | ---: | ---: | ---: |
| Actor | 8 | 0 | 0 |
| Use case | 18 | 8 | 2 |
| Requirement | 169 | 44 | 0 |
| Component | 7 | 3 | 0 |
| Interface | 4 | 1 | 0 |
| Decision | 8 | 3 | 0 |
| Risk | 7 | 2 | 0 |
| Test case | 81 | 79 | 0 |
| Test execution | 0 | 0 | 0 |
| Release | 0 | 1 | 0 |
| **Total** | **302** | **141** | **2** |

All in-review counts are zero. Installed v0.3.2 validated the original baseline (431 artifacts, 27 files), main and the reconciled baseline (445 artifacts, 28 files each). All exited 0 with valid integrity. Comparing canonical JSON keys of the diagnostic identity objects, including rule, artifact and typed target, original and main had identical sets. All 81 resolved: UC-001 27, UC-002 11, UC-003 9, UC-004 6, UC-007 14, UC-011 14. The final set has zero retained or new identities, zero errors, warnings, omissions or waivers, and unchanged effective policies. Root configuration, schemas and releases are byte-identical to main.

## Pre-review historical applicability analysis

| Historical definition | Current coverage and proposed disposition |
| --- | --- |
| TST-002 | The actual successor is **TST-203** in `tests/m32/test_empty.py`. The successor fixture retains the explicit project path, overlap deduplication, case and ignore controls, unmatched pattern, exclusion of outside malformed data, and exact logical source paths. It now expects a complete empty graph upon successful no-match discovery. Separate committed empty fixtures assert clean provenance, empty policies and waiver behavior. Keep TST-002 approved until human approval of TST-203 and explicit verification links to REQ-003 and REQ-011 or a separately approved continuation of those links. Then obsolete TST-002 in that same change with preserved discovery obligations and historical evidence. |
| TST-005 | Retain approved. The reused duplicate fixture asserts one DUPLICATE_ID with primary location and both related locations including the invalid sibling. TST-031/032 and the selection suite cover clipping and truthful counts outside count and byte budgets. |
| TST-009 | Retain approved with M1 examples and envelope pinned to the historical executable. TST-024/028 cover integrity-based graph gating, TST-028/031 exit behavior, TST-030/032 output 0.2. The current suites cover usage, duplicate and HEAD failures, ordinary success, warning-only behavior and complete graphs under blocking policy errors. Formal replacement should explicitly carry these concrete cases and existing REQ-001/008/009/010 links before retirement. |
| TST-011 | Retain approved. Reused installed regression fixtures cover syntax, symlinks, nested Git, POSIX FIFO and unreadable files. Native evidence disposition below. |
| TST-013 | TST-024 supersedes positive cycle acceptance. The current all-types regression checks eleven records, ten types, twelve edges, full incoming references and complete obsolete risk retention. The inert evidence/remote fixture checks the absence of outbound access. Propose a separate successor definition for the retained vocabulary, graph and inert-data obligations alongside TST-024. Keep TST-013 approved pending that definition and traceability approval. |
| TST-015 | TST-029/031/032 replace the marker and emitted-only counts with exact totals, selection and inclusive count/byte budgets. The current regression checks file, count and cumulative limits, configuration accounting and refusal of a limit override; the reused parser fixtures check depth. Propose an explicit current input-boundary definition with REQ-009/042 coverage, then retire TST-015 when that complete replacement is approved. |
| TST-028 | Retain approved for the full compliance/exit matrix. The historical NO_ARTIFACTS row applies to the M2 executable. For M3.2 use TST-203 for successful empty discovery and keep genuine integrity/fault cases in the current M2 adapter. The transition contract preserves historical identity and does not permit emitting it for successful discovery. |

## Pre-review execution evidence

One Codex Cloud Linux x86_64 environment, Python 3.12.14, Git 2.56.1, pytest 9.2.0 and Chromium 156.0.8078.79. Commands below omit the temporary virtual environment prefix.

- `git ls-remote origin refs/heads/main refs/heads/work-engineering-consistency`, `git fetch --no-tags` with explicit refspecs, `git merge-base HEAD origin/main`, and `git merge --no-ff --no-commit origin/main` verified both tips and the common baseline and merged both histories. The sandboxed HTTPS attempt failed; managed network execution succeeded.
- `git archive HEAD`, `python -m build --outdir /tmp/reqspindle-build-dist /tmp/reqspindle-build-source`, and `python -m pip install --no-deps --force-reinstall <wheel>` produced and installed the verification wheel from its sdist. Editable install lacked generated schema resources and the initial non-isolated build lacked setuptools, so verification switched to the isolated package build. All five guide/example files matched bytes across source, sdist, wheel and import resources. Installed `reqspindle docs`, `docs --update` and `docs --check` verified export hashes, same-version stale-content replacement and read-only current-state checking.
- `reqspindle validate --project <ordinary clone> --format json` on all three trees supplied the graph and diagnostics. Temporary Python checks compared identity sets, effective policies, allocations, interfaces, test definitions and CD-07 edge additions. The managed workspace checkout itself returned GIT_INSPECTION_FAILED; the Git materializations returned complete reports. `git diff --check origin/main HEAD` passed.
- `python -m pytest -q -rs tests/m2/test_regression.py tests/m2/test_integrity.py tests/m2/test_evaluation.py tests/m2/test_output_semantics.py tests/m2/test_selection_acceptance.py tests/m32/test_empty.py tests/m32/test_onboarding.py tests/m32/test_onboarding_portal.py -k 'not test_evidence_and_remote_are_inert and not test_installed_v031_compatibility'` returned 167 passed, two Windows-only skips and two deselections. The added all-types and limit assertions were also run at the final engineering revision using `python -m pytest -q -rs tests/m2/test_regression.py -k 'all_types or limit_boundaries'` (two passes). The offline regression deselection was run separately with a loopback sentinel using `python -m pytest -q -rs tests/m2/test_regression.py::test_evidence_and_remote_are_inert` (one pass). The pinned v0.3.1 comparison was reused from I6.
- `reqspindle build --project /tmp/reqspindle-reconciled-git --output-dir /tmp/reqspindle-reconciled-git/_portal --allow-dirty --format json` returned exit 0, clean Git provenance, verified engineering generation and zero portal or engineering diagnostics. A sibling destination was refused first. Playwright served the generated output on loopback with external requests blocked and inspected the dashboard, approved UC-018 and draft TST-203 detail pages in Chromium with no page errors. The test-only commit and this report leave the collected artifact and rendering inputs identical, apart from Git revision provenance.

The [I6 full regression](../verification/m3-2-i6-results.md) and [closure reruns](../verification/m3-2-closure-results.md) apply jointly. Comparing the final engineering revision with accepted implementation `8376f45`, the runtime, schema, frontend, packaging code and native mechanism bytes are identical. Differences are release version metadata, guide text, engineering records and strengthened test assertions. Current packaging, onboarding, targeted tests and self-hosted portal checks cover the delta. The full suite, Node asset campaign, canonical receipts and native platform matrix were not repeated. The original Windows validate junction fixture passed in [M2 hosted evidence](m2-implementation-review-follow-up.md). M3.2 changed the shared Windows directory pin; its accepted Windows closure ran the real junction refusal through installed next-id and the native write fixtures. The results apply to those commands. The historical validate-specific result remains bounded to its own revision. The direct validate junction fixture was skipped here. POSIX FIFO and other applicable validate confinement checks ran in the current selection. Candidate IDs remain advisory and filesystem checks retain their observed-state limits.
