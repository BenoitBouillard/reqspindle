# ReqSpindle — M3 Fourth Independent Specification Review

## 1. Executive conclusion

**Hold formal specification approval for two targeted corrections.** The exact corrected draft passed released M2 validation. Five of the seven previous blockers now have an adequate normative contract and independent specification oracle. SR-012 and SR-002 remain partially resolved and blocking. SR-024 remains partially resolved and nonblocking. All 19 findings previously resolved remain resolved, including both Critical findings. No new finding is warranted.

The legacy physical-ownership mechanism resolves the same-name collision, but the modified D52 destination clause both permits and restricts a matching-UUID replacement on the same rejection path. The filter truth table is sound, but R2-19 asks users to save and share arbitrary grouped negation that the facet contract does not define. Resolve these at the specification level. Exact schema files, libraries, platform primitives and future runtime evidence can remain at their existing gates.

## 2. Reviewed identities and scope

| Reference | Commit | Git tree |
| --- | --- | --- |
| Exact subject, remote `spec/m3` | `58fbf01004027c4e67a869c969200481729d951f` | `4f42e798d4c8faf741f67acdc6aac7c873f19dc8` |
| Third reviewed baseline | `8d2af07a3a29fe8d02dbd91cdfebcb84d79334` | `3ef774586f320b64a877dabb91497dd4684d0705` |
| Second reviewed baseline | `591f3761ec517b5bc0aff52cb609ad559a0a5e75` | `dcceff7fa2934b753d713ec3938edefd039e7bca` |
| Released `v0.2.0` | `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` | `20130531896c00fc6a56fb0d85d5b87fa0fa315e` |
| Prior archive, remote `review/m3` | `870aa024177fccfe1899781b9412ce9891d84ee8` | `c56e8f7839f3b619d72873dd901514c585574c14` |

Verified with `git ls-remote`, `git cat-file`, `git rev-parse`, `git merge-base --is-ancestor` and direct tree comparisons. The remote specification head matched the requested commit. The release tag peels from annotated object `e29ac480eff7893b9b030b57395f0d87419b67ec`. The remote history establishes released M2 → second reviewed → third reviewed → fourth subject. The archive commit's parent is the third reviewed commit, with a separate review-archive delta. The author's reported GitHub comparison HTTP 404 was not used as evidence. Independent Git object comparison found **20 commits and 15 changed paths** from the third-reviewed specification to this one.

Read candidate `AGENTS.md`, the three archived prior reviews, their evidence and the four targeted correction lots recorded in `docs/reviews/m3-specification-resolution.md:135–171`. Scope was the eight outstanding dispositions, all 24 revised R2 oracles, and targeted non-regression for the other 19 findings. The decision register is byte-identical to the third-reviewed version. This supports preservation of its 53 recorded decisions and cannot independently establish verbatim correspondence to the owner's design discussions. No M3 runtime was present or exercised. Newly executed platform evidence is Linux. Historical Windows junction skips were preserved as skips.

[Round 1](m3-specification-review-round-1.md) · [Round 2](m3-specification-review-round-2.md) · [Round 3](m3-specification-review-round-3.md) · [Previous evidence](m3-review-evidence/round-3/)

## 3. Released validation and historical protection

Reused isolated installed wheels built from the pinned released sources. Verified both checkout SHAs, installed versions, wheel digests and dependency environments. Linux 6.18.64 x86-64, CPython 3.12.14, Git 2.56.1, pytest 9.2.0, PyYAML 6.0.4, jsonschema 4.26.0 and referencing 0.37.0. Historical M1 source is `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`. M2 wheel SHA-256 `86a4383656e7524b6809f2f5f553f07f55095c725f4ad893f03a47e8ea767639`, M1 wheel SHA-256 `9e644d9074d0e10fd67b2cb423ac92ad99315107d96451ac08cc0cbf7a3058b0`.

| Newly executed operation | Observed result |
| --- | --- |
| Released `reqspindle validate --project PATH --format json` on M2, third review and revised subject | All exit 0. Full comparison of released schema 0.2 outputs. |
| Repeat exact revised validation, then `cmp revised-validation.json revised-repeat.json` | Both exit 0. Exact SHA-256 `11c94be33115328a086ad674abfdc83c558f0ff0ab1cb27b425625ff1046845c`. |
| Released `reqspindle policies --project PATH --format json` on M2 and revised subject, then compare | Both exit 0 and byte-identical. Report 0.1, 15 effective rows, no waivers. |
| Released `reqspindle rules --format json` | Exit 0, report 0.1 with 43 installed definitions. |
| Independent schema, graph and trace audit with installed M2 environment | Exit 0 after correcting the preliminary expectation of zero legacy index/YAML differences and explicitly asserting the two observed differences. |
| Synthetic released M2 fixture probes in an uncommitted disposable clone | Script exit 0. R2-45B execution fixture validates with exit 0 and exact record plus both reverse joins. R2-39 variants validate exit 0 with expected released identity and count facts. R2-28 invalid-config diagnostic correctly exits 1 with an artifactless `CONFIG_INVALID` record. |
| Released M2 from its clone, `PYTHONDONTWRITEBYTECODE=1 <m2-python> -m pytest -q -p no:cacheprovider --junitxml=<evidence-file>` | Exit 0, **990 passed, 1 skipped**, 22.51 s. |
| Historical M1 from its released clone, same command through the M1 environment | Exit 0, **79 passed, 1 skipped**, 10.99 s. |

