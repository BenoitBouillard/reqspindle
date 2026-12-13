# Engineering consistency verification

**Disposition: READY_FOR_INDEPENDENT_REVIEW.** Independent review and explicit owner acceptance precede integration. A corrective product release is unwarranted for this reconciliation. The product runtime, schemas, portal code and policy defaults match integrated main. Bundle the guide revisions with a future authorized release.

## Revisions and merge

- Original common baseline: `3d2a7e8a0f8a93541a749e94901ce91d094b1952`.
- Reviewed working tip: `f7fdebc09399747d37a90757cf638485bef29d81`.
- Fetched and integrated main: `a683191e45ec4ff4c92a9fc6d36dd1ecd337afa4`.
- Two-parent merge and packaged/portal-tested tree: `05b52c265e26079929da0fa7e2931bd5f0e362a6`.
- Final engineering and test revision: `86c2d3bf63da48b483342ba500f00927d65f67d0`. The branch tip is the report-only commit containing this record. Resolve its SHA with `git log -1 --format=%H -- docs/reviews/consistency-final-verification.md`.

Git merged without unmerged files. In the two overlapping files, the roadmap kept the M3.2 acceptance and release information alongside the corrected lifecycle wording. The M3.2 requirements kept main's accepted text, allocation and status while retaining authorized mitigation links and the UC-003 → UC-018 redirects. The Git merge preserves both histories. No approved decisions required new arbitration during the merge.

## Approved decisions and traceability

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

## Historical and successor tests

| Historical definition | Current coverage and proposed disposition |
| --- | --- |
| TST-002 | The actual successor is **TST-203** in `tests/m32/test_empty.py`. The successor fixture retains the explicit project path, overlap deduplication, case and ignore controls, unmatched pattern, exclusion of outside malformed data, and exact logical source paths. It now expects a complete empty graph upon successful no-match discovery. Separate committed empty fixtures assert clean provenance, empty policies and waiver behavior. Keep TST-002 approved until human approval of TST-203 and explicit verification links to REQ-003 and REQ-011 or a separately approved continuation of those links. Then obsolete TST-002 in that same change with preserved discovery obligations and historical evidence. |
| TST-005 | Retain approved. The reused duplicate fixture asserts one DUPLICATE_ID with primary location and both related locations including the invalid sibling. TST-031/032 and the selection suite cover clipping and truthful counts outside count and byte budgets. |
| TST-009 | Retain approved with M1 examples and envelope pinned to the historical executable. TST-024/028 cover integrity-based graph gating, TST-028/031 exit behavior, TST-030/032 output 0.2. The current suites cover usage, duplicate and HEAD failures, ordinary success, warning-only behavior and complete graphs under blocking policy errors. Formal replacement should explicitly carry these concrete cases and existing REQ-001/008/009/010 links before retirement. |
| TST-011 | Retain approved. Reused installed regression fixtures cover syntax, symlinks, nested Git, POSIX FIFO and unreadable files. Native evidence disposition below. |
| TST-013 | TST-024 supersedes positive cycle acceptance. The current all-types regression checks eleven records, ten types, twelve edges, full incoming references and complete obsolete risk retention. The inert evidence/remote fixture checks the absence of outbound access. Propose a separate successor definition for the retained vocabulary, graph and inert-data obligations alongside TST-024. Keep TST-013 approved pending that definition and traceability approval. |
| TST-015 | TST-029/031/032 replace the marker and emitted-only counts with exact totals, selection and inclusive count/byte budgets. The current regression checks file, count and cumulative limits, configuration accounting and refusal of a limit override; the reused parser fixtures check depth. Propose an explicit current input-boundary definition with REQ-009/042 coverage, then retire TST-015 when that complete replacement is approved. |
| TST-028 | Retain approved for the full compliance/exit matrix. The historical NO_ARTIFACTS row applies to the M2 executable. For M3.2 use TST-203 for successful empty discovery and keep genuine integrity/fault cases in the current M2 adapter. The transition contract preserves historical identity and does not permit emitting it for successful discovery. |

