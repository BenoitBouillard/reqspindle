# ReqSpindle — M3 Second Independent Specification Review

## 1. Executive conclusion

**Hold formal specification approval.** The corrected M3 tree passed released M2 structural validation. The corrections establish a credible single-run evaluation handoff, stable routes, explicit origin trust, and revision-bound publication and acceptance gates. They also add substantive acceptance oracles where the original draft repeated decision text.

I assess **14 of 25 original findings as resolved**, **11 as partially resolved**, and **zero** as not resolved, regressed or not assessable. Ten of the partial findings still block approval, including the Critical disclosure requirement. This review adds **two Major findings**, for **12 remaining specification blockers**. These are independent review dispositions. The repository tracker remains open as requested.

The immediate work is to reconcile the requirements and normative contracts where they give different answers, especially for authored credentials, failed builds with already-activated output, and immutable exchange records with selectively disclosed context. Two focused owner clarifications remain, concerning diagnostic generation from independently interpretable configurations and the scope of optional context disclosure in downstream handoffs. Most other corrections apply choices already recorded.

## 2. Reviewed repository and scope

Repository [BenoitBouillard/reqspindle](https://github.com/BenoitBouillard/reqspindle), branch `spec/m3`. The advertised remote head matched the requested commit. The reviewed clone was clean before validation and after review. All evidence, temporary probes and this report are outside the reviewed checkout.

| Baseline | Commit | Tree |
| --- | --- | --- |
| Corrected draft, remote `spec/m3` | `591f3761ec517b5bc0aff52cb609ad559a0a5e75` | `dcceff7fa2934b753d713ec3938edefd039e7bca` |
| Pre-correction functional decision baseline | `b3b8388b660b24d3926006e7d3e70bd8f213afb7` | `ab6ad83dd0ecb2e7b2d08bd35bc6b33ddba50355` |
| First draft | `08950fbff7d5b6d9ef0e414fc5f161357aa9132e` | `b9974bef72caee333efdd9d1becdb7210bf5370d` |
| Released `v0.2.0` | `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` | `20130531896c00fc6a56fb0d85d5b87fa0fa315e` |

`git ls-remote` verified the branch and both released tags. The M2 annotated tag object is `e29ac480eff7893b9b030b57395f0d87419b67ec`. The first draft and decision baseline were verified as ancestors in history fetched from the remote branch. The historical M1 tag peels to `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`. I read `AGENTS.md` before reviewing the specification. I retrieved and inspected the **full first independent review**, including its original finding evidence and closure conditions. [First independent review](m3-specification-review-round-1.md)

I compared the 51 decision summaries, engineering catalogues, detailed normative contracts, ADRs, risks, verification and correction records with the released contracts, implementation, schemas and historical acceptance evidence. Original findings were reassessed against the full earlier report. The later cross-contract pass also checked questions introduced by the corrections. The decision summaries and their Git history were available. The full underlying human conversations were unavailable, so the review cannot certify equality with any wording beyond the recorded summaries.

Only released M1/M2 runtime was exercised here. M3 browser, wheel, deployment and fault-injection criteria are specification oracles and remain unexecuted. Newly executed platform evidence is Linux only.

## 3. Phase A — Structural validation and released regressions

### Environment and commands

Linux x86-64 kernel 6.18.64, CPython 3.12.14, Git 2.56.1, PyYAML 6.0.4, jsonschema 4.26.0, referencing 0.37.0, pytest 9.2.0. I reused the prior review's isolated official-source wheels and virtual environments, rechecked their source revisions and wheel hashes, and reran validation and regressions for this review. The M2 executable was version 0.2.0. Its local wheel SHA-256 is `86a4383656e7524b6809f2f5f553f07f55095c725f4ad893f03a47e8ea767639`. The M1 0.1.0 wheel SHA-256 is `9e644d9074d0e10fd67b2cb423ac92ad99315107d96451ac08cc0cbf7a3058b0`.

The earlier install used `python -m venv venv`, `venv/bin/python -m pip --disable-pip-version-check wheel --no-deps --wheel-dir dist ./m2`, and `venv/bin/python -m pip --disable-pip-version-check install 'dist/reqspindle-0.2.0-py3-none-any.whl[dev]'` at the pinned M2 revision. The separate historical M1 environment was built from `./m1` with the equivalent wheel command and installed with pytest. This review used a fresh separate remote clone for the corrected tree.

The commands below are shown relative to `/workspace/scratch/m3-review-2` except the two regression invocations, which ran from their released checkouts. Shell variables are abbreviations for the commands executed. `cli=../m3-review/venv/bin/reqspindle`. JSON was redirected to the evidence directory.

| Command/check | Exit and actual result |
| --- | --- |
| `git -C /workspace/reqspindle ls-remote origin refs/heads/spec/m3 refs/tags/v0.2.0 'refs/tags/v0.2.0^{}' refs/tags/v0.1.0 'refs/tags/v0.1.0^{}'` | 0. Remote identity matched. |
| `git rev-parse HEAD HEAD^{tree}`, `git merge-base --is-ancestor` for both ancestor relationships, and `git status --porcelain` | 0 each. Exact IDs above and clean reviewed checkout. |
| `$cli validate --project ../m3-review/m2 --format json` | 0. Report 0.2. Clean M2 provenance. |
| `$cli rules --format json` | 0. Rules 0.1, 43 installed entries. No diagnostic. |
| `$cli policies --project ../m3-review/m2 --format json` | 0. Policies 0.1, 15 effective configuration rows, no waivers. |
| `$cli validate --project spec --format json` twice, then `cmp evidence/corrected-validation.json evidence/corrected-repeat.json` | 0 for each. Exact byte equality, SHA-256 `b2ff2fc8c6ecca2b8c72f59f0b28814efbe62ce8c7b9a99be347e5b52cc5a45f`. |
| `$cli policies --project spec --format json` | 0. Identical to released-baseline discovery bytes. |
| `../m3-review/venv/bin/python evidence/audit.py` | 0 after extending the review script to recognize supplementary manual criterion references. Schemas, unique records, endpoints, reverse references, and index-to-YAML criterion ID links checked. |
| M2 `PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python -m pytest -q -p no:cacheprovider --junitxml=/workspace/scratch/m3-review-2/evidence/m2-regressions.xml` | 0. **990 passed, 1 skipped**, 22.49 s. |
| M1 `PYTHONDONTWRITEBYTECODE=1 ../venv-m1/bin/python -m pytest -q -p no:cacheprovider --junitxml=/workspace/scratch/m3-review-2/evidence/m1-regressions.xml` | 0. **79 passed, 1 skipped**, 10.68 s. |

Both skips are the Windows-only junction fixture. The command set made no inference about future M3 runtime behavior.

| Fact | Released M2 tree | Corrected M3 tree |
| --- | ---: | ---: |
| Collected files | 16 | 23 |
| Unique artifacts | 141 | 247 |
| Typed edges with verified reverse references | 349 | 571 |
| Diagnostics detected / exported / omitted | 57 / 57 / 0 | 57 / 57 / 0 |
| Errors / warnings / infos / waived | 0 / 57 / 0 / 0 | 0 / 57 / 0 / 0 |
| Integrity / policy compliance | valid / non_compliant | valid / non_compliant |
| Evaluation complete / diagnostic restitution complete | true / true | true / true |
| Validation status / exit | success / 0 | success / 0 |

All 57 diagnostics are unwaived warning-level `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`. All detail flags are complete. Diagnostic arrays compare exactly, including identities and locators. There are no new warnings, diagnostics of integrity failure, declared waivers or waiver uses. Both complete evaluations expose 15 policy aggregate rows. The audit checked schemas for the collected bundles and delivered reports, all nine allowed relationship types and their typed endpoints, exact reverse joins and unique IDs. For the 47 M3 requirements it counted 52 typed origin edges and 82 allocation edges. The 42 M3 test cases have 55 typed verifies edges covering all 47 M3 requirements.

**Reported figures independently verified.** There are 47 M3 draft requirements (eight original plus 39), 42 draft cases (36 automated and six manual), 94 distinct indexed criteria and 202 matching case-to-criterion references. The 39 existing cases carry revised oracles and TST-073–075 are new manual cases. There are **34 commits and 26 changed documentation/acceptance files** from the pre-correction decision baseline. From the first draft the figures are 38 commits and 28 paths. From the M2 release 31 paths differ. The exact decision register is unchanged from the stated decision baseline.

[Corrected validation JSON](m3-review-evidence/round-2/corrected-validation.json) · [Historical validation JSON](m3-review-evidence/round-2/m2-validation.json) · [Rules JSON](m3-review-evidence/round-2/rules.json) · [Policy discovery JSON](m3-review-evidence/round-2/m2-policies.json) · [Audit source](m3-review-evidence/round-2/audit.py) · [Audit results](m3-review-evidence/round-2/audit-results.txt) · [M2 regressions](m3-review-evidence/round-2/m2-regressions.xml) · [M1 regressions](m3-review-evidence/round-2/m1-regressions.xml) · [M2 environment](m3-review-evidence/round-2/pip-freeze-m2.txt) · [M1 environment](m3-review-evidence/round-2/pip-freeze-m1.txt)

### Historical protection

The release-to-candidate diff leaves `src`, released schemas, operational CI, packaging, project configuration and existing executable tests unchanged, as well as approved M1/M2 requirements, historical acceptance records and M2 evidence. The only modified previously collected records are draft components CMP-004–006 and draft M3 requirements REQ-016–023; no previously collected approved record changed. The 106 new engineering records are all draft. The release still uses config 0.1 and the branch introduces no implementation.

Compare the proposed future build adapter with the actual M2 contracts:

- M2 accepts artifact schema 0.1 and configurations 0.1/0.2. Its legacy validation output is report 0.2. Rules/policies are discovery 0.1, with rules project-independent, policies Git-free, and validation evaluating the authorized single-root project. The explicit D42 config extension permits released executables to reject 0.3.
- Integrity values are `valid`, `invalid`, `not_evaluated`. Policy compliance values are `compliant`, `compliant_with_waivers`, `non_compliant`, `not_evaluated`. M2 report provenance is `sources[]` with `key`, `commit` and `workspace`. `diagnostic_counts` has `detected`, `exported`, `omitted`; `diagnostics_complete` is separate and per-record `details_complete` is independent. The M3 build wrapper's nullability and `graph_available` are derived wrapper facts. M2 does not emit a validation exit field or usage table for declared waivers.
- The eight released state rows in `docs/architecture/m2-report.md:7–16` are represented in BLD-02, including complete valid integrity with blocking error and complete evaluation followed by operational restitution failure. BLD-02 adds build-only stages. The operational row still suppresses the public graph. M2 collects waiver matching within the evaluator and keeps public selection bounded. The proposed internal waiver usage must be committed there without re-evaluating it.
- Retain 5 MiB/file including config, 100 MiB total, 10,000 files, depth 50 and M2's 1,000 selected diagnostics, 64 KiB/item and 16 MiB array. Retain all supported Linux/Windows/macOS and Python 3.11–3.14 profiles. The first suite rerun cannot certify future compatibility. NI-07 and BASE-07 supply the correct historical baseline comparison, subject to equal effective inputs and installed version fields.

M4 through M8 remain separate: no computed verification coverage, multi-repository selection, ApiScale exception, evidence applicability, historical reconstruction, suspect links or impact assessment belongs in the workbench. Versioned exchange data and a current-target comparison do not make a centralized or authoritative engineering workflow.

## 4. Phase B — Disposition of original findings

SR-nnn means M3-SR-nnn. Decision, requirement, case, use-case and component numbers retain their repository prefixes. Architecture filenames below are under `docs/architecture/` unless a different path is given. Criteria are proposed verification procedures, not runtime evidence. A row marked resolved assesses the original problem at specification level.

| Finding / original problem | Decisions and draft correction, with reviewed evidence | Independent assessment, criteria and corrective action | Disposition / blocks |
| --- | --- | --- | --- |
| SR-001 — Conflicting report/render owners and legacy allocation | D01/02/07/08/19/20/29/30/33. `architecture.md:8–19`, `components.yaml:21–25,52–114`, `m3-normalized-input.md:7–15`, ADR-009:20–21 and traceability:49–64 allocate CMP-004 restitution, CMP-007 generation and downstream roles. | REQ-016–023 were reallocated and REQ-020 now addresses UC-018. ADR-009 explicitly interprets ADR-003 as existing machine report output, with no second public engineering graph. NI-01/07 and BASE-01 cover boundaries. Keep descriptive trace references synchronized while addressing SR-002. | RESOLVED / No |
| SR-002 — Compound requirements and circular/restated oracles | D01–D51, especially D34/D48. `docs/verification/m3-acceptance-matrix.md:3–134`, `m3-traceability.md:49–74`, `tests/acceptance/m3.yaml:3–760`. Real criterion IDs and external oracle rows. | The matrix and cases have matching text links, and dozens of rows give outcomes. The logical conjunction is incomplete. Examples include TST-042/UI-01 never checking semantic grouping, sort or catalogue jump, TST-047/ST-A07 never checking waiver search or navigation, and TST-043/UI-06–08 never asserting saved/shareable graph state. Split or refine at observable obligation/subtest level, providing exact results and appropriate method. See sections 5–6. | PARTIALLY_RESOLVED / Yes |
| SR-003 — Unresolved 0.3 migration and command compatibility | D23/41/42. `m3-configuration.md:5–52,69–83` separates schema dispatch, mapping shape from portal semantics, validation before overrides, origin and migration. | CFG-A01–09 cover the principal version and invalid-option boundaries. The decision explicitly authorizes pinned M2 not recognizing 0.3. Keep CFG-A01's equivalence fixture equal in observed provenance, and add released-option parsing fixtures. Build stop/retained result issues belong to SR-005. | RESOLVED / No |
| SR-004 — No authoritative immutable input or matched-waiver fact | D12–16/19/24/38/40/45/50. `m3-normalized-input.md:15–46,52–58` defines checked commitment, allowed resource handoff and selected records, with evaluator-owned exact waiver usage. | Matches actual M2 policy working state and restitution gate. Complete evaluation requires definitive usage even if hygiene off or diagnostics omitted. NI-01–07 provide distinct isolation, usage, clipping and preservation checks. Resource processing and omission semantics still need the SR-008 and SR-006 corrections. | RESOLVED / No |
| SR-005 — Unspecified outcome combinations and result semantics | D16–18/23/42/43/44. `m3-build.md:11,17–40,42–73`, `m3-configuration.md:24`, `m3-output-publication.md:11–20`. Defines CLI, states, gates, recovery and wire fields. | BLD-04 only introduces BUILD_FAILURE on the branch without a verified new generation, yet cleanup failure can retain a verified new generation. An eligible-looking failure conflicts with BLD-02 and REQ-081. Common config rejection may either expose `invalid/1` or `not_run`, with no mandatory trigger or path for an independently interpretable portal section and invalid engineering options. Define a single transition table including result construction/cleanup failure, exact eligibility/reason vectors, early marked stages, and no trustworthy deployable decision on transport failure. Extend BLD-A02/05/06/08. | PARTIALLY_RESOLVED / Yes |
| SR-006 — False conclusions from clipped/unknown populations | D04/12–14/16–17/40/43/46/47. `m3-status.md:7–45,51–58`, `m3-normalized-input.md:34,46`. Mandatory independent counts, labels and conditional readiness are much clearer. | ST-A03 demands a whole-record omission without identifying any permissible record: ST-02 only allows exclusion of unauthorized operational fields, NI requires all available selected diagnostics including artifactless, and M2 has standard safe core fields. Specify exact record/field allowlists and eligibility of whole-record omissions, or test a detail-only omission and P=0. Specify what a negative diagnostic/facet result means for a scoped record population. See SR-013. | PARTIALLY_RESOLVED / Yes |
| SR-007 — Complete authored output versus categorical credential exclusion (Critical) | D07/24–25/31–32/40/43. `docs/planning/m3-decisions.md:397–403`, `m3-rendering.md:3`, `m3-output-publication.md:30`, `docs/requirements/m3.yaml:242–250`. D40 and the rendering rule preserve authored values and exclude incidental operational fields. | D40 settles owner intent, and SEC-01/06/07 are meaningful. REQ-089 still categorically says to exclude credentials, remotes and absolute paths, without the D40 qualification. A literal authored credential in an ADR body makes fidelity and that requirement mutually unsatisfiable. Baseline the agreed qualifier in REQ-089 and align REQ-079 with the applicable provenance boundary. Add explicit human disclosure/context authority tests across outputs. The fix applies an existing human choice. | PARTIALLY_RESOLVED / Yes |
| SR-008 — Unsafe or undefined rendering/resource edges | D15/24/40/45. `m3-rendering.md:7–11,17–22`, `m3-normalized-input.md:40–42`, `m3-configuration.md:40–44`. Controlled Markdown, confined raster reads, and source-link restrictions are strong progress. | NI permits deterministic processed bytes, rendering says exact authorized bytes and no metadata processing, and neither sets behavior for image references in workspace/import Markdown without an originating artifact file. Fix precedence for bytes and processing, choose an inert no-authorized-origin rule, and identify URI component/placeholder rules sufficiently to pin expected results. Extend SEC-02–05 to generated and interactive sinks, project-relative encoding, untrusted workspace preview, and inert external links. Resource provenance for release is SR2-002. | PARTIALLY_RESOLVED / Yes |
| SR-009 — Fundamental no-JS data and dashboard unspecified | D03–05/07/09/20/27/46. `m3-consultation.md:5–9,25`, `m3-status.md:5–23,56`. Exact static populations in both modes and mandatory unhideable indicators. | UI-01 and ST-A06 establish no-JS exhaustive authored fields and edges with diagnostic fallback and no fabricated graph. Extend the fixture to inspect static rules/policies/waiver populations explicitly under SR-002. Search controls and rich navigation have separate gaps under SR-013. | RESOLVED / No |
| SR-010 — Literal ID filenames cannot hold valid long IDs | D08/28–30/46. `m3-consultation.md:9,26`. SHA-256 ID-only route, physical-length safeguards, explicit collision failure and fixed fragments. | UI-02 distinguishes content changes from route identity, tests 308-byte IDs and injected collision. Observed M2 acceptance of long IDs stands. A documented host profile and controlled failure retain engineering validity. | RESOLVED / No |
| SR-011 — Stale resource mixing and hosting limits | D20/22/30/46. `m3-consultation.md:9–11,27`, `m3-output-publication.md:26,42`. Offline HTTP(S), both early and late checks, no-JS limits declared. | UI-03 and DET-03 supply a checkable failure behavior. Bootstrap must anchor its expected identity locally before accepting shards. Cache cases and asset-loading mechanics can be finalized in planning within the explicit page/resource guarantees. | RESOLVED / No |
| SR-012 — Ownership, concurrency and recovery invariants incomplete | D26/29/32/43/44. `m3-output-publication.md:7–20,36–39`, `m3-build.md:11,65,69`. Inventory, physical exclusion, preservation and fault boundaries are now required. | A fully valid tree from a different logical project passes the stated structural ownership checks. No compatibility condition ties verified prior project provenance to the authorized replacement, and project ID is optional. Recovery during destination authorization also conflicts with BLD-01's “inspect but not modify” unless explicitly ordered as prior transaction recovery. Define project/destination ownership or an explicit adoption rule, and stage and test recovery before any new transaction. Extend FS-01/03 for foreign compatible-looking output and a second invocation after an interruption. | PARTIALLY_RESOLVED / Yes |
| SR-013 — Search, filter and traversal not independently defined | D05/06/09–11/28/47. `m3-consultation.md:13–33`, `m3-status.md:29–45`. Normative query/ranking and graph traversal semantics. | UI-04 and UI-07 give real results. Mixed nonmatch/unknown/unavailable/not_applicable operands lack a complete output table; “false only if all applicable alternatives” is vacuous for zero applicable alternatives. Graph collapse with shared nodes, settings/save/share, contextual edge controls and the coordinated hierarchy/catalogue remain underspecified. Define contract and tests for each, including scoped incomplete diagnostic negatives, graph controls and hostile or private URL state. | PARTIALLY_RESOLVED / Yes |
| SR-014 — Undefined quality baselines and threshold gates | D27/28/34/48. `docs/verification/m3-quality.md:5–35`, `docs/verification/strategy.md:36–43`. Quality envelopes, reproducible workload categories, metrics and a hard preauthorization calibration gate. | QA-01–04/07 and BASE-04 are sufficient at this stage. Fix exact WCAG applicability checklist, browser versions, workload recipes, numeric metric thresholds and test environments in independently reviewed planning. Keep exemption and evidence review explicit. | RESOLVED / No |
| SR-015 — Undefined byte format and circular identity | D21/26/29/30/38/46/50. `m3-output-publication.md:22–26,40–42`, `m3-context-feedback.md:27,61`. Pre-render generation digest, separate on-disk inventory and operational manifest digest. | The dependency order is acyclic: semantic input → generation ID → child bytes → parents → inventory → manifest → operational digest. DET-01–03 and CT-06 give appropriate equality checks. Fix exact encoding vectors and dynamic digest-parent forest in planning. Resource provenance is a separate issue. | RESOLVED / No |
| SR-016 — Deployment lacked binding, trust and ordering | D17/31–32/40/43. `m3-output-publication.md:28–45`, `m3-build.md:71–73`, `docs/verification/strategy.md:40–43`. Immutable source/wheel/payload binding, least privilege and ordering now explicit. | CI-01–03 and BASE-05 exercise denial, stale jobs and rehearsal. Existing CI is evidence of released compatibility only. Provider implementation and isolated-host mechanics can follow; enforce denial even if host cannot safely preserve the old site. Correct failure state upstream per SR-005. | RESOLVED / No |
| SR-017 — Private logical workspace falsely implied origin isolation (Critical) | D02/22/30/35/37/38/41. `m3-workspace-identity.md:5–7,33–34`, `m3-configuration.md:32,46`. Valid explicit UUID, shared-origin trust, explicit local activation, no identity fallback. | WS-01/02 distinguish logical partition from hostile-origin isolation and preserve anonymous legacy consultation and valid diagnostic-mode continuity. No same-origin confidentiality guarantee is made. Expand WS-01 to explicitly check presentation of the trust notice before any private durable access, plus disabled and nonpersistent choices. | RESOLVED / No |
| SR-018 — Unsafe ingestion and unspecified degraded persistence | D24/28/35–37/48/49. `docs/verification/m3-quality.md:17–21,31–35`, `m3-workspace-identity.md:25–27`. Explicit pre-mutation bounds, strict input, atomic preview/commit and saved/pending/temporary/failed behavior. | QA-05/06 and WS-08/09 cover +1, duplicate keys, denied storage, migration, eviction and transaction failure. Numerical limits, UTF-8/shape vectors and recovery mechanisms are legitimate plan gates. Apply atomic semantics to the identity cases still open under SR-019. | RESOLVED / No |
| SR-019 — Mutable/immutable identities, backup and merge hazards | D35–39/41/48/49. `m3-workspace-identity.md:9–27,35–40`. Identity tuple, CAS, complete restore, controlled merge and immutable revisions. | Direct feedback import has no tombstone rule; only backup merge is expressly prevented from resurrecting an erased contribution. “May keep” permits delete without the minimal anti-resurrection reference before explicit full erasure. Canonical equality excludes “timestamp ordering” but leaves semantic optional timestamps and predecessor links unclear. Define deletion/reference and transitive consistency rules for every ingress, exact equality projection and same-representation re-export. Extend WS-04–09. Scope of disclosed bits within exact representations is SR-021. | PARTIALLY_RESOLVED / Yes |
| SR-020 — Per-target comparability and omission precedence unclear | D36/38/49/50. `m3-context-feedback.md:7–29,56–61`. Defined target keys/profile names, exact selectors and independent original/refreshed state. | “Unavailable if ... fingerprint insufficient” precedes “missing”, although an established absent current target cannot yield a fingerprint. Off and irrelevant evaluation must be determined at the exact M2 candidate/status scope even after target removal or applicability change. CT-01 removes mandatory description and compares null with empty without defining a schema-valid field. Define per-target decision tables and a valid optional-field fixture, e.g. absent versus empty body and a separately applicable typed null only where schema permits. | PARTIALLY_RESOLVED / Yes |
| SR-021 — Feedback round trip and authorization semantics | D01/02/36–39/49–51. `m3-context-feedback.md:25,31–50,62–66`, `m3-workspace-identity.md:15–19`. Fourteen stages, exact response revision, explicit external authority and independent reviewer records. | FB-01–05 cover older and out-of-order responses with no automatic work. An “original context” is a contribution field, but exports can omit it, and a reviewer handoff both preserves selected exact immutable originals and allows optional context selection. Dropping bytes under the existing revision ID violates immutable equality. Define mandatory correlation/original fields, optional disclosure and whether a further handoff uses a typed attributed projection or only exports exact complete selected revisions. Test two disclosure choices and downstream correlation without accidental private data. | PARTIALLY_RESOLVED / Yes |
| SR-022 — Phase gates, independent evidence and exact approvals | D31–34/43/48. `docs/verification/strategy.md:29–45`, `m3-acceptance-matrix.md:113,134`. Exact phase, revision and actor gates. | BASE-06/QA-07 distinguish missing, skipped and failed evidence from pass, block progression without applicable approval and separate official deployment. No runtime evidence required for this disposition. | RESOLVED / No |
| SR-023 — Future milestone allocation and risk alignment | D01/11/33/34. `architecture.md:8–19`, `docs/planning/roadmap.md:8–15`, `docs/risks/risks.yaml:38–61`. Future boundaries and named risk owners. | BASE-01/06/07 and retained future requirements establish no new authority. Add independently observable negative fixtures to SR-002's verification follow-up, including authored execution display versus inferred evidence verdict. | RESOLVED / No |
| SR-024 — Editorial and verification method defects | D21/31/32/34/39. `docs/requirements/m3.yaml:373–381`, `tests/acceptance/m3.yaml:524–568,590–606,717–760`, `docs/verification/strategy.md:1–9`. REQ-103 and TST-067 are corrected and three separate manual cases added. | CI-03 still mixes automated rehearsal with manual review and is a required reference from automated TST-063–065. BASE-04/05 and TST-074/075 exist. Link manual evidence as an explicit dependency or split the compound criterion. Earlier “pending lot 9” prose is stale. The residual method/editorial cleanup is nonblocking by itself; obligation-level evidence gaps remain SR-002. | PARTIALLY_RESOLVED / No |
| SR-025 — Preserve warning-only historical reference | D04/17/32/43. `m3-status.md:51`, `docs/verification/m3-acceptance-matrix.md:114`, `m3-build.md:19,33`. ST-A01/BASE-07 identify the real fixture and spell out gate meaning. | Phase A observed the exact 57 original warning objects at both baselines, exit 0 and non_compliant. The future gate remains a draft test oracle. No further specification correction for this observation. | RESOLVED / No |

Original disposition totals: **14 RESOLVED**, **11 PARTIALLY_RESOLVED**, **0 NOT_RESOLVED**, **0 REGRESSION_INTRODUCED**, **0 NOT_ASSESSABLE**. Ten original blockers remain: **SR-002, SR-005–008, SR-012–013 and SR-019–021**.

## 5. Phase C — Coverage of all 51 human decisions

Contract keys in this table are file stems under `docs/architecture/m3-*.md`. Quality, traceability and strategy are in `docs/verification/`. REQ, UC and CMP numbers refer to existing IDs. For D01–D39 the primary requirement's actual typed UC and CMP relationships are shown. For D40–D51 the cited related refinements and owners are assembled from those typed links and detailed contracts. “Represented” means that the main observable obligations are specified, with cross-cutting caveats in section 6. “Gap” identifies a missing behavioral or acceptance detail a baseline reviewer could not infer. Recorded scope choices and implementation mechanisms are different: UUID v4 and the digest-route scheme are draft technical choices consistent with the decision summaries. No approval was inferred for additional restrictions on disclosure or diagnostic availability.

| Decision | Requirements · UC · CMP | Contract and criteria | Coverage assessment |
| --- | --- | --- | --- |
| D01 Read-only workbench | 065/016 · 018 · 008/007 | portal, consultation, BASE-01, UI-01 | Represented. Verify machine consumers still have existing contracts via NI-07. BASE-01 observes source bytes and UI authority controls. |
| D02 Independent workspace | 066/099–103 · 022/023/024 · 009 | workspace-identity, context-feedback, WS-01/10, FB-01 | Represented for valid identity and offline operation. Handoff and optional disclosure gaps persist in SR-019/021. |
| D03 Hybrid navigation | 067 · 018 · 008 | consultation §Static, UI-01 | Gap. Unified/type catalogue and search exist, but explicit engineering domain navigation and separate workspace discovery lack expected routes/outcomes. |
| D04 Dashboard | 068/017 · 018 · 007/008 | status, ST-A01/02/04/06/08, UI-09 | Partial. Independent required indicators well specified. Dashboard widgets and artifact counts by context need direct positive tests, along with SR-006 omission rules. |
| D05 Unified and specialized catalogues | 069/018 · 018 · 007/008 | consultation, UI-01/05/09 | Gap. Fixtures do not pin specialized metadata, personal catalogue actions and persistence of customized columns. |
| D06 Search/facets | 070/018 · 018 · 008 | consultation, UI-04/05/09, ST-A05 | Partial. Ranking, query and tie oracles are real. Exact applicable fields/filter combinations and reset or personal facet semantics need independent cases. SR-013. |
| D07 Canonical detail | 071/019 · 018 · 007/008/009 | consultation, rendering, UI-01, SEC-01 | Partial. All type fields and normalized static data represented. Assert absent versus not applicable, separate personal actions, and lossless copy under D40. |
| D08 Stable identity routes | 072 · 018 · 007 | consultation, UI-02 | Represented. Digest fixed by exact ID and same fragments across changes. |
| D09 Bidirectional semantics | 073/019 · 019 · 007/008 | consultation, UI-01, ST-A05 | Gap. Exact static tuples and pagination covered. Semantic groups, related type/title/status, relationship-specific sort/filter and catalogue jump need contract/oracle. |
| D10 Progressive graph | 074/022 · 019 · 008 | consultation, UI-06/08, QA-02 | Partial. Root/depth/filter bounds and equivalent text defined. Collapse over shared nodes, settings save/share and recenter/focus checks incomplete. |
| D11 Decomposition | 075/022 · 019 · 008 | consultation, UI-07/08 | Partial. Direction, unique diamond totals and no synthetic edges established. Coordinated hierarchy/graph/catalogue, depth and expansion on shared descendants need cases. |
| D12 Diagnostic explorer | 076/021 · 020 · 004/007/008 | status, normalized-input, NI-05, ST-A01/03/04 | Gap. Counts and availability have fixtures, but across mandated dimensions search/filter/group/sort, scoped copy/export, and personal/contextual actions lack independent assertions. |
| D13 Rule/policy explorer | 077 · 020 · 003/007/008 | status, ST-A01/02/04, CT-03 | Partial. Catalogue, row semantics and settings named. Verify exact 43/15 memberships, contexts/default/explicit override, zero population and diagnostic joins. |
| D14 Waiver explorer | 078 · 020 · 003/007/008 | normalized-input, status, NI-03/04, ST-A02/07, CT-03 | Partial. Exact usage and severity covered. Search/filter/navigation and hygiene versus waived drill-down missing independent oracle. |
| D15 Provenance/source links | 079/020 · 018 · 002/007/008 | rendering, status, SEC-05, ST-A08 | Partial. Dirty label and allowed links addressed. Define exact encoding and unauthored exclusions plus copy and moved path/location behavior. SR-007/008. |
| D16 Adaptive generation | 080/016 · 017 · 007 | build, normalized-input, BLD-A01–03, NI-02, FS-04 | Partial. Valid blocking graph and diagnostic-only lack of graph correct. Configuration stop/qualified activation matrix must be unique. SR-005. |
| D17 Publication policy | 081 · 021 · 001/007 | build, output-publication, BLD-A04, SEC-07, CI-01 | Partial. Three policies and cleanliness are clear. A failed stage with verified active bytes exposes an eligibility contradiction. SR-005. |
| D18 Generation-oriented CLI | 082/023 · 017 · 001/007 | build, BLD-A01–08, NI-07 | Partial. CLI, gate exit and transport approach explicit. Fix retained result for config rejection and post-activation failure. |
| D19 Dedicated single-run input | 083 · 017 · 002/003/004/007 | normalized-input, NI-01–07 | Represented. No independent reads/resolution/evaluation, immutable commitment and qualified selected population. |
| D20 Static enhancement | 084/016 · 017 · 007 | consultation, portal, UI-01/03, ST-A06 | Represented. Add static view-by-view assertions and externally offline JS resource tests. |
| D21 Stack/packaging | 085 · 017 · 007 | portal, output-publication, BASE-02/03, DET-01 | Represented. Python, HTML/CSS and bundled modular TypeScript explicit. Wheel asset inventory, build toolchain and dependencies are plan gates. |
| D22 Offline HTTP | 086 · 017 · 007 | consultation, workspace-identity, UI-03, BASE-02/03, QA-06 | Represented. Test local HTTP without external internet and define insecure-context support in plan without changing approved feature availability. |
| D23 Integrated config | 087 · 017 · 001/002/007 | configuration, CFG-A01–09 | Represented for compatibility/override scope. See D42 and pending result classification in D43. |
| D24 Safe rich Markdown | 088 · 017 · 007/008/009 | rendering, SEC-02–06, QA-05 | Partial. Controlled features and denied sinks explicit. Resolve resource byte/profile and all-mode workspace image behavior. |
| D25 Data exposure | 089 · 017 · 007 | rendering, status, SEC-01/06/07, ST-A03 | Gap. REQ-089 contradicts D40 and omission fixtures lack authorized type. SR-006/007. |
| D26 Managed replacement | 090 · 017 · 007 | output-publication, FS-01–04, BLD-A05 | Partial. Ownership/recovery need foreign-tree and prior-transaction decisions. |
| D27 Responsive accessibility | 091 · 018 · 007/008/009 | consultation, quality, QA-01/02/07, BASE-04 | Represented. Approved scope includes real mobile workflows and language preservation. Test UI/authored language and mobile annotation/user paths separately under SR-002. |
| D28 Bounded progressive work | 092 · 019 · 007/008 | consultation, quality, UI-08, QA-03–06 | Represented for resource separation. Numeric budgets are plan gates. Count precision depends on the specified populations and interaction fixes. |
| D29 Determinism | 093 · 017 · 007 | output-publication, DET-01–03 | Represented. Acyclic digests and semantic equality defined, operating-system evidence later. |
| D30 Relocation and mixed generations | 094 · 021 · 007/008/010 | consultation, output-publication, workspace-identity, UI-02/03, DET-03, WS-01 | Represented. Minimal host defined. Arbitrary static page atomicity expressly outside D46. |
| D31 Automated verification/publication | 095/023 · 021 · 010/001/007 | output-publication, build, CI-01–03, BLD-A06/08, BASE-05 | Represented, conditional on corrected upstream status/authorization and exact dependency evidence. |
| D32 Project self-hosting | 096/023 · 021 · 010/001/007 | output-publication, CI-01–03, BASE-05/07 | Partial. Official gate explicit. Add published resource provenance rules and direct installed candidate self-project consultation result. SR2-002. |
| D33 Scope boundaries | 097 · 025 · 010 | architecture, normalized-input, BASE-01/06/07, NI-07, CFG-A08/09 | Represented. Add executable absence checks for forbidden derived conclusions. |
| D34 Independent layered acceptance | 098 · 025 · 010 | strategy, quality, BASE-03–07, QA-07 | Partial. Governance clear. Current criterion coverage, method and ownership trace remain SR-002/024. |
| D35 Review organization | 099 · 022 · 009 | workspace-identity, WS-01–03, UI-09 | Represented for independent progress and stable project identity. Add preferences/favorites and retained refs across absence tests. Group persistence gap under SR2-001. |
| D36 Structured annotations | 100 · 023 · 009 | workspace-identity, context-feedback, WS-07/10, CT-02, BASE-08 | Partial. Supported type/target association and lifecycle prose exist. Test all valid target kinds, secondaries and proposal fields, including no official ID. |
| D37 Local persistence/exchange | 101 · 023 · 009 | workspace-identity, quality, WS-04–09, QA-05/06 | Partial. Reject/atomic protections specified. Direct import resurrection and exact equality behaviors unresolved. SR-019. |
| D38 Annotation provenance | 102 · 023 · 009 | context-feedback, CT-01–06 | Partial. Versioned scope and immutable original clear. Missing/unavailable precedence, valid vectors and disclosure effects unresolved. |
| D39 Feedback and handoff | 103 · 024 · 009 | workspace, context-feedback, FB-01–05, BASE-08 | Partial. Authority/correlation defined. Exact selective disclosure and durable grouping/package filtering incomplete. |
| D40 Authored fidelity and confidentiality | 071/088/089/096 · 017/018/021 · 007/008/009/010 | rendering, output-publication, SEC-01/06/07, CI-02 | Gap. Controlling requirement needs explicit D40 qualifier. |
| D41 Browser trust/project identity | 066/087/094/099 · 017/021–023 · 001/002/007–010 | workspace-identity, configuration, WS-01/02, CFG-A07 | Represented. Distinct origins for mutually untrusted applications; valid-ID and no-ID paths observable. Add notice/activation checks. |
| D42 Config versioning | 087/082 · 017 · 001/002/007 | configuration, CFG-A01–09 | Represented for legacy/0.3 parsing, projection and precedence. Exact common rejection envelope under D43 remains open. |
| D43 Outcomes and deployment control | 080–082/095/096 · 017/021 · 001/007/010 | build, output-publication, BLD-A01–08, CI-01/02 | Gap. Completed vs verified staging vs activation vs failure and eligibility must be reconciled, including independently valid options on invalid engineering. |
| D44 Recovery and protected outputs | 090/093 · 017 · 007 | output-publication, FS-01–04, BLD-A05 | Gap. Explicit authorized replacement compatibility and post-crash restart contract required. |
| D45 Rendering/resources | 079/083/088/089 · 017/018 · 001–004/007–009 as applicable | rendering, normalized-input, SEC-02–05, NI-06 | Partial. Reconcile resource byte processing and non-artifact origins, and distinguish release resource inputs from Git provenance. |
| D46 Static/host semantics | 067/071/073/084/094 · 017–019/021 · 007/008/009/010 | consultation, status, UI-01–03, ST-A06 | Represented. Add direct static rules/waiver and artifactless checks. |
| D47 Search/traversal | 069/070/073–075/092 · 018/019 · 007/008 | consultation, UI-04–09 | Gap. Complete five-state filter semantics, graph controls and refined verification. |
| D48 Quality/protection | 091/092/098/101 · 018/019/023/025 · 007–010 | quality, QA-01–07, BASE-04 | Represented at specification level. Every mandatory numeric budget/protection threshold requires separate reviewed approval before implementation authorization. |
| D49 Version/merge | 099–103 · 022–024 · 009 | workspace-identity, WS-03–09 | Gap. Define anti-resurrection/equality for all ingress and expected references after user erasure, restore or merge. |
| D50 Target-specific context | 100/102 · 023 · 009 | context-feedback, CT-01–06 | Gap. Contradictory comparison precedence and invalid field fixture. Set target evidence and determine profile-scope omission. |
| D51 Bidirectional correlation | 103/101/102 · 023/024 · 009 | context-feedback, FB-01–05 | Partial. Ordering, correlation and opt-in transfer covered. Define safe exact context and optional private review disclosure at each hop. |

Actors represent all required human disciplines, external stakeholders and an AI coding agent. UC-021 links a release engineer and coding agent, with automated CI and the designated privileged process described separately in the CI contract. UC-023 and UC-024 are supplemented by the 14-step normative flow. Declaring the automation/approval actors in typed traces and spelling out the revision-controlled preconditions for each phase would improve obligation audits. Do this as part of SR-002 where a workflow is missing a check. Human transfer, personal dispositions, external Git authorization and official publication remain separately observable.

## 6. Requirement and criterion quality

The original eight umbrella requirements have credible refinement links. REQ-016/084 test static rendering in both modes. REQ-017/068 require mandatory independent flags. REQ-018/069/070 preserve ID/title and filter behavior but need exact per-type fields and facets. REQ-019/071–073 span static locations, URLs and contextual drill-down. REQ-020/079 now have single-source consultation allocation. REQ-021/076 need population-sensitive diagnostics tests. REQ-022/074–075 separate general graphs and hierarchy. REQ-023/082/094–096 cover CLI, hosting, and CIs with corrections under SR-005 and SR2-002. The compound structure is acceptable only if independently failing clauses have normative refinements and identifiers. Split REQ-070, 073–078, 089, 101–103 into such clauses or add criterion-level traced subcases, including failure states.

I checked each criterion's definition, trace, prerequisites, independent result, failure isolation and appropriate boundary coverage. The mechanical check found **no broken or missing reciprocal criterion ID references**. Tests route to substantive source rows, so the reference chain is generally noncircular. What remains is **semantic traceability**. A trace saying “REQ-073” cannot establish that the linked condition measures every part of REQ-073. Many IDs are small suites whose rows lack independently identified outcomes for each scenario. This audit classifies oracle quality, not test results. “Usable” means a specification-level oracle is possible while the full fixture, numerical budget or harness can be supplied later.

| Criterion | Independent oracle assessment |
| --- | --- |
| NI-01 | Usable. Count evaluator/restitution calls and deny direct generator reads, with producer mutation after commitment. |
| NI-02 | Usable. Requires two separately recorded scenarios for qualified blocking graph and restitution failure. |
| NI-03 | Usable. Exact A/B usage and no reconstructed diagnostic in both clipping variants. |
| NI-04 | Usable. Distinguish reliable unknown facts during interruption and rejection of corrupt completed handoff. |
| NI-05 | Partial. Arithmetic is independent. Specify a valid omission field/record under D40 and independent correct visible records. |
| NI-06 | Usable for byte handoff and unauthorized sibling. Add processed-versus-raw result under SR-008. |
| NI-07 | Usable. Pin shared effective inputs and exact allowed version-field differences. |
| CFG-A01 | Usable if the fixture holds observed HEAD and cleanliness equal across equivalent config variants. |
| CFG-A02 | Usable. Three distinct version/shape negatives and stable code. |
| CFG-A03 | Usable. Make independent subcases for bogus value and unknown key in addition to combined fixture. |
| CFG-A04 | Partial. Good invalid fixture set. Build's exact retained validation envelope depends on SR-005. |
| CFG-A05 | Usable. Override and unchanged source assertions cover explicit false and inherited defaults if separated. |
| CFG-A06 | Usable. Invalid overridden settings, explicit invalid UUID and parse failure have distinct outcomes. |
| CFG-A07 | Usable. Verify valid-ID rename, absent ID, and no origin/path inference separately. |
| CFG-A08 | Usable. Assert absence of Git and project reads with an instrumented fixture. |
| CFG-A09 | Usable. Pin whitespace bytes, counted nesting depth and over-limit codes in planning. |
| BLD-A01 | Usable. Four outcomes with explicit clean settings. Assert authored graph present in blocking case. |
| BLD-A02 | Partial. Define invalid common configuration versus independently interpretable portal settings and exact subprocess/result tuple before executing. |
| BLD-A03 | Usable for four injected boundary rows. Assert reliable fields precisely and add incomplete restitution failure variant. |
| BLD-A04 | Partial. Truth-table method is sound. Add activated-but-failed row and expected failure reasons. |
| BLD-A05 | Partial. Four useful scenarios. Refine verified activation then failed cleanup and recovery on the next invocation. |
| BLD-A06 | Usable for transport. Distinguish before-first-byte recoverable serialization/build-result failure from unavailable transport. |
| BLD-A07 | Usable. Independently assert usage vs help vs parsed text/JSON output. |
| BLD-A08 | Usable for consumer denial. Add a well-formed verified-but-failed envelope to control semantic eligibility. |
| ST-A01 | Usable. Released warning-only fixture confirmed independently here. |
| ST-A02 | Usable. Distinct severity, waived outcome, summary and blocking fields. |
| ST-A03 | Partial. Counts are precise. Whole-record omission lacks admissible example. |
| ST-A04 | Usable for a post-config input rejection. State exact graph/rows and no synthetic cleanliness. |
| ST-A05 | Usable. Query/index failure, complete empty and zero edges differ. |
| ST-A06 | Usable. Include no-JS pages and stored preferences in separate checks. |
| ST-A07 | Usable for authoritative usage/rationale only. Does not verify waiver explorer search and navigation. |
| ST-A08 | Partial. Supply generated allowed unknown case and expected conditional qualifier plus delivery gate facts. |
| SEC-01 | Partial. Clear dual canary method once REQ-089 matches D40. Specify export and search/copy surfaces independently. |
| SEC-02 | Usable as a safety suite, with one result per sink and validation/copy parity. |
| SEC-03 | Usable basic positive/negative fixture. Assert exact own-origin reference, media type and fallback reason. |
| SEC-04 | Usable subject to approved numerical limits. Separate expected omission from unexpected operational read failure. |
| SEC-05 | Partial. Source-link safety overall clear. Pin escaping, expected absolute URL and no dirty file/line precision claim. |
| SEC-06 | Usable for independent preview, private output exclusion and identical engineering tree. |
| SEC-07 | Usable. Technical success and actual disclosure denial with retained previous site. |
| UI-01 | Partial. Specific static membership check. Add diagnostics/rules/waivers and semantic/direct-navigation assertions. |
| UI-02 | Usable. Compute the expected 308-byte synthetic ID digest before running candidate, including collision guard. |
| UI-03 | Usable. Independent expected direct navigation and late-generation refusal without false zero. Add first-load mismatch. |
| UI-04 | Usable. Concrete rank and Unicode casefold fixture with exact hits. Add reset and sorting/null cases. |
| UI-05 | Partial. Concrete OR/AND positive but unresolved mixed-state outcome and private filter/share semantics. |
| UI-06 | Usable for stated BFS set and edge semantics. Missing shared-node collapse, safe URL and saved settings. |
| UI-07 | Usable for diamond identity and unique counts. Missing coordinated-view controls and re-centering. |
| UI-08 | Usable. Separate full-known omission count and interrupted unknown remainder. |
| UI-09 | Usable. Good distinct saved-view/list behavior. Replace “column customization cannot hide status” with mandatory status remains independently visible and prove column persistence separately. |
| FS-01 | Partial. Concrete protected/unmanaged cases, missing foreign structure-valid project tree and alias escape fixtures. |
| FS-02 | Usable. Independently establish exact unchanged input population and Git cleanliness. |
| FS-03 | Partial. Several outcomes are only as definite as the recovery table. Identify fault checkpoints, observable stages and subsequent invocation behavior. |
| FS-04 | Usable. Mode transitions and generation fingerprints against independently enumerated inventories. |
| DET-01 | Usable, with exact equal observed Git facts, approved resources and packaged assets in both modes. |
| DET-02 | Usable. Precise equality/inequality controls. Pin canonical literals in plan. |
| DET-03 | Usable if split across staged tree, release consumer and late browser shard, with separate expected denial. |
| CI-01 | Usable. Bind retention to verified generation and preserve official site in each denial. |
| CI-02 | Usable trust/ordering oracle. Fixture is inert and uses external isolated deployment authority. |
| CI-03 | Partial. Scope “accepted payload” for rehearsal, and split immutable dependency/manual permissions from automated serve/rehearsal results. |
| QA-01 | Usable after plan enumerates critical flows and exact applicable WCAG clauses. |
| QA-02 | Usable for bounded representative layout/device tests. Fix browser and zoom profiles in approved plan. |
| QA-03 | Usable gated metric oracle. All numerical limits and statistical methods approved before authorization. |
| QA-04 | Usable. Different failure category for build exhaustion and runtime processing bound. |
| QA-05 | Usable gated oracle. Specify byte/depth/entity/reference/text/budget counting independently and at +1. |
| QA-06 | Usable. Durable state, pending recoverable state and observed loss independently asserted. |
| QA-07 | Usable. Missing evidence and exceeded budget are observable and cannot be called pass. |
| WS-01 | Usable for partition vs same-origin boundary, insufficient by itself for notice-before-access and explicitly disabled/temporary behavior. |
| WS-02 | Usable. Independently exercise valid ID, absent legacy ID and invalid/undetermined identity using allowed build paths. |
| WS-03 | Usable. Per-list progress and preserved identities differ from reevaluated membership. |
| WS-04 | Partial. Add filtered/omitted context equality, precursor metadata rules and downstream handoff preservation. |
| WS-05 | Usable for listed entities and restore vs merge. Include separately persisted group and receipt metadata once defined. |
| WS-06 | Partial. Exact keep/use/cancel outputs stated. “Both” needs a concrete linked entity graph and expected immutable refs, originated ID and remap. |
| WS-07 | Partial. Replaying a direct feedback package after deletion is untested and no rule covers it. |
| WS-08 | Usable. Optimistic token race, changed confirmation and transaction atomicity specified. |
| WS-09 | Usable grouped negatives if individual failure, state retention and reason are logged separately. |
| WS-10 | Partial. Requires valid fixture for each applicable type/target combination and explicit selective original context. |
| CT-01 | Partial. Required description cannot be removed in a valid graph, and null versus empty needs a valid applicable profile fixture. |
| CT-02 | Usable for exact directed edge disappearance and whole-array compare. Add graph fixture with both endpoints retained after edge changes. |
| CT-03 | Usable. Definitions/settings and declaration/usage each get one isolated change. |
| CT-04 | Partial. Distinguish disabled at a known applicable scope from unavailable identity/target, then truth-table diagnostic absence. |
| CT-05 | Partial. Unknown profile and unrelated clipping useful. Make original fingerprints deliberately omitted and current target provably absent to resolve precedence. |
| CT-06 | Usable vector design. Golden literal hashes required as plan output, not computed by implementation under test. |
| FB-01 | Usable for full round trip and authority, subject to SR-021 definition of disclosed exact records. |
| FB-02 | Usable. Explicit correlation transition, wrong revision/project, deleted target. |
| FB-03 | Usable. Contradictory reviewer data and replay never become a disposition authority. |
| FB-04 | Partial. Private unrelated note excluded, but there is no oracle for suppressing context inside a selected original revision with unchanged identity. |
| FB-05 | Usable. New context, unchanged progress/disposition and no outcome inferred from external refs. |
| BASE-01 | Usable. Before/after byte and Git checks independent of application; explicitly exercise no authority actions. |
| BASE-02 | Usable. Installed wheel, local requirements and prepackaged assets, no Node or external access. |
| BASE-03 | Usable manual inventory and dependency/host review with recorded dispositions. |
| BASE-04 | Usable independent device/assistive technology procedure after plan fixes its matrix. |
| BASE-05 | Usable manual check of trusted deployment boundary and authorization record. |
| BASE-06 | Usable governance evidence check, exact revisions and failures retained by type. |
| BASE-07 | Usable. Released counts now reproduced. Candidate M3 comparison must use identical input fixture, not compare unrelated HEADs as identical bytes. |
| BASE-08 | Partial. Add receipt/group persistence and define exact search/sort results with identical revisions arriving in two packages. |

QA-01 has manual evidence even when referenced from an automated umbrella. CI-03 currently mixes inspection and observed automation in the same row. Keep evidence for each mandatory subcase separately attributable, including independent implementation inspection and manual device coverage. A successful umbrella exit or absent test evidence cannot close a failed, skipped or unexecuted obligation.

## 7. Cross-contract consistency assessment

### Configuration, evaluation and build delivery

The 0.3 engineering projection is feasible with the current 0.2 schema and version-first dispatch, provided the common mapping/version/limits precede interpretation and validation/policies ignore only portal semantic errors. This is compatible with D42 and the retained release commands. BLD-02 correctly distinguishes normally invalid integrity from fatal input I/O and from post-evaluation restitution failure. The matrix must go one step further and specify whether the early common-stage computation itself must establish an M2-shaped validation rejection and, if so, which reliable fields are available. An authorized destination can only be modified after a successfully verified staging transaction or explicitly classified recovery of an existing interrupted transaction.

A consistent eligibility rule must deny every status failure even when active bytes remain verified and M2 validation exited 0. Whether no trusted decision exists after transport failure is observable separately from the retained bytes. The table must distinguish stage failure, parsed rejection and terminal delivery failure before a JSON Schema can encode them. This is about contradictory output semantics, and can be fixed without changing release M2 state names. See SR-005/012.

### Security, disclosure and operation

D40 resolves the policy choice in favor of exact authorized authored content and separate human disclosure responsibility; the current requirement text does not implement that choice faithfully. The allowed surface rule should cover rendered HTML, normalized data, JSON shards, search indexes, copies, exported diagnostics, manifest/paths, resource bytes and operational reports with deliberate field/record scopes. Require human authorization for the audience/destination and the exact verified asset tree, independent of validation and build success. Static host security is external. No assumption of external content redaction, authenticated declared reviewers or automatic network evaluation is needed.

D41's origin limitation is explicit. Project UUID v4 is descriptive identity. Trust acceptance does not isolate applications within an origin, and a malicious same-origin app is outside the logical partition guarantee. Define individual notices and durable storage transitions in the plan while retaining verified project association rules. Neither no-ID consultation nor temporary mode can provide a same-origin privacy boundary by itself.

The rendering contract has an implementable core with separate safe encoding, type-checked inert data, authorized image reads and explicit external navigation. Reconcile processing, references without a source path, and stable canonical refs before authorization. Cryptographic digests are integrity/identity evidence, not authentication. CSP and dependency pinning are defense in depth; security cannot depend solely on host-specific headers. Imported workspace data must satisfy preparse bounds, shape and semantics before persistent mutation. Authorization and engineering instructions travel independently of stakeholder content.

### Portal, deterministic bytes and output safety

Fixed digest routes are feasible and solve the released long-ID counterexample while preserving identity. The exhaustive accessible HTML obligation is explicit. The pre-render generation ID is independent of every rendered file and can be embedded in shards. Shard content hashes may flow child-to-parent as an acyclic resource dependency. The content fingerprint omits the manifest; the manifest digest appears in the operational build result only. Thus no self-reference is necessary. A fixed bootstrap or other locally anchored compatible descriptor can refuse stale resources. That guarantees compatibility inside an interactive page, not atomic consistency across two independently cached no-JS navigations, which D46 expressly excludes. Exact canonical golden outputs, host feature baseline and lazy loading partition may be technical design work once remaining product semantics are closed.

D47 needs a complete data-state algebra, separate from boolean filters over deliberately complete facts. A concrete query that selects “no warning” must not include a row as a confirmed match when some relevant diagnostic data was omitted. Outputs for mixed no-match/not-applicable/unavailable need a unique precedence and counters. Graph reachability order and repeated identity semantics are concrete. Shared-root collapse, save/link and catalogue coordination lack independent outcomes. No related-edge expansion may emit an inferred relationship or general impact judgment.

A complete valid prior manifest establishes managed form, not authorization to replace content for a different project. A held overlapping lock cannot make a foreign-output project decision or older interrupted cleanup safe by itself. Specify physical compatibility and recovery ordering, then defer exact per-OS primitives and durable step mechanics. Filesystem outcome still does not determine hosting deployment. Deployment gate requires separate authorizations and actual content verification, on an isolated rehearsal target before official publication.

### Workspace and contextual feedback

Working annotations, immutable exported revisions, package metadata and responses have different identities. Canonicalizing a record to compare duplicate imports is compatible with preserving immutable semantic content; it is incompatible with removing an optional field while claiming the same immutable representation. A restored workspace can regain an earlier state on explicit replacement; a merge and a selective import must each state whether a deletion reference defeats reintroduction. Transaction-token revalidation is sound for same-storage-context concurrent state, and final confirmation governs changed effects. Backup/merge/export equality, erasure and response correlation require explicit treatment of group and receipt metadata independently of original evidence.

For absence, an identified authoritative population and comparable identity matter more than existence of a current fingerprint. Define the intended absence check before demanding the fingerprint of a nonexistent current target. Unknown profile and unrelated clipped population need separate outcomes. Original provenance and refreshed personal review stay independent. Human and AI recipients consume an external nonauthoritative handoff. Changes to checkout, target fingerprint or diagnostic membership never create an authoritative resolution. A declared response or PR reference has no independent authority.

### Acceptance quality and remaining gates

Quality design now includes representative workflows, controlled workloads, metric definitions, failure outcomes, explicit exception handling and required numerical approval before implementation authorization. Deferring measured thresholds, fixture mechanics, tool choices and exact platform matrix to independently reviewed planning is legitimate. Deferring rule/category semantics, approval-state contradictions, comparison precedence and immutable disclosure semantics is not. Release acceptance requires actual observations on the candidate and individual criterion dispositions tied to revisions, plus independent review. Historical evidence and this Linux rerun are M1/M2 evidence only.

## 8. Phase E — New findings

### M3-SR2-001 — Major — Durable workspace model loses handoff groups and receipt membership

- **References** — `docs/architecture/m3-workspace.md:7`; `m3-workspace-identity.md:11–23`; `docs/verification/m3-acceptance-matrix.md:115` (BASE-08); `m3-context-feedback.md:40–50`. D35/D37/D39/D49/D51, REQ-099/101/103, UC-022–024, CMP-009, WS-04/05, FB-01 and BASE-08.
- **Problem and counterexample** — The new closed logical workspace shape declares no handoff groups or package receipt membership, even though the workspace contract requires retained stable group identity and filter-by-package. Import exact revision R in packages P1 and P2. Deduplication correctly creates one immutable R. After reopening, a conforming backup containing only the listed fields cannot reconstruct that R should be found under both package filters. A group G formed from R has nowhere to persist in that closed shape either.
- **Consequence** — A nominally complete backup or merge can silently lose personal organization or receipts while keeping original content. Putting package IDs in immutable original data would instead cause false conflicts.
- **Correction** — Define persisted personal group records and receipt-to-revision associations or another explicit durable equivalent, independent of immutable contribution equality. Specify their applicable restore, merge, delete and reference behavior. Keep recipient-local associations out of generated engineering files and unselected portable output.
- **Independent criterion** — Import R via P1/P2 twice, create G containing R and a second revision, close/reopen and restore a backup onto a different browser. Assert one immutable R, local package queries find it under both IDs, exactly one G with its two identities, and selective feedback export contains no unrelated receipts/groups. Merge with a second workspace and assert no duplicates or silent group loss.
- **Human arbitration** — No if preserving the existing group/package features. Needed only if reducing their observable scope.
- **Blocks approval** — Yes. This finding concerns newly closed fields for distinct personal entities, separate from SR-019's identity/merge rules and SR-021's disclosure and correlation.

### M3-SR2-002 — Major — Authorized media can vary under the same clean Git provenance

- **References** — `docs/architecture/m3-rendering.md:11`; `m3-normalized-input.md:40–42`; `m3-output-publication.md:24–30`; `m3-status.md:20–23`; released `docs/architecture/m1-local-input.md:7–16`. D15/D29/D32/D40/D43/D45, REQ-079/085/089/093/096, UC-017/018/021, CMP-002/007/010, SEC-05/DET-01/CI-02.
- **Problem and counterexample** — M3 introduces explicitly referenced source-root media that are independent of engineering artifact discovery. The resource rules do not require them to be tracked or record whether their bytes are from the advertised commit. A referenced allowlisted PNG that is ignored and untracked can change under the same clean Git observation. A public release can therefore describe clean source provenance and bind the actual verified payload while the accepted source commit and approved wheel cannot reproduce a visually substantive input on their own. Payload authorization mitigates stale or substituted deployment; it cannot establish that those bytes came from Git.
- **Observed supporting probe** — In a disposable clone, `git check-ignore -v build/review-image.png` identified `.gitignore:11:build/`. I wrote two different valid 1×1 PNG byte sequences at that ignored path with digests `c47dd9465c00e9a0c8b85e9ea58d3034a0d23b9cf926113602f3460752a4eb96` and `b1ff9c8ea3a780bad09b346c423d2d0e46815926879b18e841d928376a946640`. Both installed M2 validation runs exited 0 with identical report bytes and clean provenance, also identical to the exact corrected report. The PNGs were controls for the Git-observation premise. They were not collected or rendered by M3. [Probe A](m3-review-evidence/round-2/ignored-png-0.json) · [Probe B](m3-review-evidence/round-2/ignored-png-255.json)
- **Correction** — Define resource provenance independently of engineering Git cleanliness, and the trusted official release input policy. Preserve the existing D43 validated/clean technical predicate. Require the official path to establish committed resource bytes at the approved revision or explicitly pin and authorize supplemental resource inputs, with trace and rebuild evidence. Never claim a clean HEAD proves the provenance of independently collected media.
- **Independent criterion** — Given one committed image and an independently allowed ignored image, vary only the latter. Assert M2 validation and Git facts unchanged, generation/content identities differ when included, and the release stage refuses to assert Git-only reproduction. Verify that only the policy-authorized immutable resource set can yield a rehearsal eligible for official authorization.
- **Human arbitration** — No if the policy records and binds the supplementary inputs without changing local capability or technical eligibility. Required if the owner chooses a stronger tracked-only rule that restricts approved local functionality or changes the D43 gate.
- **Blocks approval** — Yes. This is a new release provenance gap across authorized resources and CI. The byte-identity algorithm from SR-015 already accounts for resource bytes, and does not resolve source provenance.

New finding totals: **0 Critical, 2 Major, 0 Minor, 0 Observation**.

## 9. Phase D — Remaining design choices and gates

Each active item from `docs/planning/m3-open-questions.md` is addressed below. Where one line bundles design decisions and evidence, each piece is classified at its appropriate gate. “Plan” means an independently reviewed deliverable before implementation authorization. Positive/negative fixture files may be deferred only if their substantive expected behavior is already pinned.

| Source item | Classification | Minimum remaining deliverable or correction |
| --- | --- | --- |
| Line 7, released exact corrected validation | ACCEPTANCE_EVIDENCE | Specification-stage evidence completed here. Retain the report, outputs, approved baseline identities and dependency provenance. Later rerun for the corrected approval candidate. |
| Line 8, second independent review | ACCEPTANCE_EVIDENCE | Completed on the named SHA, including Phase B–E and structural audit. Re-review changed blocker resolutions before approval. |
| Line 9, blockers and human approval | SPECIFICATION_BLOCKER | Resolve the 12 blockers and record a new independently assessed baseline before requesting approval. Owner approval is a separate action. |
| Line 13, config 0.3 machine schema and semantic validator | IMPLEMENTATION_PLAN_DELIVERABLE | Translate agreed shape, version dispatch and option domains into exact schema, fixtures and validation sequence. Build rejection classification in SR-005 remains specification baseline work. |
| Line 13, build 0.1 schema | SPECIFICATION_BLOCKER for states; IMPLEMENTATION_PLAN_DELIVERABLE for encoding | Stage/terminal status, nullable facts, activated-but-failed eligibility and reasons must be unique before approval. Formal schema and literal fixtures follow at plan gate. |
| Line 13, manifest and portal presentation schemas | IMPLEMENTATION_PLAN_DELIVERABLE | Formal encoding and exact schemas can be later. Destination compatibility, omission/allowlist scope and user-visible mixed/partial behavior are already required normative behavior (SR-006/012). |
| Line 13, workspace and exchange schemas | SPECIFICATION_BLOCKER for logical semantics; IMPLEMENTATION_PLAN_DELIVERABLE for exact encoding | Fix entity/reference graph, durable group/receipt membership, deletion, equality, selective disclosure and correlation first. Define exchange schema and strict validation vectors in the plan. |
| Line 14, library and toolchain choices | IMPLEMENTATION_DETAIL for selection; IMPLEMENTATION_PLAN_DELIVERABLE for review | Select exact relevant library/toolchain versions. Plan approval includes dependency safety, licensing, accessibility and reproducibility. No new required runtime service or general framework. |
| Line 15, confinement, locking and crash durability | IMPLEMENTATION_PLAN_DELIVERABLE | Determine portable primitives and failure injection. Compatibility, scope of recovery, protected bytes and independently observable state phase rules are specification blockers under SR-005/012. |
| Line 16, exact search fields | SPECIFICATION_BLOCKER for inclusion/completeness; IMPLEMENTATION_PLAN_DELIVERABLE for exhaustive schema-derived table | Specify which user-facing field classes and states participate, precise query/facet/ordering rules, saved and URL coverage, and associated control behavior. Enumerating unchanged schema fields as a definitive table can then follow. |
| Line 16, selector profiles and canonical digest literals | SPECIFICATION_BLOCKER for comparison precedence; IMPLEMENTATION_PLAN_DELIVERABLE for full profile/fixture encoding | Fix selectors' target identities, deletion/absence evidence and enabled/applicable scope. Golden serialized inputs, escaping and hashes can be derived independently during plan. |
| Line 16, pagination and URL state | IMPLEMENTATION_PLAN_DELIVERABLE for exact encodings | Static exhaustiveness and canonical URL/fragment guarantees already defined. Graph/share semantics and allowed state types, private exclusion, invalid and unknown behavior are blocking under SR-013. |
| Line 17, budgets, workload, browser/device and WCAG procedures | IMPLEMENTATION_PLAN_DELIVERABLE | Set finite hard bounds and numerical objectives with calibrated reproducible recipes, exact supported profiles and applicable WCAG checklist. Approve all mandatory thresholds before authorizing implementation. Actual test results are ACCEPTANCE_EVIDENCE. |
| Line 18, verification matrix and trusted reference CI mechanism | IMPLEMENTATION_PLAN_DELIVERABLE | Specify how exact payload, source, resource and deployment authority are verified. Resolve SR2-002 provenance boundary at specification level first. Execute independent rehearsal on the designated isolated target as ACCEPTANCE_EVIDENCE. |
| Line 19, owner arbitration | HUMAN_FUNCTIONAL_DECISION_REQUIRED | Record the two focused clarifications below from the owner, or link existing authoritative wording that settles them. |
| Line 23, publication target, permissions and payload authorization | RELEASE_OR_PUBLICATION_DELIVERABLE | Verify GitHub Pages permissions and obtain separate owner/designated authority authorization for exact accepted source, generator, resources, payload, audience and destination. |

## 10. Explicit owner decisions still required

1. **Independently interpretable diagnostic builds (SR-005).** D43 permits diagnostic generation from invalid engineering input when safe settings are independently established and forbids speculation over invalid common config. Confirm whether a structurally valid 0.3 common envelope with valid portal settings but rejected engineering semantics may produce diagnostic-only output. Pin the boundary. Unsupported or structurally unsafe configuration remains ineligible for speculative interpretation.
2. **Downstream disclosure of immutable originals (SR-021).** Confirm whether a reviewer may emit an attributed limited representation of an already received immutable revision with original revision correlation, or can only select and disclose that exact whole revision plus separately selectable personal context. In either case, bytes removed or changed cannot be treated as the same original immutable payload.

D40 already decides authorship versus incidental metadata, and D41 already decides shared-origin trust. Correcting REQ-089 and the associated oracles needs no repeat approval of those functional decisions. A redefined engineering validity limit, tracked-only local resource restriction, broader public deployment scope or relaxation of approved functionality would require its own decision if proposed. No such restriction is required by this review.

## 11. Blocking actions and nonblocking recommendations

Before specification approval:

- Resolve **SR-007** by making D40's authored-versus-incidental precedence explicit in the operative requirements and disclosure oracles.
- Resolve **SR-005, SR-006, SR-008 and SR-012** with one normative build/activation/recovery matrix and safe projection/resource behaviors. Include already-active failure, precise eligible=false handling, early configuration facts, external links and foreign managed trees.
- Resolve **SR-002 and SR-013** with obligation-level trace and independent criteria for direct relationships, diagnostic/rule/waiver explorers, personalized controls, multistate filters and graph operations. Preserve candidate-quality gates without counting unexecuted or missing checks as passes.
- Resolve **SR-019–021 and SR2-001** with one identity/reference/disclosure contract across working annotations, revisions, restore/merge, receipts/groups, comparisons and both exchange directions.
- Resolve **SR2-002** with explicit release input provenance for authorized media, without changing the existing M2 clean observation.
- Pin the revised tree and run the released validator, compare protected history, and independently reassess affected findings against the changed contracts.

Nonblocking work includes synchronizing stale trace prose, keeping mixed automated/manual criteria visibly separate (SR-024), adding governance actors to typed views to improve navigation, and converting the observed warning-only baseline into a named reusable fixture. Exact library, schema encoding, hash vectors, OS-specific transaction primitives and measured numeric budgets remain plan work under the recorded gates.

## 12. Final readiness conclusion

**M3_SPECIFICATION_NOT_READY_FOR_APPROVAL**

The release-compatible documentation and the new architecture have materially improved. The exact corrected draft still has twelve specification-level blockers. Request targeted specification corrections and owner clarification, then independently review the resulting pinned baseline before formal human approval. Implementation authority and publication approval remain separate later decisions.