Both skips are Windows-only junction checks. The round-three M1 initial 78-pass/one-failure run and its copied Git maintenance-lock control remain historical evidence. That failure did not recur in this round. The regression logs retain their observed results. Archived JUnit strips the runner hostname and full source paths in skip text for privacy.

| Fact | Released M2 | Third reviewed M3 | Fourth reviewed M3 |
| --- | ---: | ---: | ---: |
| Collected files | 16 | 23 | **23** |
| Unique artifacts | 141 | 339 | **339** |
| Resolved typed relationships | 349 | 797 | **797** |
| Errors / warnings / infos / waived | 0 / 57 / 0 / 0 | 0 / 57 / 0 / 0 | **0 / 57 / 0 / 0** |
| Diagnostics detected / exported / omitted | 57 / 57 / 0 | 57 / 57 / 0 | **57 / 57 / 0** |
| Integrity / policy compliance | valid / non_compliant | valid / non_compliant | valid / non_compliant |
| Evaluation / restitution completeness | true / true | true / true | true / true |
| Validation status / exit | success / 0 | success / 0 | success / 0 |

All 57 `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` diagnostics are identical as structured records at all three revisions, including their details. No new policy or integrity diagnostic was introduced. Warning-only noncompliance remains observable despite successful validation. Checked artifact envelopes against released schema 0.1, global ID uniqueness, all typed endpoints and reverse joins, and the requirement decomposition DAG. Verified **93 M3 draft requirements**, **88 draft acceptance cases** (81 automated, seven manual), **140 distinct criterion IDs**, and **no new artifact, requirement, case, criterion or decision IDs**. All 46 refinement parent, UC, component and verifies traces are preserved. There are exactly 24 modified R2 scenario rows and the same 24 changes in YAML fixtures and expected results, plus seven modified draft refinement descriptions. No graph relationship changed. The 94 existing criterion rows plus 46 refinement rows remain separately indexed. The two legacy TST-067 trace discrepancies are reported under SR-024.

The M2-to-candidate diff is confined to documentation and draft acceptance definitions. Released runtime, schemas, CI, packaging/public contracts and approved historical acceptance/release records are preserved. No unauthorized M3 implementation, human specification approval, implementation authorization or lifecycle promotion was observed. This is Git and released-runtime evidence, separate from the conclusions about future M3 behavior.

[Validated M3 report](m3-review-evidence/round-4/revised-validation.json) · [Released M2 report](m3-review-evidence/round-4/m2-validation.json) · [Validation reproduction script](m3-review-evidence/round-4/reproduce-validation.sh) · [Audit and trace results](m3-review-evidence/round-4/audit-results.txt) · [Released fixture probes](m3-review-evidence/round-4/fixture-probes.txt) · [M2 JUnit](m3-review-evidence/round-4/m2-regressions.xml) · [M1 JUnit](m3-review-evidence/round-4/m1-regressions.xml) · [Round 3 M1 copied-lock control](m3-review-evidence/round-3/m1-without-copied-lock.json)

## 4. Disposition matrix for all 27 findings

Paths abbreviated below as file names under `docs/architecture/` unless indicated. Confidence is at specification level. No acceptance criterion requiring M3 product execution is marked passed.