Human approval scope is exactly **RSP-TST-200 through RSP-TST-213, inclusive**, including the procedure extensions referenced by the [M3.2 definitions](../../tests/acceptance/m3-2.yaml). All fourteen are draft. The accepted implementation and its verification support review of these definitions. Any new successor links, replacement definitions and historical obsolescence listed above also require explicit approval. This branch applies none of those lifecycle changes.

## Execution evidence

One Codex Cloud Linux x86_64 environment, Python 3.12.14, Git 2.56.1, pytest 9.2.0 and Chromium 156.0.8078.79. Commands below omit the temporary virtual environment prefix.

- `git ls-remote origin refs/heads/main refs/heads/work-engineering-consistency`, `git fetch --no-tags` with explicit refspecs, `git merge-base HEAD origin/main`, and `git merge --no-ff --no-commit origin/main` verified both tips and the common baseline and merged both histories. The sandboxed HTTPS attempt failed; managed network execution succeeded.
- `git archive HEAD`, `python -m build --outdir /tmp/reqspindle-build-dist /tmp/reqspindle-build-source`, and `python -m pip install --no-deps --force-reinstall <wheel>` produced and installed the verification wheel from its sdist. Editable install lacked generated schema resources and the initial non-isolated build lacked setuptools, so verification switched to the isolated package build. All five guide/example files matched bytes across source, sdist, wheel and import resources. Installed `reqspindle docs`, `docs --update` and `docs --check` verified export hashes, same-version stale-content replacement and read-only current-state checking.
- `reqspindle validate --project <ordinary clone> --format json` on all three trees supplied the graph and diagnostics. Temporary Python checks compared identity sets, effective policies, allocations, interfaces, test definitions and CD-07 edge additions. The managed workspace checkout itself returned GIT_INSPECTION_FAILED; the Git materializations returned complete reports. `git diff --check origin/main HEAD` passed.
- `python -m pytest -q -rs tests/m2/test_regression.py tests/m2/test_integrity.py tests/m2/test_evaluation.py tests/m2/test_output_semantics.py tests/m2/test_selection_acceptance.py tests/m32/test_empty.py tests/m32/test_onboarding.py tests/m32/test_onboarding_portal.py -k 'not test_evidence_and_remote_are_inert and not test_installed_v031_compatibility'` returned 167 passed, two Windows-only skips and two deselections. The added all-types and limit assertions were also run at the final engineering revision using `python -m pytest -q -rs tests/m2/test_regression.py -k 'all_types or limit_boundaries'` (two passes). The offline regression deselection was run separately with a loopback sentinel using `python -m pytest -q -rs tests/m2/test_regression.py::test_evidence_and_remote_are_inert` (one pass). The pinned v0.3.1 comparison was reused from I6.
- `reqspindle build --project /tmp/reqspindle-reconciled-git --output-dir /tmp/reqspindle-reconciled-git/_portal --allow-dirty --format json` returned exit 0, clean Git provenance, verified engineering generation and zero portal or engineering diagnostics. A sibling destination was refused first. Playwright served the generated output on loopback with external requests blocked and inspected the dashboard, approved UC-018 and draft TST-203 detail pages in Chromium with no page errors. The test-only commit and this report leave the collected artifact and rendering inputs identical, apart from Git revision provenance.

The [I6 full regression](../verification/m3-2-i6-results.md) and [closure reruns](../verification/m3-2-closure-results.md) apply jointly. Comparing the final engineering revision with accepted implementation `8376f45`, the runtime, schema, frontend, packaging code and native mechanism bytes are identical. Differences are release version metadata, guide text, engineering records and strengthened test assertions. Current packaging, onboarding, targeted tests and self-hosted portal checks cover the delta. The full suite, Node asset campaign, canonical receipts and native platform matrix were not repeated. The original Windows validate junction fixture passed in [M2 hosted evidence](m2-implementation-review-follow-up.md). M3.2 changed the shared Windows directory pin; its accepted Windows closure ran the real junction refusal through installed next-id and the native write fixtures. This supports reuse for the same confinement primitive, with the historical validate-specific result bounded to its own revision. The direct validate junction fixture was skipped here. POSIX FIFO and other applicable validate confinement checks ran in the current selection. Candidate IDs remain advisory and filesystem checks retain their observed-state limits.
