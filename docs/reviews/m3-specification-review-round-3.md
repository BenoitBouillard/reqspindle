# ReqSpindle — M3 Third Independent Specification Review

## 1. Executive conclusion

**Hold formal specification approval.** The exact revised specification passed the released M2 validator, and this review closes five of the twelve previous specification blockers, including the Critical authored-content disclosure conflict. Seven Major specification blockers remain. Both original Critical findings are now resolved at specification level.

The key residual issues are unsafe replacement when two unrelated projects have the same legacy logical key, unresolved graph-collapse semantics for shared branch occurrences, incomplete deletion and reference rules for retained disclosure records, an underspecified diagnostic-comparison input, mandatory disclosure beyond what D53 establishes, and a release rebuild rule that can change the provenance classification embedded in the payload. The remaining verification blocker concerns concrete missing or invalid acceptance oracles despite the otherwise improved trace.

**Dispositions:** 19 of 27 existing findings resolved, eight partially resolved, none not resolved, regressed, or not assessable. Seven partial findings are Major blockers. The eighth is a Minor, nonblocking verification-method issue. No new specification findings are filed because the current defects fall within the existing findings. These are review dispositions. The repository resolution tracker remains untouched.

## 2. Reviewed baseline, scope and limitations

Repository [BenoitBouillard/reqspindle](https://github.com/BenoitBouillard/reqspindle). The remote branch `spec/m3` matched the requested commit. The reviewed tree was clean before validation and after review. Clone, probes, evidence and this report are outside the reviewed repository.

| Baseline | Commit | Tree |
| --- | --- | --- |
| Revised `spec/m3`, exact subject | `8d2af07a3a29fe8d02dbd91cdfebcbdb84d79334` | `3ef774586f320b64a877dabb91497dd4684d0705` |
| Second reviewed specification | `591f3761ec517b5bc0aff52cb609ad559a0a5e75` | `dcceff7fa2934b753d713ec3938edefd039e7bca` |
| First reviewed specification | `08950fbff7d5b6d9ef0e414fc5f161357aa9132e` | `b9974bef72caee333efdd9d1becdb7210bf5370d` |
| Released `v0.2.0` | `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` | `20130531896c00fc6a56fb0d85d5b87fa0fa315e` |

Verified the M2 annotated tag object `e29ac480eff7893b9b030b57395f0d87419b67ec`, its peeled commit, and the historical M1 tag peeled to `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`. Confirmed ancestry in order M2 → first review → second review → revised SHA via `git merge-base --is-ancestor`. Read `AGENTS.md` before assessing the candidate. Inspected both complete prior reports and used the repository tracker to find proposed corrections A–F. [First review](m3-specification-review-round-1.md) · [Second review](m3-specification-review-round-2.md)

Reviewed the existing engineering catalogues, all 53 decision summaries, the corrected build/portal/workspace contracts, the historical M1/M2 compatibility boundary and all 46 new refinements and cases. Reassessed the prior 12 blockers individually, checked the 14 prior resolutions against the revised contracts and examined SR-024. The original owner conversations were unavailable, so scope comparisons use the recorded decisions. Numeric gate values, executable fixtures, browser results and M3 runtime evidence remain future work. This review tested released software only, on Linux.

## 3. Released validation and historical protection

Reused the isolated approved-source wheels and their two environments after checking installed version and both source SHAs and wheel digests. Linux x86-64 kernel 6.18.64, Git 2.56.1, CPython 3.12.14, pytest 9.2.0, PyYAML 6.0.4, jsonschema 4.26.0, referencing 0.37.0. M2 tool 0.2.0 wheel SHA-256 `86a4383656e7524b6809f2f5f553f07f55095c725f4ad893f03a47e8ea767639`. M1 tool 0.1.0 wheel SHA-256 `9e644d9074d0e10fd67b2cb423ac92ad99315107d96451ac08cc0cbf7a3058b0`. These wheels were built from the released source revisions in the first review and used unchanged here.

For commands below, `$M2` abbreviates `/workspace/scratch/m3-review/venv/bin/reqspindle`. The current evidence directory is `/workspace/scratch/m3-review-3/evidence`. JSON was redirected to that directory.

| Command/check | Observed outcome |
| --- | --- |
| `git -C /workspace/reqspindle ls-remote origin refs/heads/spec/m3 refs/tags/v0.2.0 'refs/tags/v0.2.0^{}' 'refs/tags/v0.1.0^{}'` | 0. Advertised references matched. |
| `git clone --quiet --no-local --branch spec/m3 https://github.com/BenoitBouillard/reqspindle.git /workspace/scratch/m3-review-3/spec`, followed by `git rev-parse HEAD HEAD^{tree}`, ancestry checks and `git status --porcelain` | 0. Exact clean tree. |
| `$M2 validate --project PATH --format json` for `../m3-review/m2`, `../m3-review-2/spec`, and `spec` | 0 for each. Full report 0.2 at each exact revision. |
| Repeat `$M2 validate --project spec --format json`; `cmp evidence/revised-validation.json evidence/revised-repeat.json` | 0 for both. Equal SHA-256 `031d5e10a707ac935819a8e4578c3794a15de3d75eb958f94d435dfeaefcfed3`. |
| `$M2 policies --project PATH --format json` for released and revised trees; compare files | 0. Both policies 0.1 results identical, 15 effective rows, no waivers. |
| `$M2 rules --format json` | 0. Rules 0.1, 43 installed entries. |
| `/workspace/scratch/m3-review/venv/bin/python evidence/audit.py` | 0 after correcting the review script's assumptions about five modified draft records and where the criterion ID is stored in each test. Artifact/report schemas, identities, typed edges, exact reverse joins, decomposition DAG and refinement trace audited. |
| `/workspace/scratch/m3-review/venv/bin/python evidence/contract-checks.py` | 0 after recording the nonclassical filter algebra rather than asserting De Morgan equivalence. Eight released configuration probes, released field schema controls and specification algebra checks. |
| M2 from released clone, `PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python -m pytest -q -p no:cacheprovider --junitxml=/workspace/scratch/m3-review-3/evidence/m2-regressions.xml` | 0. **990 passed, 1 skipped**, 21.09 s. |
| M1 from released clone, equivalent command with `../venv-m1/bin/python` and `m1-regressions.xml` | 1. **78 passed, 1 failed, 1 skipped**, 10.05 s. |
| Full M1 rerun with the same arguments apart from `m1-rerun.xml` | 0. **79 passed, 1 skipped**, 7.66 s. |

The skips were both Windows-only junction checks. The first M1 failure was `test_deterministic_reports`. Its source fixture returned success/0, and the copied fixture contained an extra `.git/objects/maintenance.lock` and returned `GIT_INSPECTION_FAILED`/2. Released M1 deliberately rejects copied Git lock files (`src/reqspindle/git_source.py:73–88` at v0.1.0). I copied the failing fixture to a third disposable path excluding only that lock. The unchanged historical executable returned 0 and byte-matched the source fixture. This explains the retained counterexample independently of the successful rerun. It does not show a regression from the candidate documentation.

| Observed report fact | Released M2 | Second revision | Revised |
| --- | ---: | ---: | ---: |
| Collected files | 16 | 23 | **23** |
| Unique artifacts | 141 | 247 | **339** |
| Resolved typed relationships | 349 | 571 | **797** |
| Detected / selected / omitted diagnostics | 57 / 57 / 0 | 57 / 57 / 0 | **57 / 57 / 0** |
| Errors / warnings / infos / waived | 0 / 57 / 0 / 0 | 0 / 57 / 0 / 0 | **0 / 57 / 0 / 0** |
| Integrity / policy compliance | valid / non_compliant | valid / non_compliant | valid / non_compliant |
| Evaluation / restitution completeness | true / true | true / true | true / true |
| Validation status / exit | success / 0 | success / 0 | success / 0 |

All 57 selected diagnostics were exactly equal, including identity, detail flags, locations and counts, across the three reports. All are `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`. No new warning, integrity error or waiver. Engineering validation success remains independent of compliance classification.

**Independent trace counts.** The corrections after the second review comprise 22 commits and 18 changed documentation/acceptance paths. The net 92 new artifacts are exactly REQ-104–149 and TST-076–121. Five earlier draft requirements changed (079/080/089/102/103); the earlier 42 cases were preserved. All 93 M3 requirements and all 88 M3 cases are draft. There are 81 automated and seven manual M3 cases, 98 addresses edges, 170 allocated_to edges and 101 verifies edges. Each new requirement has the exact single old M3 parent and direction specified by its row, with the exact UC/CMP links, one corresponding typed test and identical index/YAML fixture/result prose. The 94 existing criterion IDs plus 46 new IDs are unique. Approved D01–D51 entries are the verbatim prefix of the revised register. D52 and D53 were appended. These checks do not prove that the typed UC/CMP allocation is semantically correct or the test result is attainable.

**Historical protection.** The diff from the release contains 32 documentation and acceptance-definition paths. No runtime, released schemas, operational CI, package inputs, released config or historical acceptance/verification/release records changed. Normalized comparison showed no modified approved record. M1/M2 artifact/schema/exit semantics, limits and warning-only noncompliance are preserved by the candidate tree. Future M3 remains bound to released behavior. No candidate runtime exists to certify its compatibility.

[Revised validation](m3-review-evidence/round-3/revised-validation.json) · [Second baseline validation](m3-review-evidence/round-3/second-validation.json) · [Released M2 validation](m3-review-evidence/round-3/m2-validation.json) · [Rules](m3-review-evidence/round-3/rules.json) · [Policies](m3-review-evidence/round-3/revised-policies.json) · [Audit](m3-review-evidence/round-3/audit.py) · [Audit results](m3-review-evidence/round-3/audit-results.txt) · [Contract probes](m3-review-evidence/round-3/contract-checks.txt) · [M2 JUnit](m3-review-evidence/round-3/m2-regressions.xml) · [M1 first JUnit](m3-review-evidence/round-3/m1-regressions.xml) · [M1 rerun JUnit](m3-review-evidence/round-3/m1-rerun.xml) · [M1 lock-excluded control](m3-review-evidence/round-3/m1-without-copied-lock.json) · [M2 dependencies](m3-review-evidence/round-3/pip-freeze-m2.txt) · [M1 dependencies](m3-review-evidence/round-3/pip-freeze-m1.txt)

## 4. Disposition matrix for all 27 existing findings

SR denotes M3-SR. SR2 denotes M3-SR2. Architecture filenames below are under `docs/architecture/` unless another directory is shown. Verification references are to the candidate.

| Finding / severity | Third-review disposition | Evidence and consequence | Blocks |
| --- | --- | --- | --- |
| SR-001 Major — ownership | RESOLVED | `m3-normalized-input.md:7–15`, `components.yaml:52–114`, ADR-009:21. Internal input, restitution, generator, browser and workspace remain separate. Allocation gaps in individual new cases are grouped under SR-002. | No |
| SR-002 Major — obligation-level verification | PARTIALLY_RESOLVED | `docs/verification/m3-second-correction-criteria.md:7–52`. Trace is mechanically complete, but some oracles are unattainable or fail to measure named obligations. R2-45's exact self-hosting input has zero execution records. See §§5 and 7. | **Yes** |
| SR-003 Major — configuration compatibility | RESOLVED | `m3-configuration.md:5–24,73–81`, R2-01–03. 0.1/0.2 remain accepted with legacy shape; 0.3 explicitly extends M3; common safety and portal-only semantic checks separated. | No |
| SR-004 Major — single-run handoff | RESOLVED | `m3-normalized-input.md:15–46,52–58`. Qualification, bounded released diagnostics and evaluator-owned usage preserved; no second evaluator. SR-020 needs a narrow scope-evidence refinement, not a second run. | No |
| SR-005 Major — build outcomes | RESOLVED | `m3-configuration.md:24`, `m3-build.md:11–34,52–74`, R2-01–05. D52 normal independent rejection route and unconditional terminal-failure denial are coherent. | No |
| SR-006 Major — diagnostic completeness | RESOLVED | `m3-status.md:25–49,57`, `m3-normalized-input.md:46,56`, R2-08/20. Successful projections preserve the released selected population, including detail-incomplete records. | No |
| SR-007 Critical — disclosure | RESOLVED | `docs/requirements/m3.yaml:146,247,480,491`, `m3-rendering.md:3`, `m3-output-publication.md:36`, R2-09/10. Authored fidelity and incidental exclusions now agree. | No |
| SR-008 Major — rendering/resources | RESOLVED | `m3-rendering.md:7–11`, `m3-normalized-input.md:42`, R2-11/12. Exact approved inert-image bytes after bounded checking, unavailable-origin behavior and fixed URI authority are explicit. | No |
| SR-009 Major — static consultation | RESOLVED | `m3-consultation.md:5–11,38–42`, `m3-status.md:45–49`, UI-01, R2-14/22/23. Diagnostic-only retains static explorers without an invented catalogue. | No |
| SR-010 Major — artifact routes | RESOLVED | `m3-consultation.md:9`, UI-02. ID digest, fixed fragments and collision failure unchanged. | No |
| SR-011 Major — hosting consistency | RESOLVED | `m3-consultation.md:9–11`, `m3-output-publication.md:26`, UI-03/DET-03. Late resource compatibility and static cache boundaries retained. | No |
| SR-012 Major — ownership/recovery | PARTIALLY_RESOLVED | `m3-output-publication.md:7–11`, R2-06/07. UUID and recovery path improved. Equal legacy name/source key still permits an unrelated managed tree replacement. | **Yes** |
| SR-013 Major — filters/graph | PARTIALLY_RESOLVED | `m3-consultation.md:15–42`, R2-18–27. State algebra is deterministic. A shared node's same outward edge has one branch key per root, incompatible with independent hierarchy occurrences. | **Yes** |
| SR-014 Major — accessibility/performance | RESOLVED | `docs/verification/m3-quality.md:5–35`, `m3-open-questions.md:17`, QA-01–07. Plan approval gates remain measurable and unchanged. | No |
| SR-015 Major — deterministic identities | RESOLVED | `m3-output-publication.md:22–26,30`, DET-01–03 and CT-06. Acyclic scope retained. Resource classification replay issue belongs to SR2-002. | No |
| SR-016 Major — publication trust | RESOLVED | `m3-build.md:68–74`, `m3-output-publication.md:32–36`, CI-01–03. Exact payload binding, stale-job prevention and exit/schema checks remain required. | No |
| SR-017 Critical — browser trust | RESOLVED | `m3-workspace-identity.md:5–7`, `m3-build.md:31`, R2-01/32, WS-01/02. D52 cannot invent association. Origin warning and explicit activation still govern stored access. | No |
| SR-018 Major — bounds/persistence | RESOLVED | `docs/verification/m3-quality.md:17–35`, `m3-workspace-identity.md:27–31`. All entities remain subject to hard pre-mutation protection and atomic commit. | No |
| SR-019 Major — identity/deletion/merge | PARTIALLY_RESOLVED | `m3-workspace-identity.md:13–31`, R2-34–36/41. Most replay controls are explicit. Deleting an original has no specified effect on locally retained projections that still contain its text. | **Yes** |
| SR-020 Major — target comparability | PARTIALLY_RESOLVED | `m3-context-feedback.md:25–44`, `m3-normalized-input.md:17–34`, R2-38–40. Missing-before-fingerprint and schema-valid field tests fixed. No exact scope-evidence source for certain diagnostic cases. | **Yes** |
| SR-021 Major — selective disclosure/correlation | PARTIALLY_RESOLVED | `m3-context-feedback.md:63–73`, D53:509, R2-41–43. Separate projection type and correlation work. Blanket mandatory fingerprints/generation metadata and all optional fields are broader than demonstrated correlation needs. | **Yes** |
| SR-022 Major — approval/evidence | RESOLVED | `docs/verification/strategy.md:29–45`, `m3-traceability.md:78`, R2-46. Exact revisions, review gates and no promotion of missing evidence retained. | No |
| SR-023 Minor — milestone scope/risk ownership | RESOLVED | `architecture.md:8–19`, `docs/planning/roadmap.md:9–14`, BASE-01 and R2-45. No new authoritative assessment or future milestone moved. | No |
| SR-024 Minor — editorial/method separation | PARTIALLY_RESOLVED | `m3-output-publication.md:51`, `docs/verification/m3-quality.md:27`, `m3-acceptance-matrix.md:66–67,136`, R2-46. Umbrella safeguard exists; mixed CI-03/QA-01 rows remain. | No |
| SR-025 Observation — historical fixture | RESOLVED | Released and revised reports exact for all 57 warnings, BASE-07/ST-A01. M1 intermittent Git lock evidence is a separate historical environment observation. | No |
| SR2-001 Major — durable groups/receipts | RESOLVED | `m3-workspace-identity.md:13,19,25–31`, R2-37. Closed record now holds distinct groups, receipts and projections; package membership survives deduplication and restore. | No |
| SR2-002 Major — release-resource provenance | PARTIALLY_RESOLVED | `m3-output-publication.md:26,30–36`, R2-13. Exact resource inputs bound. Authorizing an unknown resource as supplemental can change a hashed classification, contradicting same-payload reproduction unless rebaseline is explicit. | **Yes** |

The 14 previously resolved findings remain resolved. Their non-regression evidence is shown individually above. None is reopened for a numerical, implementation or future-evidence gap.

## 5. Detailed reassessment of the 12 previous blockers

### SR-005 — D52 configuration and build terminal outcomes

CFG-02 now defines a trusted common envelope: confined read, bounded strict YAML, supported version, known root keys, valid project string, array-shaped sources and, for 0.3, a portal mapping. Contents of sources/policies/waivers undergo separate released-compatible resolution. Valid portal settings plus a normal engineering rejection may generate a diagnostic-only tree. Invalid common content, bad portal options and operational load/evaluation/restitution failure stop their dependent stages. Portal rejection precedes engineering resolution and yields `not_run`, while a released configuration rejection retains invalid/1. This is compatible with D52 and with D42's extension.

The control experiment used actual released M2 against the 0.2 engineering form with an unknown policy. It returned `CONFIG_INVALID` and the required null project/settings/waivers/graph, `sources=[]`, `not_evaluated` integrity/compliance and false evaluation completeness. Additional normal invalid controls returned `YAML_INVALID` for malformed/duplicate YAML, `CONFIG_VERSION_UNSUPPORTED` for 0.4, `CONFIG_INVALID` for missing project/scalar sources/legacy portal section, and `CONFIG_MISSING` for absent config. The probe did not run a 0.3 M3 build. Released 0.2 dispatch and the draft 0.3 adapter explain why the same engineering rejection fields should be retained. Use released `diagnostic_counts`, `diagnostics_complete`, the released record detail fields, and derived wrapper `graph_available=false`. Distinguish run established and no run. The independent valid portal UUID does not fill the M2 project or sources fields.

No Git discovery or packaging of source media is allowed on the independent-rejection path. Destination inspection/authorization and prior recovery remain required before new staging. Unknown cleanliness denies a required-clean gate, even for an otherwise valid `diagnostic_allowed` build. R2-01's `allow dirty` setting exercises the positive case. Add the paired required-clean negative to the combined BLD-A04 fixture grid. BLD-04 independently adds `BUILD_FAILURE` after cleanup/result-construction failure, retains verified new bytes when known, and refuses release. Delivery failure cannot establish a trusted decision even when bytes remain on disk. A recovered envelope cannot repair a partially delivered JSON stream. Minor wire wording should distinguish the wrapper `restitution` from the exact `diagnostic_counts` nesting in §BLD-03. This does not leave a functional build-state blocker. See `m3-build.md:11–34,52–74` and R2-01–05.

### SR-006 and SR-007 — Complete diagnostics and D40

For a successful projection `visible=exported`, additional whole-record omissions are zero, and no existing field of an M2-selected released diagnostic is removed. `detected=exported+omitted`; neither an M2-clipped record nor related explanatory detail loss is repaired by re-evaluation. Per-record `details_complete` and related counts describe the selected representation and remain independent of exact whole-record counts. Logical locations, standard messages, structured fields and authored waiver rationale are in scope. Incidental private ledger, raw subprocess/environment data and private host/source fields outside the report are outside the projected representation. Contradictory or unsafe handoffs fail generation. Scoped filters treat uncertain absence as uncertain. R2-08/20, NI-05 and ST-A03 agree.

The previous authored credential/path counterexample now has one answer. REQ-079 explicitly retains authored values under D40. REQ-089 and REQ-112 preserve authorized authorship in normalized data while excluding incidental technical values. An ADR body containing a literal credential-like string or an absolute path stays intact across normalized JSON, supported copy and search. Safe rendering is inert. Manifests/resource identities are included in output verification, while personal workspace state never enters the generated engineering tree. Diagnostic exports carry selected released fields and scope; personal export is an explicit separate choice. Local generation and technical eligibility confer no disclosure authority. SEC-01/06/07, R2-09/10 and binding exact payload/destination/audience are sufficient specification oracles. Later planted-sentinel fixtures should include operational result and resource surfaces explicitly. The Critical contradiction is closed.

### SR-008 — Rendering and paths

The normalize/collect/render boundary now agrees on exact bytes after safe bounded checks. PNG/JPEG/WebP are permitted as inert raster resources with validated type/structure, fixed MIME, no animation, approved confinement and explicit authorization. Retaining metadata is an explicit disclosure responsibility. The policy does not allow rendering arbitrary active formats through the file extension. Preserve bounded validation and ensure ordinary URLs do not turn unauthorized resource paths into reads. No workspace/feedback Markdown has an authoritative source file origin, so the image fallback is inert with no lookup. This is compatible with D45's confinement rule. Source templates maintain fixed scheme/authority, encode logical path segments separately and visibly limit the committed link's claims for dirty data. R2-11/12 and SEC-02–05 give separate checks for byte fidelity, fallback, dirty provenance and external access. The exact codec/format validators, protection thresholds and host-profile negative fixture files remain planning work.

### SR-012 — Managed destination ownership and prior recovery

The distinct-UUID and unidentified-D52 cases are now correct. Interrupted recovery runs under overlap-aware physical exclusion before a new transaction, checks candidates, preserves uncertain bytes and fails closed. The remaining counterexample needs no invalid manifest. Two independent ordinary projects both have config title `Example` and logical source key `example`, neither has a UUID, and one explicitly selects the other project's existing verified output. All conditions at `m3-output-publication.md:9` can succeed. R2-06 proves only distinct UUID rejection. The default destination's same-root check does not address the explicit cross-project path, and name/source-key equality alone cannot prove root ownership even if a tree was moved into the default path. The rule “Foreign tree … rejected” is stronger than the admission predicate.

Require evidence of the original authorized project/destination relationship for legacy replacement, e.g. scoped ownership provenance outside publishable bytes or fail closed for unmatched identity at a nonempty destination. Keep no-ID builds to empty destinations and legitimate same-project behavior that can be established. Add two same-key independent projects, a relocated/moved legacy output, existing no-ID and new UUID mismatch, and D52 none/matching UUID as negative and positive controls. Specifying an equivalent safe ownership mechanism does not require owner arbitration unless it removes an approved continuity guarantee.

### SR-013 — Filter algebra and shared graph occurrences

I derived the following tables directly from the published precedence and checked all 25 ordered pairs and 125 ordered triples per operator. Row/column order is M, N, U, X, A. M is match, N nonmatch, U unknown, X unavailable and A not applicable.

| Operand | OR row | AND row |
| --- | --- | --- |
| M | MMMMM | MNUXA |
| N | MNUXN | NNNNN |
| U | MUUXU | UNUXU |
| X | MXXXX | XNXXX |
| A | MNUXA | ANUXA |

Each operator is associative within its documented precedence class. NOT maps M↔N and preserves U/X/A. Classical De Morgan rewriting is invalid at A/N or N/A, e.g. NOT(OR(A,N))=M while AND(NOT(A),NOT(N))=A. Use the actual operator order and the defined tuple semantics for saved or shared criteria. Tighten the explanatory “OR ignores A only…” sentence to agree with the table. R2-19/20 independently establish no vacuous negatives and uncertain-population handling. Search normalization, rank/ties, per-scope facets, reset and explicit preview are now specified. Keep deterministic oracle tables instead of treating uncertainty as true/false.

One graph case still has conflicting outcomes. Use R→B, R→C, B→D, C→D, D→E, inside one canonical root. The key `(root, parent node, exact traversed edge, direction)` for D→E is identical under both occurrences of D. Collapsing that edge under B's hierarchy occurrence disables the C occurrence too under the stated key, despite the independent occurrence guarantee. R2-25 collapses the root's distinct immediate branches and R2-27 collapses B itself, so neither distinguishes the faulty and intended behaviors. Define distinct occurrence scope in the hierarchy without enumerating all paths, or pin the explicitly coordinated scope of graph vs hierarchy collapse so the other reachable occurrence survives. Add exactly that postcondition and verify the graph/text views retain canonical identity and no inferred edges.

### SR-019 and SR2-001 — Immutable equality, anti-resurrection and durable entities

Canonical immutable equality now includes attribution, exact content, original/selected context, presence/omission, timestamps when semantic and predecessor IDs. External envelope and recipient-local receipt records are independent. Same R1 through P1/P2 keeps one original and two receipts. A changed contributor export creates a new revision. Reviewer forwarding cannot allocate it. CAS binds preview and commit, and the entire workspace state is replaced only through the explicit restore path; results of merge and restored identity differ appropriately. Incoming tombstone versus live content requires a visible conflict. Ordinary replays cannot resurrect content; authorized full restore and full erasure have explicitly different behavior.

R2-37 and the newly closed logical representation resolve SR2-001. A group can retain ordered exact refs through reopen, backup and merge, and a receipt retains package/digest independently of immutable equality. A local projection record also has durable storage. However, that record now contains a full copy of the mandatory body plus selected context. If a recipient deletes R1 after creating a locally stored P1, `m3-workspace-identity.md:23,27` defines retention behavior for IDs, groups, receipts and responses but says nothing about P1. P1 can still contain the deleted source text and surface via backup after reopening, or be silently revived by a merge. Require an explicit selection of what “delete original” removes versus what separately retained derivatives the user must confirm. Define projection deletion/tombstone/replay, and disallow retained records from masquerading as original content. Distinguish a projection ref in a response from the available projection body. Extend R2-35–37 with delete-after-projection and a tombstone/live conflict plus two receipt import orders. Exact suppressed/deduplicated receipt status can be specified with that fixture.

### SR-020 — Context, evidence and fixture validity

The new table has the right structural precedence: reject incompatible identity/profile, establish meaningful/applicable current evidence, test compatible absence before looking for a current/Omitted original fingerprint, then compare only complete requested profiles for present data. That solves the previous absent-fingerprint loop. The released artifact-schema probe confirms optional body absent, empty or nonempty and tags empty versus nonempty are valid. A null body is not valid. R2-38/40 and revised CT-01 no longer require an invalid otherwise-valid graph. An independent artifact hash can differ while the selected field hash is unchanged, and location/HEAD movement alone does not affect either profile.

Diagnostic scope still requires an authoritative input unavailable as specified. The table demands exact original candidate/status/context evidence to decide known disabled or not-applicable behavior, while original context currently has a target key, source/generation, optional snapshot and fingerprints but no required original lifecycle/context scope. The normalized input publishes effective settings and aggregate policy populations, with exact retained diagnostic identities. M2 does not deliver arbitrary per-candidate results for a previously seen diagnostic whose current match is absent. Two original instances of the same stable policy identity can have different original lifecycle/context, while permitted snapshots are omitted and the core profile excludes that context. R2-39 asks for an exact “known off” result without constructing what makes it known on either side. Require the minimum explicit stable scope and evaluator-established availability fact, or specify when retained in-scope settings are enough and any other case is unavailable. Do not have the browser re-evaluate M2 policy candidates. Test same identity with lifecycle change, explicit off in one context, omitted context, clipped population, and retained exact match, independently.

### SR-021 — D53 integration and mandatory disclosure

The two original decisions underlying this area are now recorded. D53 clearly requires exact original project/annotation/revision identity, attribution, type, target, original contribution text and necessary correlation. The projection is typed, is not the immutable original, has its own identity and fingerprint over disclosed fields and omission states, and may reference original digests without authenticity claims. Reviewer summaries and recommendations have separately declared attribution and no authority. Response correlation uses the exact original revision with optional projection reference and partial-context basis; out-of-order results remain independent. Handoff import is optional. R2-41–43 check much of this.

The remaining D53 boundary concerns mandatory disclosure. The contract at `m3-context-feedback.md:69` makes **all** originally present title, proposed content, rationale, priority and secondary references mandatory and also always copies original generation identity and all available comparison fingerprints/profile metadata. The revision key alone already supplies correlation at lines 63 and 73. The baseline offers no justification for requiring original comparison metadata when the exporter shares the original body but withholds its context. A fingerprint shaped by omitted context is not itself the underlying bytes, but it can disclose equality/known-value information. The document requires exclusion of the entire contribution if such a field is sensitive. The correction must define a field-level decision table that distinguishes mandatory original text and actual correlation keys from independently dispensable provenance and context. If the owner intends these additional fields to be mandatory, confirm that restriction explicitly. Otherwise use optional disclosure by default for fields outside the established minimum and test a share that omits an available hash/profile and secondary context while retaining exact R1/body and distinct P1. Ensure preview, JSON, Markdown, filename and auxiliary metadata never restore an unselected value.

### SR2-002 — Provenance and reproduction

The updated rule separates `committed_match`, `supplemental` and `unknown`, preserves local authorized ignored media and leaves D43 technical eligibility intact. A safely established mismatch or absent committed blob yields supplemental. Bytes that cannot be compared safely have unknown classification. R2-13 covers the ordinary supplemental path. The second review's benign ignored PNG control established that M2 cleanliness and engineering report can remain unchanged while the resource bytes differ. New contracts correctly encode those bytes and classification into generation identity.

One additional branch of the proposed resolution is internally inconsistent. An authorized media item in a reviewed candidate has `unknown` provenance. The official workflow then separately establishes and pins it as supplemental. That changed class is part of the pre-render digest and published inventory, so the approved `unknown` tree cannot byte-match the rebuild whose class is `supplemental`. No actual bytes need change. Require a reviewed reference payload for official comparison built with the final pinned, reproducible resource classifications, or define the same replayable class/value on both sides without falsely claiming committed provenance. Unknown-to-supplemental must produce a new exact payload for authorization when the serialized classification changes; old output does not silently inherit it. R2-13 needs both the positive pinned supplemental repeat and this reclassification branch, with engineering Git-state equivalence and exact resource identity on both sides. Release trust mechanics can follow in planning.

### SR-002 — Obligation-level tests and independent oracles

The 46 refinements improve testable obligations materially. R2-19's matrix, R2-24's exact set/order, R2-25's branch behavior, R2-34's immutable conflict and R2-41's projection reuse each give oracles beyond an umbrella restatement. Requirements can remain organized under umbrellas if independently failing outcomes are separately traceable and recorded. A group of scenarios under one new ID can be valid if its results fail independently and a passing wrapper cannot cover an unobserved action.

Concrete defects remain. The exact R2-45 self-hosting baseline has **zero test_execution artifacts** in the M2 graph, so it cannot demonstrate that authored execution fields are visible without inferring an assessment. Keep the own-project fact and add a separate valid execution-bearing fixture, with an explicit expected displayed record/link and prohibited calculated values. R2-28 tests a few diagnostic predicates but omits independently determined query hits, concrete category/outcome values, exact sort order and groups; “match fixture labels” delegates the oracle. R2-31 does not test its independently required deterministic waiver sort. R2-16 tests one column choice on one type, while standard/specialized metadata and combinable facets need named representative field/table coverage rather than every possible column for every revision. R2-32 needs directly observable no-durable-read/write conditions for disabled mode, not a mistaken security test. Add separately identifiable measurements for each missing behavior and the unsafe/ambiguous scenarios in the other residual findings. Section 7 assesses every pair and Section 6 traces decision coverage.

## 6. All 53 human decisions and the 47 umbrella requirements

Table uses REQ/UC/CMP abbreviations and contract file stems under `docs/architecture/m3-*.md`. The original 39 detailed requirements, collectively with the eight historical umbrella IDs, remain draft. Historical M3 umbrella trace is REQ-016 → 080/083–086/090/093 (static package/build), 017 → 068/076–078 (dashboard), 018 → 069/070 (catalogues/search), 019 → 071–073 (detail/relations), 020 → 079 (provenance), 021 → 076 (issues), 022 → 074/075 (graphs/hierarchy), and 023 → 082/094–096 (CLI/CI/hosting). I checked their distinct obligations through the corresponding decision rows below. Those eight retain a useful engineering purpose. Their children and associated tests must jointly establish the actual behaviors.

| Decision | REQ / critical contracts and criteria | Coverage and approval implications |
| --- | --- | --- |
| D01 Read-only workbench | 065/016, portal, BASE-01/NI-07 | Authority and machine consumers preserved. |
| D02 Personal workspace | 066/099–103, workspace-identity, WS-01/10, FB-01 | Supported without Git/backend in valid trust and identity context. Deletion/disclosure gaps remain. |
| D03 Hybrid navigation | 067, consultation, R2-14/UI-01 | Domain, unified/type and workspace entry, with diagnostic unavailable states. |
| D04 Dashboard | 068/017, status, R2-15/ST-A01/06 | Count and unhideable separation verified by independent fixtures. |
| D05 Catalogues | 069/018, consultation, R2-16/17/UI-05/09 | Specialized metadata and personal actions specified. Broaden fixture field/facet coverage under SR-002. |
| D06 Search | 070/018, consultation, R2-18–21 | Deterministic operators, ties, reset and query sharing defined. Verify broader sort/facet cases individually. |
| D07 Canonical detail | 071/019, consultation/rendering, R2-22/UI-01/SEC-01 | Exact copy, static values, distinct unavailable/absent/inapplicable. |
| D08 Stable identity URL | 072, consultation, UI-02 | Stable digest routes and portability retained. |
| D09 Bidirectional semantics | 073/019, consultation, R2-23/24/UI-01 | Explicit roles, authored tuples, direct filter/order/jump and exhaustive static pagination. |
| D10 Progressive graph | 074/022, consultation, R2-25/26/UI-06/08 | Shared occurrence scoping residual SR-013. |
| D11 Decomposition | 075/022, consultation, R2-27/UI-07 | Direction, unique count, canonical selection and coordinated views, subject to SR-013. |
| D12 Diagnostic explorer | 076/021, status, R2-08/20/28/29 | Fidelity and controls clear. Supplemental independent oracles still required for search/group/category/outcome. |
| D13 Rule/policy explorer | 077, status/normalized-input, R2-30, ST-A01/02/04 | Catalogue/effective origins, exact rows and no per-candidate invention. |
| D14 Waiver explorer | 078, status/normalized-input, R2-31, NI-03/04 | Authoritative usage and hygiene distinct. Add waiver sort assertion. |
| D15 Provenance links | 079/020, rendering/status, R2-12, SEC-05/ST-A08 | Safe URI and source limitations. Additional media provenance stays separate. |
| D16 Adaptive generation | 080/016, build/configuration, R2-01–03/NI-02 | D52 qualifies independent normal rejection and rejects operational failure. |
| D17 Publication policy | 081, build/output-publication, R2-04/10, BLD-A04/CI-01 | Exact gate; D40 and D43 separate rights and effects. |
| D18 Generation-oriented CLI | 082/023, build, R2-01–05, BLD-A01–08 | Distinct validation/build/gate and post-activation failure defined. |
| D19 Single run | 083, normalized-input, NI-01–07 | No repeat evaluation; retain exact facts. SR-020 needs a narrow scope fact. |
| D20 Static enhancement | 084/016, consultation, UI-01/03/R2-14 | Both modes preserve static contract and explicit dependency boundaries. |
| D21 Stack/packaging | 085, portal/output, BASE-02/03 | Python, local HTML/CSS/TypeScript bundled runtime. Exact packages and dependency evidence are plan/delivery work. |
| D22 Offline HTTP | 086, consultation/workspace, UI-03/BASE-02/03 | Minimal static host and degraded storage modes remain. |
| D23 Integrated config | 087, configuration/build, CFG-A01–09/R2-01–03 | Case boundaries and validate-before-overrides preserve scope. |
| D24 Safe Markdown | 088, rendering, SEC-02–06/R2-11/12 | Exact raster bytes after safe bounded checks; inert non-source origins. |
| D25 Data exposure | 089, status/rendering, R2-08–10 | Now reconciled with D40. |
| D26 Managed destination | 090, output-publication, FS-01–04/R2-06/07 | Legacy ownership ambiguity SR-012. |
| D27 Responsive/accessibility | 091, quality/consultation, QA-01/02/BASE-04 | Relevant browser/device and manual checks remain mandatory. |
| D28 Bounded progressive work | 092, quality/consultation, QA-03–06/UI-08 | Validity separate from operational bounds; budgets fixed before authorization. |
| D29 Determinism | 093, output-publication, DET-01–03/R2-13 | Acyclic domains defined. Class-changing replay residual SR2-002. |
| D30 Relocation | 094, consultation/output, UI-02/03/WS-01 | Host/profile and incompatible-resource handling remain explicit. |
| D31 Automated verification/publication | 095/023, build/output, CI-01–03/BASE-05/R2-04/05 | Separate verified output, trust and explicit authority. |
| D32 Self-hosting | 096/023, output, R2-13/45/BASE-07 | Self-host fixture cannot verify authored execution display; resource replay gap. |
| D33 Strict milestone scope | 097, architecture/NI, BASE-01/06/07/R2-45 | No M4/M5/M6/M7/M8 capability introduced. Add separate execution fixture. |
| D34 Independent layered acceptance | 098, strategy/quality, BASE-03–07/R2-46 | Governance intact. Specific residual acceptance oracles and mixed evidence remain. |
| D35 Review organization | 099, workspace-identity, WS-01–03/R2-32/37 | Durable personal entities and independent list progress defined. |
| D36 Structured annotations | 100, workspace/context, R2-33, WS-07/10 | Typed target associations, no official IDs and separate edits. |
| D37 Local persistence/exchange | 101, workspace-identity/quality, WS-04–09/R2-34–37 | CAS and tombstones greatly improved. Projection delete/replay unresolved. |
| D38 Annotation provenance | 102, context-feedback, CT-01–06/R2-38–40 | Correct existence direction; diagnostic-scope input and omission behavior incomplete. |
| D39 Feedback/handoff | 103, context/workspace, FB-01–05/R2-41–44 | Independent roles and receipts present. Mandatory projection fields unresolved. |
| D40 Authored fidelity/confidentiality | 071/088/089/112/113, rendering/output, R2-08–10 | Critical requirement conflict closed. Human dissemination decision stays separate. |
| D41 Browser trust/project identity | 066/087/094/099, workspace/configuration, WS-01/02/CFG-A07/R2-32 | Declarative UUID and same-origin trust preserved. No identity fallback for durable state. |
| D42 Versioned configuration | 087/082, configuration, CFG-A01–09/R2-01–03 | Common envelope and engineering resolution compatible with historical versions. |
| D43 Outcomes and deployment control | 080–082/107/108/095/096, build/output, BLD-A01–08/R2-04/05/10 | Fixed active-but-failed eligibility. Release verification still requires exact reviewed inputs. |
| D44 Recovery/protection | 090/109/110, output-publication, R2-06/07 | Safe prior recovery specified, unsafe legacy name/key-only admission persists. |
| D45 Rendering/resources | 079/083/088/114/115, rendering/normalized-input, R2-11/12/NI-06 | Exact bytes, explicit authority, source confinement and dirty semantics established. |
| D46 Static/host semantics | 067/071/073/084/094, consultation/status, UI-01–03/R2-14/22/23 | Complete available static navigation with unavailable graph treatment. |
| D47 Search/traversal | 069/070/073–075/092/121–130, consultation, R2-18–27 | Five-state algebra specified. Shared hierarchy occurrence contradiction remains. |
| D48 Quality/protection | 091/092/098/101, quality, QA-01–07 | Finite approved numerical protection before implementation authorization. |
| D49 Identities/version/merge | 099–103/137–140, workspace-identity, R2-34–37 | Exact equality and tombstones defined for originals. Derived projection retention/replay unspecified. |
| D50 Target-specific context | 100/102/141–143, context, R2-38–40 | Per-profile table and schema-valid probes. Pin scope evidence and availability without client reevaluation. |
| D51 Bidirectional correlation | 101–103/146/147, context/workspace, R2-43/44/FB-01–05 | Exact reference, out-of-order response, partial basis and personal authority in scope. |
| D52 Independent diagnostic generation | 104–106/080/082, configuration/build, R2-01–03 | Implemented in normative draft; released result probes corroborate carried facts. |
| D53 Attributed limited disclosure | 103/144–146, context/workspace, R2-41–43 | Distinct immutable and projected records. Confirm or narrow added mandatory metadata and non-body fields. |

The eight historical M3 umbrellas still require their supporting criteria collectively. The 39 existing individual umbrellas are represented by D01–D39 above; these are the primary requirement in each row. M4 coverage and transitive assessment, M5 multi-repository collection, M6 special-case behavior, M7 evidence assessment and M8 impact/history remain outside M3. Authorized Git actions are external. Neither a changed comparison nor a human recommendation confers an engineering or publication outcome.

## 7. Individual assessment of all 46 new refinements and cases

For each row, **REQ/TST** gives exact numeric suffixes. The audit verified every parent/owner/UC and test trace against the YAML, draft status and reciprocal references. All case methods are automated except R2-46/TST-121 manual. A “usable” verdict is specification-level. Runtime execution, plan fixture files and budget calibration are still pending. Where a requirement groups separately failing behavior, record subcase results independently even if the outer IDs are retained.

| Criterion · REQ/TST | Normative and oracle assessment |
| --- | --- |
| R2-01 · 104/076 | Usable D52 eligibility independence. Exact released unknown-policy rejection observed. Add paired required-clean denial and assert no rejected engineering identity authorizes reads. REQ-104 also owns no-read constraint, independently instrumented. |
| R2-02 · 105/077 | Usable common-envelope negatives with actual released mapping for shared inputs. Give 0.3 nonmapping portal exact CONFIG_INVALID expectation in the derived fixture. |
| R2-03 · 106/078 | Usable invalid-overridden-option oracle. Separately observe `not_run`, no mutation and portal-specific code. |
| R2-04 · 107/079 | Usable activated-but-failed safety requirement. Cleanup/result faults must fail individually with exact stage/identity facts. |
| R2-05 · 108/080 | Usable transport safety requirement. Split retained bytes and no-trust assertion in evidence. |
| R2-06 · 109/081 | Partial. Exact UUID and anonymous D52 controls, but no equal-key independent no-ID projects. Add per SR-012. |
| R2-07 · 110/082 | Usable interrupted-stage failure and retained candidate bytes. Allocate physical access checks to the authorized filesystem owner in the plan as needed, while CMP-007 owns transaction behavior. |
| R2-08 · 111/083 | Usable. Assert exact released fields/identity set, not just 1000 length, and reject independently damaged handoff. |
| R2-09 · 112/084 | Usable authored/operational sentinel boundary. Add diagnostic/operational copy surfaces as individually observed subcases. |
| R2-10 · 113/085 | Usable separate authorization denial, with exact prior official content retained. |
| R2-11 · 114/086 | Usable raster result. Byte fidelity, fallback, untrusted origin and confinement are independently failing subcases. |
| R2-12 · 115/087 | Usable exact URI suffix, fixed authority, dirty label and zero automatic fetch, with separate failure observations. |
| R2-13 · 116/088 | Partial. Pinned supplemental fixture sound; missing unknown-to-supplemental rebaseline and class replay. SR2-002. |
| R2-14 · 117/089 | Usable navigation set and explicit unavailable graph. Static workspace entry can advertise unavailable interaction without claiming JS-off workspace functions. |
| R2-15 · 118/090 | Usable exact counts and nonhideability, with independently known source populations. |
| R2-16 · 119/091 | Partial. Metadata presence and persisted preferences can fail independently. Test more than one specialized field/type and per-catalogue isolation, or cite independent existing fixture cases that pin them. |
| R2-17 · 120/092 | Usable personal-only effect. Favorite, list and annotation each need before/after invariance of graph and lifecycle. |
| R2-18 · 121/093 | Usable relevance, exact-ID priority and Unicode fixture. Add catalogue-scoped query and actual title/tags/full-field control to independent case suite. |
| R2-19 · 122/094 | Usable exhaustive table. Include nonclassical NOT example to prohibit unsafe rewrites when preserving saved/share state. |
| R2-20 · 123/095 | Usable established/uncertain negative filter with independent A/B and unavailable controls. |
| R2-21 · 124/096 | Usable combined reset, reevaluation and share controls with distinct expected states. Requirements can split atomic operational clauses or give independently reported subIDs. |
| R2-22 · 125/097 | Usable absent/inapplicable and exact value copy. Run both static and interactive observations. |
| R2-23 · 126/098 | Usable exact edge tuple/role on both directions. Assert related metadata and canonical URL independently. |
| R2-24 · 127/099 | Usable exact filtered set and deterministic C,B order plus reset and unfiltered pagination. |
| R2-25 · 128/100 | Partial. Immediate branch diamond result correct but no independently identified same-node outward occurrence. SR-013. |
| R2-26 · 129/101 | Usable base settings and absence controls. Separate visible missing root from invalid URL syntax. |
| R2-27 · 130/102 | Partial. ID synchronization works in test, but repeated outgoing occurrence needs SR-013 fix. |
| R2-28 · 131/103 | Partial. Needs named category and outcome values, query-string hits, exact sorting and grouping results, not just “match fixture labels”. |
| R2-29 · 132/104 | Usable exact scoped export and annotation. Independently assert diagnostic scope and artifactless reachability. |
| R2-30 · 133/105 | Usable versioned gate and exact aggregate values if fixture pins actual rows/catalogue before execution. Separate per-context overrides, empty and unavailable evidence. |
| R2-31 · 134/106 | Partial. Rationale/filter/usage oracles are concrete. No exact order for required waiver sorting or all outcomes of scoped navigation. |
| R2-32 · 135/107 | Partial. Valid IDs and retained refs measured. Observe no durable access in disabled mode; separate temporary persistence scope from trust/security claims. |
| R2-33 · 136/108 | Usable typed association/body/effects tests if independent cases actually enumerate applicable pairs and compare optional fields by value. |
| R2-34 · 137/109 | Usable immutable equality and changed selection controls. Add exact omitted-versus-absent/timestamp/predecessor variants, and state equivalence relative to version on an A→B→A change. |
| R2-35 · 138/110 | Partial. Valid direct replay/backup/restore examples. Add projected copy of R1, projection merge and replay. SR-019. |
| R2-36 · 139/111 | Usable exact immutable references and no remap under preserve-both. Verify invalid cross-project and later resolved conflicting predecessor separately. |
| R2-37 · 140/112 | Usable for durable group and multiple receipt membership. Distinct outcomes for readback, restore, merge, select and delete. Retained projection deletion remains SR-019. |
| R2-38 · 141/113 | Usable. Verified optional-body alternatives against artifact schema 0.1. Absence and unavailable distinguishable with omitted original hash. |
| R2-39 · 142/114 | Partial. “Established off context” needs normative evidence identifying exact scope. SR-020. |
| R2-40 · 143/115 | Usable. Title-only, file move, empty/nonempty tag changes and independent refresh observable. |
| R2-41 · 144/116 | Partial. Exact-revision/projection identity test is concrete. Include disclosure without optional hash/profile metadata per SR-021. |
| R2-42 · 145/117 | Partial. Body/target required and reviewer summary separate. Assert all allowed omission states across JSON/Markdown and auxiliary values once mandatory set corrected. |
| R2-43 · 146/118 | Usable. Older/exact correlation and partial context observable even when projection body unavailable. |
| R2-44 · 147/119 | Partial. Enumerate concrete filter/sort order and independent review states; grouping with exact R1 positive is useful. |
| R2-45 · 148/120 | Partial. Structural check shows zero authored execution records in exact input. Separate genuine self-host assertion from real synthetic execution display/absence of inference. |
| R2-46 · 149/121 | Usable manual governance oracle. Missing/failed manual obligation remains not pass while automated measurement can be retained as pass. Does not itself split CI-03 or QA-01. |

The typed edges are well formed, and parent direction is child → parent. Rows with CMP-001/004/007 track command, report and staging owners separately, browser-only controls use CMP-008, and workspace mutations use CMP-009. The refinements which also deal with host workflow or verification use CMP-010. UC-017 (build), UC-018/019 (consultation and graph), UC-020 (evaluation), UC-021 (publication), UC-022–024 (workspace and exchange), and UC-025 (verification) are appropriate origins. The compound rows above are acceptable only if independently failing outcomes remain explicit requirements/criteria or separately dispositioned subcases. That is a semantic, not schema, check.

Specific umbrella closure follows the same distinctions. REQ-070 has normative search and filter semantics, beyond aggregate test counts. REQ-073 has adequate direct-navigation oracles; REQ-074/075 still need the shared branch outcome. REQ-076/078 still need fixed expected values for several interactive operations, while REQ-077 can derive exact aggregate/case fixtures from the released authority. REQ-089's authored/operational split is now explicit. REQ-101 requires closure of projection deletion, REQ-102 requires authoritative scope evidence, and REQ-103 needs projection mandatory-field precision and separately specified received-view filter/group/sort results. None of these corrections requires evidence from a future runtime merely to establish a clear contract.

## 8. SR-024 and editorial verification

R2-46 adds a genuine separate manual governance check, and the index declares that missing, failed, skipped or unexecuted manual evidence cannot produce a passing umbrella. TST-073/074/075 remain distinct dependency/hosting, device/accessibility and publication permission reviews. The roadmap reflects REQ-065–149 and the traceability document identifies 94 earlier plus 46 new criteria. Older wording is now mostly clearly historical.

CI-03 still mixes automated rehearsal and manual permission/pin inspection in one criterion referenced by automated TST-063–065. QA-01 still mixes direct manual keyboard/assistive technology evidence with automated preliminary checks. Split observations or name mandatory manual evidence dependencies with independently reportable results. The existing safeguard keeps this defect nonblocking independently of SR-002. The two trailing spaces reported by `git diff --check` in the workspace/context documents are editorial. The opening status near D52 can be marked historical, as the final register status correctly states 53 decisions.

## 9. New findings

No new specification finding is needed. The issue with shared graph occurrences is a residual of SR-013, the newly persisted projection's erasure behavior extends SR-019, and  unknown-to-supplemental content identity is part of SR2-002's original reproducibility requirement. The historical M1 Git lock result is documented as newly observed release/fixture evidence, separate from the specification findings.

## 10. Planning decisions, owner clarifications and approval actions

| Remaining open-questions item | Classification and gate |
| --- | --- |
| Lines 7–8, exact validation and third review | `ACCEPTANCE_EVIDENCE` at the specification stage, completed here. Rerun on the next pinned revision. |
| Line 9, approve corrected baseline after blockers | `SPECIFICATION_BLOCKER`. Resolve the seven named blockers and independently assess the next immutable revision. |
| Line 13, precise schemas and semantic validators | `IMPLEMENTATION_PLAN_DELIVERABLE` for machine encoding plus exact fixture vectors. Observable unresolved ownership, projection fields/erasure and comparison scope remain `SPECIFICATION_BLOCKER` items. |
| Line 14, libraries, dependencies and toolchain | `IMPLEMENTATION_DETAIL` for selection, `IMPLEMENTATION_PLAN_DELIVERABLE` for pinned dependencies, licensing, safe exact-byte codec behavior and independent review. |
| Line 15, confinement/locking/recovery and durability | `IMPLEMENTATION_PLAN_DELIVERABLE` for portable mechanisms and injected failure recipes. Same-key foreign ownership is a `SPECIFICATION_BLOCKER`, regardless of lock design. |
| Line 16, exact search fields, selector profiles, fingerprints/pagination/URL-state | `IMPLEMENTATION_PLAN_DELIVERABLE` for enumerations, vectors and file encodings. Unique graph occurrence semantics and evidence for diagnostic absence/off remain `SPECIFICATION_BLOCKER` items. |
| Line 17, budgets/workloads/browser and WCAG matrix | `IMPLEMENTATION_PLAN_DELIVERABLE`. Review and explicitly approve every mandatory numeric threshold, hard protection limit and acceptance procedure before implementation authorization. Actual browser/measurement results are `ACCEPTANCE_EVIDENCE`. |
| Line 18, verification matrix and trusted reference CI/rehearsal | `IMPLEMENTATION_PLAN_DELIVERABLE` for mechanic and target, `ACCEPTANCE_EVIDENCE` for actual independent rehearsal. Resource class replay is a `SPECIFICATION_BLOCKER`. |
| Line 19, owner arbitration | `HUMAN_FUNCTIONAL_DECISION_REQUIRED` only for any mandatory extra D53 disclosure beyond the recorded minimum if retained. An equivalent narrow allowlist can implement D53 directly. |
| Line 23, official authorization, audience, destination and GitHub Pages checks | `RELEASE_OR_PUBLICATION_DELIVERABLE`. Approval of the specification or a rehearsal will not authorize it. |

**Seven blockers before requesting approval** — SR-002, SR-012, SR-013, SR-019, SR-020, SR-021 and SR2-002. Establish actual independent oracles, safe legacy destination ownership, graph occurrence behavior, original/projection erasure effects, scoped diagnostic evidence, the minimal D53 disclosure fields, and a reproducible final release resource classification. D52 does not need another owner decision. For D53, the owner decision is narrow and conditional: if the draft intends to make original generation/fingerprints or other optional original fields mandatory beyond correlation and original text, explicitly confirm those fields. Otherwise remove the extra mandate and add the selective fixture. No additional feature decision is required to choose libraries, state engines or equivalent compatible mechanisms.

## 11. Final readiness conclusion

**M3_SPECIFICATION_NOT_READY_FOR_APPROVAL**

Retain this exact reviewed SHA as evidence. Make a targeted specification correction for the seven remaining blockers, preserve all recorded decisions, then rerun the released validator and independently review the revised commit before requesting formal approval. Implementation authorization and public deployment remain separate subsequent decisions.