| Existing finding | Assessment and inspected evidence | Disposition | Blocks |
| --- | --- | --- | --- |
| SR-001 Major — architecture ownership | CMP-003 furnishes the new scope facts, while CMP-004 still supplies the qualified released selected population. No transfer of evaluation to browser or generator. `m3-normalized-input.md:7–35`. | RESOLVED | No |
| SR-002 Major — independently verifiable obligations | Most revised fixtures now give concrete independent results, including the actual R2-45B fixture. R2-19 asserts an externally observable saved/shareable expression shape beyond the defined facet grammar. R2-28 and R2-44 also need explicit predicate/progress-scope oracles. See §5.7. | PARTIALLY_RESOLVED | **Yes** |
| SR-003 Major — configuration compatibility | Common, portal and engineering config dispatch contract retained. R2-02 now specifies the individual error codes. `m3-configuration.md:5–24`. | RESOLVED | No |
| SR-004 Major — single-run handoff | Scope attachment is limited to already selected stable policy/hygiene records and use of retained facts. No hidden candidate ledger. `m3-normalized-input.md:15,29–35`. | RESOLVED | No |
| SR-005 Major — build outcomes/D52 | Expanded paired cleanliness gate and post-activation failure oracles retain rejected engineering outcome, no dependent reads and failure-ineligible behavior. `m3-build.md:11–34,52–74`, R2-01/04. Destination identity contradiction is owned by SR-012. | RESOLVED | No |
| SR-006 Major — diagnostic completeness | R2-08 now compares exact sequence and fields, including clipped details. Scope is separate enrichment. `m3-status.md:25–49` and `m3-normalized-input.md:29–35,47`. | RESOLVED | No |
| SR-007 Critical — authored disclosure | R2-09 expands surface checks. D53 downstream personal disclosure does not redefine D40 engineering fidelity. `m3-rendering.md:3–11`, `m3-context-feedback.md:67–87`. | RESOLVED | No |
| SR-008 Major — resource/rendering safety | Confined and explicitly authorized raster inputs, exact bytes and inert unavailable origin still required. Pinning does not authorize source reads. `m3-rendering.md:7–11`, `m3-output-publication.md:30–32`. | RESOLVED | No |
| SR-009 Major — static consultation | Exhaustive direct and available diagnostic data still accessible offline through static pages. Hierarchy controls remain interactive enhancement. `m3-consultation.md:5–11,36,40–42`. | RESOLVED | No |
| SR-010 Major — portable routes | Artifact-ID-derived bounded digest routes and collision failure unchanged. `m3-consultation.md:9`. | RESOLVED | No |
| SR-011 Major — hosting consistency | Relocatable output and stale resource handling remain. Local ownership association expressly excluded from the hosted tree. `m3-consultation.md:9–11`, `m3-output-publication.md:9,26`. | RESOLVED | No |
| SR-012 Major — ownership/recovery | Same-key cross-project overwrite is addressed by verified original association. The D52 sentence at `m3-output-publication.md:9` simultaneously admits and constrains occupation when portal UUID is valid but engineering identity unavailable. REQ-109/R2-06F have an unambiguous positive case that the prose must match. | PARTIALLY_RESOLVED | **Yes** |
| SR-013 Major — shared occurrence and filter semantics | Hierarchy occurrence key now includes recursively distinct parents. Canonical graph and occurrence states separated. Algebra and original same-edge counterexample covered. `m3-consultation.md:15–36`, R2-25/27. R2-19 save/share test scope retained in SR-002. | RESOLVED | No |
| SR-014 Major — accessibility/performance | Approved budgets and real verification profiles remain prerequisites. QA-01 automated and BASE-04 manual separated. `docs/verification/m3-quality.md:5–35`. | RESOLVED | No |
| SR-015 Major — deterministic identities | No circular hash scope added. Local association outside publishable bytes. Reference resource classifications fixed before hashing. `m3-output-publication.md:9,24–32`. | RESOLVED | No |
| SR-016 Major — publication trust | Resource set and exact release payload jointly authorized, no reuse of prior authorization with changed class. `m3-output-publication.md:30–36`, R2-13. | RESOLVED | No |
| SR-017 Critical — browser trust | Explicit activation before any private durable read/write, no implicit temporary promotion, and no new same-origin guarantee. `m3-workspace-identity.md:7`, R2-32B. | RESOLVED | No |
| SR-018 Major — bounds/persistence | All additional metadata and cascade actions remain subject to hard pre-mutation protection and transaction/CAS. `m3-workspace-identity.md:23–31`; `docs/verification/m3-quality.md:17–35`. | RESOLVED | No |
| SR-019 Major — deletion and replay | Default deletion now includes projected bodies and caches. Explicit local retention is limited to exact live IDs, cannot silently resurrect. `m3-workspace-identity.md:13–31`, R2-34–37 and WS-07. | RESOLVED | No |
| SR-020 Major — scope evidence | Same-run narrow scope, exact record precedence and conservative absence are implementable with retained facts. `m3-normalized-input.md:15,30`, `m3-context-feedback.md:25–44`, R2-39 and CT-04. | RESOLVED | No |
| SR-021 Major — D53 scope | Mandatory set narrowed to exact correlation, attribution/type/target/body. Optional values and original digest have explicit selection. `m3-context-feedback.md:65–87`, R2-41–43. | RESOLVED | No |
| SR-022 Major — approval/evidence | Missing/skipped manual evidence still blocks umbrella pass. Phase gates survive. `docs/verification/strategy.md:29–45`, `m3-acceptance-matrix.md:136`, R2-46. | RESOLVED | No |
| SR-023 Minor — milestone scope/risk ownership | Released schema-valid execution display is isolated from inferred evidence or coverage. `docs/planning/roadmap.md:9–14`, R2-45. | RESOLVED | No |
| SR-024 Minor — manual evidence and indexing | Automated CI-03/QA-01 separate from BASE-05/04, but TST-067 still asks for those automated outcomes after both matrix rows removed that manual test. Keep their results as reviewed evidence, or remove direct criterion links. | PARTIALLY_RESOLVED | No |
| SR-025 Observation — historical fixture | Exact M2, third and fourth released diagnostic arrays equal. No severity/lifecycle changes. BASE-07/ST-A01. | RESOLVED | No |
| SR2-001 Major — durable groups and receipts | Receipt disposition versus current deleted/suppressed availability now separated and package order independently observable. `m3-workspace-identity.md:27`, R2-37. | RESOLVED | No |
| SR2-002 Major — final resource reproduction | Class set before final reference hashing, fixed across verified rebuild, unknown reclassification produces newly authorized tree. `m3-output-publication.md:30–36`, R2-13A–C. | RESOLVED | No |

Totals: **24 resolved, 3 partially resolved, 0 not resolved, 0 regression introduced, 0 not assessable.** Five of seven previous blockers resolved. Two Major blockers and one Minor nonblocking finding remain. No new findings of any severity.

## 5. Detailed reassessment of the seven blockers

### 5.1 SR-012 — physical ownership and D52 admission

A–E of R2-06 provide independent distinguishers for explicit ID match/mismatch, equal logical key at independent roots, repeat at original destination, tampered/missing association, copied/moved trees and UUID transition. Exact active manifest digest plus original physical root and destination continuity deny the previous same-key attack. An explicit path/manifest is insufficient. The association is local operational state and changes with verified activation under the same overlap lock; recovery checks both old/new inventory/evidence before authorizing a new transaction. A platform unable to establish no-ID continuity fails safely. This is a specification-level contract, with native identity/token and transaction primitive selection appropriately deferred. It does not make the identifier an authentication claim or prohibit static relocation.

R2-06F is clear, and its contract text is not. `m3-output-publication.md:9` says: “An engineering-rejected D52 generation with valid portal ID may replace matching explicit-ID output; without established engineering identity it may only use empty/nonexistent destination.” Under D52, the engineering identity is unavailable even when the independently validated portal UUID is present (`m3-configuration.md:24`, `m3-build.md:32`). A reader implementing the second clause as a guard would reject the matching-ID positive case, while the first clause and R2-06F permit it. This matters because the clause defines pre-activation permission to replace existing content. Minimal resolution: reserve the empty-only requirement for engineering-rejected builds **without an independently established matching portal UUID**, subject to every other physical and managed-destination guard. Keep the no-identity negative/empty-positive and matching-ID occupied-positive assertions distinct. No owner decision is needed. Leave SR-012 open until the permission predicate has one interpretation.

### 5.2 SR-013 — canonical graph versus hierarchy occurrences

The key uses the root occurrence, recursive parent occurrence and exact traversed edge/direction. The path segment is the displayed parent identity, not merely the canonical endpoint. It distinguishes `R/B/D/E` from `R/C/D/E` without materializing unused paths. A canonical vertex D remains unique. The graph/text graph preserve authored edges and bounded canonical reachability. Hierarchy visual/text views share occurrence expansion, with selection and catalogue transfer using canonical IDs while a bounded set is labeled. R2-25A separates canonical graph controls from R2-25B's occurrence sequence and R2-27 states the directed authored decomposition explicitly (child `derives_from` parent). In the extended case, closing the B occurrence leaves E under C, closing C removes E from the displayed hierarchy, and reopening B restores only B's occurrence. The catalogue subset changes while graph traversal and authored edge remain unchanged. Exact key representation and bounds are technical planning gates.

The five-state truth functions are unchanged from the independent round-three table. For OR, priority M > X > U > N > A. For AND, N > X > U > A > M. NOT swaps M/N and preserves U/X/A. Thus NOT(OR(A,N))=M, while AND(NOT(A),NOT(N))=A. Preserving the actual operation structure forbids a classical rewrite. This settles the semantic defect. R2-19's product-state representation test is a separate oracle issue in SR-002 below.

### 5.3 SR-019 — original/projection deletion and A→B→A

The contract now previews all affected stored projections, removes their bodies, optional copies, derived fingerprints and indexes by default, and atomically retains only a minimal exact-ID tombstone. Explicit retention is distinct: preserve one selected **existing** projection by exact projection/original key, label its source original deleted, and permit equal live duplicates only. Deleting the retained projection clears its exception and adds its own tombstone. An exception for P2 cannot recreate P1 or a deleted P2. Candidate tombstones and live state are resolved through preview, with default content removal or explicit retention/recovery choices and cancel preserving the current tree. Restore is deliberately a separate confirmed whole-state replacement, including an explicit resurrection preview. Full erase clears all. These rules apply before insertion for import, merge and migration under the same workspace revision CAS. External copies cannot be recalled.

Response reference/projection availability, exact groups and receipt package membership can remain independently observable with deleted body state and no original text retained in receipts. R2-37 varies P1/P2 arrival order and retains precisely two associations for one immutable R1. R2-36 checks immutable references on preserve-both and disallows cross-project and contradictory predecessor arrival. R2-34 defines same **current** re-export separately from A→B→A, which produces a new successor with prior references stable. R2-35A–D isolate default deletion, explicit retention and later delete, incoming tombstone conflict, restore and erasure. The controlled meaning is sufficiently defined before choosing storage backend or fixed field sizes. The plan should extend the equivalent migration and annotation-wide tombstone fixtures from these same observable rules.

### 5.4 SR-020 — exact scope facts and conservative comparisons

M2 adjudicates intrinsic applicability before status settings and contextual gates (`src/reqspindle/policies.py:34–65,86–110`; `rules.py:24–54,82–90,126–129`). Scope can be attached during the single evaluation, then emitted for the selected stable policy/hygiene identities only. Available released graph/status and effective settings may establish continuity of the exact scope. They do not create a per-candidate result ledger. Attached comparison evidence is separate from unchanged released diagnostic records and selected counts.

| R2-39 branch | Independent specification assessment |
| --- | --- |
| A, exact retained stable record, with/without original scope | Presence comes first. Compatible complete equal core fingerprints justify unchanged without scope inference. |
| B, same exact candidate/scope and retained off | Only if the edge/candidate actually exists, applicable scope is known and the effective setting applies to that scope. Then not_applicable. An approved source alone is insufficient if the target or exact tuple changes applicability. |
| C, lifecycle change | No authoritative current applicable-scope fact for the old scope. Return unavailable; do not infer off/not_applicable from a different setting. |
| D, current relevant population complete, then clipped | Known applicable absence can be missing. Clipped/indeterminate scope remains unavailable. |
| E, omitted old scope or required settings unavailable | Absent exact match plus uncertain applicability remains unavailable, subject to G's explicitly established absence. |
| F, unsupported identity/profile | Incompatible. No negative conclusion. |
| G, exact candidate absent and complete relevant population | Missing can be established before demanding a current fingerprint, no resolution implied. For hygiene, the candidate is the declared waiver key, not simply its target artifact. |

For D/G, use complete evaluation, selected restitution, projected representation and relevant identity fields, or explicitly established exact complete scope. Fail conservatively for unavailable evidence. A valid M2 fixture with the specified approved requirement and draft use case produced the exact stable `addresses` warning identity. Changing the setting off with unchanged scope yields one disabled candidate, changing source lifecycle yields one not_applicable in the aggregate, approving the previously draft non-obsolete target yields one passed candidate, and removing the source produces zero candidates with a complete report. The counts in this independent probe corroborate fixture construction only; they are not candidate-level evidence for the product browser. The contract no longer requires a second policy pass. Plan vectors must pin the precise discriminator and released equality fields for each accepted policy/hygiene case, including B with target non-obsolete and D with exact applicable population.

### 5.5 SR-021 — D53 projection minimum

`m3-context-feedback.md:65–87` now mandates original project/annotation/revision key, contributor attribution, type, target and unchanged contribution body. All listed additional original material is optional: title/proposal/rationale/priority/secondary refs, generation, source provenance, scope, profile/digest/snapshot, predecessor, timestamps and full-record digest. Target identity itself can contain the generation component required for exact identity of a particular type; that does not make separate generation context mandatory. A projection leaves the original unchanged, has its own identity and fingerprint over disclosed fields/labels and includes original full-record digest only by explicit selection with a warning. Complete forwarding preserves the exact exchanged original. The distinct exact-export preview, JSON, Markdown, filenames/index/receipt metadata cannot implicitly restore omitted bytes. Local editing controls and separately attributed reviewer notes are separate from that preview and the immutable original. Responses retain exact R1 identity with optional P1 and explicit partial-context basis; an unresolved reference gives no authenticated or engineering authority. Engineering handoff import is optional. R2-41/42 fixtures meaningfully test available-but-omitted, unavailable, previously withheld and disclosed states, and R2-43 retains exact out-of-order correlation. This implements the D53 minimum without adding a mandatory disclosure restriction. No further owner decision.

### 5.6 SR2-002 — final classification and release reproduction

R2-13A uses both committed and authorized ignored media. Same observed engineering cleanliness and validation can coexist with different media bytes, resource digest and generation/content IDs. Reject unpinned official input, accept only the verified final candidate and authorization. B compares an unknown-source review tree with an independently established supplemental candidate. The same bytes must preserve media digest, but the new class makes a new generation/inventory/manifest and exact payload authorization. Only this final candidate is the comparison target. The independently rebuilt inputs include the same class and digest; pinning does not imply a proven Git mismatch or change local eligibility. C rejects stale authorization, mismatching bytes and class, preserving the previous official site. The replay definition in `m3-output-publication.md:30–36` is now consistent and keeps resource proof distinct from D43. API/package/CI mechanics can be planned without changing these observable requirements.

### 5.7 SR-002 — acceptance oracles

The exact R2-45A self-host baseline still has zero execution artifacts, now explicitly expected. Its B fixture no longer assumes otherwise. I validated an independent synthetic bundle with required common fields, EX-EXE-001, outcome `pass`, RFC3339 `executed_at`, `configuration.software` containing a key and quoted 40-character commit, a quoted `test_definition_commit`, and the evidence URI. The released tool returned 0, exact normalized authored record and both typed reverse joins. This establishes validity of the acceptance fixture. Authored display/navigation and absence of computed assessment remain M3 oracles.

Three targeted inconsistencies remain. First, R2-19 explicitly asks to **save/share** NOT around an entire OR expression and compare it with a differently grouped expression. The actual catalogue contract is OR within facet, AND across facets/query, with negative predicates (`m3-consultation.md:15–32`). It does not define a grouped-negation or arbitrary expression input on the saved/shareable product surface. D06/D47 exclude a query language. A valid algebra unit test can construct both trees without the UI, but product acceptance cannot require saving an unsupported construct. Keep the nonclassical unit case and add an independent round-trip only for a documented admissible facet state, or explicitly specify the bounded feature if that was intended. This is the blocking SR-002 repro.

Second, R2-28 uses genuine released code/category/messages and explicitly separates valid reports from the synthetic mixed presentation fixture. The M2 `CONFIG_INVALID` record has **no** outcome field; `not_applicable` is an aggregate policy outcome label and the five-state algebra's A result, which is not a confirmed hit. If R2-28's filter deliberately selects the **no outcome bucket**, define the explicit selector and expected match (and use that name in grouping). A normal `outcome=violated` predicate on d3 being inapplicable is a separate oracle. The present wording expects confirmed membership under “outcome not_applicable” without defining that bridge. Third, R2-44 gives concrete records and expected matches but attaches two independent review records to R1 and assigns one progress value at revision level. Scope the progress filter to the selected personal review record or state that the comparison fixture gives both reviewers the same progress and tests their dispositions separately. Include opposite progress values in another scoped fixture if both are to be independently queryable. Neither defect calls for re-decomposing all 93 requirements or implementing a future runtime during review.

## 6. Individual assessment of all 24 modified R2 criteria

Every row below has an exact YAML counterpart with the same fixture and expected prose. The audit verified exact typed parent, UC, component and verifies relations in both revisions. IDs and methods are unchanged. “Usable” evaluates the specification oracle, not future execution. Labeled subcases and independently failing observations must be separately dispositioned.

| Criterion · REQ/TST | Assessment |
| --- | --- |
| R2-01 · 104/076 | Usable A/B. Normal engineering CONFIG_INVALID with independent valid portal settings, followed by default success or required-clean gate rejection without dependent reads. Keep destination empty or independently authorized to isolate check from SR-012. |
| R2-02 · 105/077 | Usable seven distinct error codes and no-generation outcomes. Released 0.1/0.2 dispatch controls and M3 0.3 nonmapping portal are separate, with the latter a new build-spec oracle. |
| R2-04 · 107/079 | Usable separate cleanup/result failure observations, completed activation distinguished from failure and recovery state. No eligible consumer result even when exact verified bytes remain. |
| R2-06 · 109/081 | A–E usable. F gives the intended correct matching-UUID case and contrasts unidentified occupied and empty paths. Its positive oracle conflicts with a clause of `m3-output-publication.md:9` until SR-012 is corrected. |
| R2-08 · 111/083 | Usable. Assert exact released order, population and fields independently of counts, then isolate corrupted handoff failure. |
| R2-09 · 112/084 | Usable. Distinguishes true authored canary, safe HTML/search/copy, released diagnostic copy/export and incidental operational fields. |
| R2-13 · 116/088 | Usable A/B/C. Ordinary ignored changes, final class replay and stale/wrong class denial have distinct checks. D43 local gate independent. |
| R2-16 · 119/091 | Usable A/B/C. Multiple concrete types, released execution field, preferences within activated workspace, and explicit method/title and tag/status facet outcomes. Fixture can reuse the validated R2-45B execution shape. |
| R2-18 · 121/093 | Usable A/B. Exact ranking example, quoted phrase, Unicode normalization, separate included fields and global/category boundary distinguish behavior. |
| R2-19 · 122/094 | Partial. Mathematical pairwise table and nonclassical negative control are exact. Saved and shared grouped-negation assertion lacks a supporting product-state grammar. Correct SR-002. |
| R2-25 · 128/100 | Usable A/B. Separate canonical shared-node reachability/recenter from repeated hierarchy outgoing occurrence, closure under B then C and re-expansion under B only. |
| R2-27 · 130/102 | Usable. Exact child-to-parent tuples, canonical focus, unique ID subset and stable canonical traversal. |
| R2-28 · 131/103 | Partial. Released field categories, query matches, sort tie/order and grouping now concrete. CONFIG_INVALID has no policy outcome; specify explicit no-outcome group/selector and its relation to the A result. No fictitious combined complete report needed. |
| R2-31 · 134/106 | Usable. Declare canonical A<B and exact rationale order, usage and scoped links, distinguish hygiene B from waived A even when the latter is clipped. |
| R2-32 · 135/107 | Usable A/B. Instrument zero private durable read/write before activation, unchanged prior durable bytes and temporary actions disappearing on reload. Origin trust is observed separately. |
| R2-34 · 137/109 | Usable. Same-current equivalent repeat vs new successor A→B→A, and exact immutable conflicts on predecessor, semantic timestamp or omission state. |
| R2-35 · 138/110 | Usable A–D. Default purge/caches, explicit exact existing retention, projection-only deletion/replay, conflict cancel/default, full restore and erase each have an independent consequence. |
| R2-36 · 139/111 | Usable. Fresh personal IDs with unchanged immutable refs and rejected erroneous project/predecessor input. |
| R2-37 · 140/112 | Usable both orders. Single original, two receipts, deterministic receipt disposition per arrival, independent current deletion availability and no copied original in receipt. |
| R2-39 · 142/114 | Usable A–G at specification level with exact known-scope preconditions. Released stable identity and absence/off facts corroborated by the probes. Cases of clipped/omitted evidence are negative controls, not new authoritative results. |
| R2-41 · 144/116 | Usable. Complete forwarding versus minimal representation, four omission-state cases, same projection reuse and changed selection identity; no hidden origination hash. |
| R2-42 · 145/117 | Usable. Independently omit each mandatory field and separately test optional original content/summaries across all exported surfaces. |
| R2-44 · 147/119 | Partial. Exact sorting and package/contributor/target/type/priority/group values usable. Pin the reviewed progress scope when two records reference R1. |
| R2-45 · 148/120 | Usable A/B. Actual own-project complete graph includes zero executions and independent released fixture has exactly one execution, precise authored record, all direct edges and no inferred status. |

## 7. Nonblocking SR-024 and targeted non-regression

Independent manual and automated evidence now have separate normative procedures. QA-01 is automated screening mapped to TST-060. BASE-04/TST-074 are separate real keyboard, assistive-technology and representative device checks. CI-03 is automated host rehearsal. BASE-05/TST-075 separately inspect dependency pins and least privilege. TST-073 remains manual dependency/hosting review. R2-46 requires an automated pass to remain distinguishable from missing/failed manual evidence. An umbrella cannot use one to substitute for the other. However, the manual governance TST-067 (YAML lines 590–605) still directly claims QA-01 and CI-03 as its criteria while index lines 66–67 list different test sets. The audit finds exactly those two YAML-only references. Make TST-067 consume the two separately recorded automated results in governance review, or remove those direct operational references. The criteria's independent execution has defined owners, so the inconsistency is nonblocking. Roadmap and counts updated. Diff whitespace check passed.

The 19 previously resolved findings were checked individually in §4 against the changed contract areas. In particular, output continuity evidence is outside deterministic bytes, official classification remains distinct from local eligibility, diagnostic scope is bounded to selected authoritative results, D53 does not redact authored D40 engineering output, deleting originals retains only group/receipt references without text, and temporary/disabled workspace behavior strengthens rather than relaxes origin trust. Other reviewed boundaries such as canonical routes, static offline compatibility, the explicit plan quality gate and separate implementation/publication approvals are unchanged. No concrete regression justifies reopening a previously resolved finding.

## 8. Approved decisions and scope

The full D01–D53 decision register is byte-identical to the third-reviewed version. The archived third review's decision-by-decision coverage stands for unchanged obligations. I checked the actual fourth revision effects against the affected clusters:

| Decision group | Fourth-review conclusion |
| --- | --- |
| D01–D11, D20/D22/D27–D30/D46–D47 | Read-only and static capabilities, relative portability, stable identities, separated graph/hierarchy controls and exact bounded sets remain. Treat R2-19 as a technical algebra and admissible-state round-trip fix, not authorization of a query language. |
| D12–D19/D23–D26/D40/D42–D45/D52 | Diagnostic presentation, single-run treatment, released CLI states, disclosure and approved resource constraints retained. Correct the D52 occupied-destination textual conflict and explicitly name R2-28's no-outcome state. |
| D21/D31–D34/D48 | Wheel/package boundaries, separate approvals, future milestone exclusions, evidence oracles and preauthorization planning gates preserved. Resource final-class ref and verification now deterministic. |
| D02/D35–D39/D41/D49–D51/D53 | Workspace remains personal, local and user-controlled. Exact groups, receipt, deletion, revision/correlation and origin trust preserved. Explicit projection retention is user confirmation, and optional original values can be withheld without inventing a new requirement. R2-44 needs an exact personal record scope for status filtering. |

These clusters cover all 53 decisions, without reopening unaffected functional topics. Source comparison against the archived evidence shows no new policy, authority or milestone. M4 coverage, M5 multi-repository selection, M6 project-specific behavior, M7 evidence assessment and M8 change/baseline tooling remain out of scope. No additional human decision is required to correct the two remaining blockers within the already recorded functional scope.

## 9. New findings

No new findings filed. The D52 destination clause is a residual of SR-012, the product-state oracles are residual SR-002, and the two manual governance references are residual SR-024. No Critical issue was introduced.

## 10. Remaining work and gates

| Item from `docs/planning/m3-open-questions.md` | Classification |
| --- | --- |
| Lines 7–8, exact validation and review | `ACCEPTANCE_EVIDENCE` for the specification stage, completed here. Repeat targeted checks at next SHA. |
| Line 9, resolve findings before human approval | `SPECIFICATION_BLOCKER` for SR-012 and SR-002 only. Fix normative admission wording and exact independently testable accepted-state oracles. The SR-024 trace correction is nonblocking. |
| Line 13, exact config/build/portal/workspace schemas, validators and executable fixtures | `IMPLEMENTATION_PLAN_DELIVERABLE`. The two residual observable contradictions need specification correction first. Formal field encoding and all boundary vectors can follow. |
| Lines 14–16, libraries, dependencies, storage, filesystem, occurrence keys, scope metadata, serialization, fingerprints and URL encoding | `IMPLEMENTATION_DETAIL` for equivalent mechanism selection and `IMPLEMENTATION_PLAN_DELIVERABLE` for reviewed constraints, test vectors and cross-platform behavior. No new product-level scope may be inferred from a fixture. |
| Line 17, budgets, security limits, workflows, supported device/browser profiles and accessibility | `IMPLEMENTATION_PLAN_DELIVERABLE`. Calibrate, independently review and approve every mandatory numeric bound and acceptance procedure before implementation authorization. Measured execution and human verification are `ACCEPTANCE_EVIDENCE`. |
| Line 18, verification and reference CI/provider mechanics | `IMPLEMENTATION_PLAN_DELIVERABLE` for mechanics, supplemental input package encoding and rehearsal target. Actual independent rehearsal is `ACCEPTANCE_EVIDENCE`. |
| Line 19, owner arbitration | No current `HUMAN_FUNCTIONAL_DECISION_REQUIRED`. Apply existing D44/D47/D52 boundaries and keep D53 minimum. |
| Line 23, deployment target, permissions and exact authorization | `RELEASE_OR_PUBLICATION_DELIVERABLE`. Human baseline approval cannot authorize implementation or deployment. |

Before formal specification approval, make the matching independently validated D52 portal UUID branch explicit and keep the anonymous occupied-output denial. Separate the nonclassical algebra experiment from the admitted saved/shareable state round-trip, specify R2-28 no-outcome selection and pin R2-44's personal review scope. Review the small resulting delta independently and rerun released structural validation. No product implementation is necessary to close these items.

## 11. Final readiness conclusion

**M3_SPECIFICATION_NOT_READY_FOR_APPROVAL**

Commit `58fbf01004027c4e67a869c969200481729d951f` is structurally valid but still has two Major specification blockers, SR-012 and SR-002. The prior 19 dispositions are preserved and five more are independently resolved. Keep the next correction limited to the remaining normative/acceptance gaps, then request the explicit human baseline decision on the reviewed corrected revision.
