# ReqSpindle M3 independent implementation plan review · Round 1

## 1. Executive conclusion

**The plan requires correction and independent re-review before human plan approval.** Eight Major findings block approval. The released baseline checks and historical regressions passed. The proposed architecture can preserve one authoritative engineering evaluation. The remaining blockers concern managed recovery, semantic validation, diagnostic scope, workspace state and response binding, the frontend data contract, and executable acceptance and budget procedures. P09 and P10 both remain open.

## 2. Reviewed identities

| Reference | Commit | Tree |
| --- | --- | --- |
| Candidate and observed initial remote `spec/m3` | `2ac40db37e6d0c2fa39b161428a4bebba7ab9973` | `db1092bbdbeb2ef463f0807645de75e8a8bc1893` |
| Planning checkpoint | `d2422ca417c873c8d0827390fa6ae9995a68a66e` | `aa7df64cdcd3a3d6dc9b9b42e3e0c0e5f3873120` |
| Approved engineering baseline | `1e3fbd4fefce746599a01daf8f05da36a8228124` | `6046347029e8cbfedd2fba1387680340c7e2810d` |
| Approved specification | `f923f8579c185fb8707a454774b288882520c8c9` | `ea4259a2556dad71f1e9546dbba83b2cf0c5bc66` |
| Explicit human approval | `175e122941c319aa4d2f89b176bdf0f1fb8bf1ea` | `aca96adc5065085e1323ed5c52e251696833013c` |
| Fifth review archive | `6690094cf2fef4420d362c045dc8123aa7267106` | `d441c853843c4d61d82d56c302f44c6097adf952` |
| Released M2 `v0.2.0` | `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` | `20130531896c00fc6a56fb0d85d5b87fa0fa315e` |
| Released M1 `v0.1.0` | `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f` | `03ec5ba935052a9805b079d1464912df69ea8d4e` |

## 3. Scope and limitations

Reviewed the pinned plan, planning contracts, fixtures, probe implementations, approved requirements and acceptance references, released integration seams, and the fifth independent specification review. The criterion ledger records a semantic review note for every criterion. The 2,251 expanded entries were checked mechanically and challenged through targeted families and counterexamples. That review found incorrect and missing oracles, so none of the proposed runtime evidence can serve as acceptance.

The executor was Linux 6.18.64 x86-64 on overlayfs, Python 3.12.14, Node 24.22.3, npm 11.19.1 and Git 2.56.1. Native ext4, APFS, NTFS and physical browser/assistive technology runs remain acceptance work. Browser and package availability evidence consists of registry, version and package observations. The new validation and regression runs exercised only released M1/M2. [Evidence directory](m3-implementation-plan-review-evidence/round-1/)

## 4. Git and historical protection

The observed annotated tags peel to the stated commits. M1 is an ancestor of M2, and M2 is an ancestor of the approved specification. The specification and its independent archive are separate ancestors of the explicit approval through the review-history integration. The round-five report and evidence are byte-identical across that integration. The explicit approval, engineering baseline, planning checkpoint and candidate are then in direct parent order. The engineering-to-candidate diff contains 116 additions and no other paths. Approved decisions, requirements, architecture, cases, historical records, released runtime, schemas, CI and packaging are byte-identical. All proposed M3 schemas remain under planning. The candidate introduces no M3 product implementation. [Git evidence](m3-implementation-plan-review-evidence/round-1/git.txt)

## 5. Released-baseline validation and regression

Built and installed a wheel from the peeled M2 tag in an isolated virtual environment. The wheel SHA-256 was `1660b2f9b5a9e308a7cf90b56a7aa41ac20e2497963fa9fd01887aff4d895c4a`. The GitHub release-asset lookup returned 404, so this run used a new build from the exact released source. Ran installed `validate`, `policies` and `rules` in JSON mode twice for each clean ordinary checkout. All 24 processes exited 0, and each pair was byte-identical. Policy and rule output matched across revisions with 15 effective policy rows and 43 definitions. Engineering and candidate validation differ only in their actual source HEAD provenance.

| Released M2 validation target | Artifacts | Typed edges | Files | Errors | Warnings | Integrity / policy / evaluation |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Released M2 | 141 | 349 | 16 | 0 | 57 | valid / non_compliant / complete |
| Approved specification | 339 | 797 | 23 | 0 | 57 | valid / non_compliant / complete |
| Approved engineering | 339 | 797 | 23 | 0 | 68 | valid / non_compliant / complete |
| Plan candidate | 339 | 797 | 23 | 0 | 68 | valid / non_compliant / complete |

All 57 historical diagnostics are object-identical. The 11 additional records are exactly `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` for newly approved RSP-REQ-016–023 pointing at still-draft RSP-UC-003/004/007 through the corresponding authored tuples. Verified both ends of each adjustment against the released graph. New test runs obtained **990 passed, 1 skipped** for M2 and **79 passed, 1 skipped** for M1, using independent tagged checkouts and installed tag-built wheels. Both skips were the Windows junction fixture. Earlier planning and round-five test results are historical corroboration. [Structural commands and hashes](m3-implementation-plan-review-evidence/round-1/released-structure.txt) · [Independent warning audit](m3-implementation-plan-review-evidence/round-1/independent-results.txt) · [M1](m3-implementation-plan-review-evidence/round-1/m1-junit.xml) · [M2](m3-implementation-plan-review-evidence/round-1/m2-junit.xml)

## 6. Released implementation integration

The proposed factoring matches released `configuration.resolve_configuration`, `engine.validate_project`, `evaluation.evaluate_stages`, `policies.evaluate_policies` and `restitution.select_diagnostics/reduce_item`. The resolved-configuration entry can reuse the released aggregate-byte accounting. At policy adjudication, the actual lifecycle lookup and exact waiver match precede the released diagnostic and aggregate write. The local `matched` set can be committed into private same-run state at the definitive match. Unmatched declarations become unused only on normal completion, independently of hygiene and later clipping. Restitution orders and clips diagnostics and copies/reduces their dictionaries, so selected tokens must travel through those operations. This is feasible with a private association to selected rows and without a second evaluation. Issue 003 covers the wire contract and checks that are required to make that association authoritative. [Released policy loop](../../src/reqspindle/policies.py#L22) · [Released restitution](../../src/reqspindle/restitution.py#L39) · [Normalized input contract](../architecture/m3-normalized-input.md#L15)

## 7. Architecture and work-package assessment

The eight components and all five interfaces are allocated. IFC-001 carries private same-run evaluation/restitution, IFC-002 the qualified normalized view, IFC-003 the static presentation, IFC-004 typed personal references and context, IFC-005 operational eligibility and evidence. CMP-002 can collect authorized resources independently and pass snapshots, CMP-007 can render/stage/verify without source access, and CMP-010 can verify publication eligibility without recomputing policy. The ten packages are acyclic. The ordering below is feasible once shared contracts and acceptance gates are corrected.

| Package | Assessment |
| --- | --- |
| WP01 | Suitable shared contract checkpoint. Resolve wire and semantic inconsistencies first and freeze exact typed fixtures. |
| WP02 | Single-run and released CLI parity seam feasible. Own producer-side stage and selected diagnostic evidence. |
| WP03 | Parallel candidate after WP01. Complete restartable bootstrap and transition checks before activation integration. |
| WP04 | Pure projection, deterministic generation and rendering have appropriate ownership. Depends on an actual, bounded shard contract. |
| WP05 | Static exhaustive views and first installed-wheel integration provide observable progress. Require explicit fixture edits for the different route populations. |
| WP06 | Builds on WP05. Keep exact browser decoding, search and graph state in this package, and freeze public/private grammar with WP07. |
| WP07 | Can work against frozen IFC-004 fixtures in parallel with WP06. Own local schema, CAS, and complete snapshot admission. |
| WP08 | Correct convergence of WP06 and WP07. Own three-way original/projection/response binding and independent disclosure evidence. |
| WP09 | Packaging and verified artifact construction fit here. The declared installed artifact entry point needs an explicit dependency on its frontend inputs. |
| WP10 | Final evidence integration has the right dependency direction. Criterion data and procedures must become executable independently before the gate. |

The intended static-shell integration joins WP02/03/04 with WP05. The declared WP09 prerequisites omit WP06 even though WP09 can complete only after real frontend entry points are bundled. Distinguish the early packaging scaffold from its final asset-bearing gate. [Packages](../planning/m3-implementation/work-packages.md) · [DAG](../planning/m3-implementation/work-packages.json)

## 8. Toolchain and dependency assessment

Observed exact PyPI versions PyYAML 6.0.4, jsonschema 4.26.0, referencing 0.37.0, Jinja2 3.1.6, markdown-it-py 4.0.0, Pillow 12.2.0, MarkupSafe 3.0.3 and rpds-py 2026.9.1. Both proposed RFC validators installed in the isolated M2 environment. Downloaded all twelve Pillow CPython 3.11–3.14 wheels for manylinux x86-64, Windows amd64 and macOS arm64 tags. This establishes wheel availability, with native codec behavior and the complete dependency set still to verify. Exact TypeScript 5.9.3, esbuild 0.27.3, Playwright Test 1.58.2, axe-core 4.11.1 and npm 11.19.1 metadata resolve. Declared Node engine ranges admit Node 24.22.3, observed locally. Jinja2/MarkupSafe BSD-3-Clause, markdown-it-py MIT, Pillow MIT-CMU, TypeScript/Playwright Apache-2.0, esbuild MIT and test-only axe MPL-2.0 fit the stated roles. npm tooling carries Artistic-2.0. Bundled native codecs need distribution notices and maintained dependency/advisory baselines at the wheel gate.

The plan specifies policy for transitive integrity locks, including mdurl, MarkupSafe, rpds-py, schema packages and applicable optional platform binaries. It provides exact primary selections but leaves transitive wheelhouse and npm manifests for implementation. Former browser/OS versions are isolated acceptance targets. Use their exact binaries with a disposable profile and serving origin, and keep public hosting/browser support independent of these pins. [Registry and wheel evidence](m3-implementation-plan-review-evidence/round-1/toolchain.txt) · [Toolchain plan](../planning/m3-implementation/toolchain.md)

## 9. Machine-readable contracts and P09

Checked all 16 proposed roots and their offline schema reference setup. The helper schema is a sealed definition pool. The shape probe accepted each valid fixture and rejected each shape mutant. The semantic probe accepted 16 example roots and rejected 16 selected inconsistencies. Coverage does not establish a general validator. The following table records the key invariant by root and the disposition.

| Root | Review boundary |
| --- | --- |
| Project config 0.3 | Separate legacy dispatch and common/engineering/portal checks. Verify invalid overridden leaves and original byte charge. |
| Build result 0.1 | Required result slots and nullable representations exist. Stage/status/identity consistency must be specified and checked exhaustively (002). |
| Normalized input 1 | Counts, mode and graph shapes exist. Scope binding/authority is underdetermined (003). Check exact released keys and one usage per declaration. |
| Portal manifest 0.1 | Inventory excludes its own bytes, binds proof path and both digest identities. Verify actual regular tree and exact provenance across versions. |
| Portal data 0.1 | Generation and shard kind discriminants exist. Large-row reconstruction and portable browser digest verification are incomplete (006). |
| Identities 1 | Distinct generation/content domains and ordered inventory suffice as a starting preimage. Bind generator/assets/templates and typed provenance. |
| URL state 1 | Public state is closed. Separate it from personal saved state (004). |
| Workspace 0.1 | Root partition and revision can support CAS. Private saved state and exact linked exchange invariants remain gaps (004, 005). |
| Workspace backup 0.1 | Five-key exact project/payload binding. Admission closure follows from the canonical budgets, with missing combined evidence (008). |
| Feedback 0.1 | Selected immutable contributions require exact kind, typed keys, current head equality and predecessor checks at ingress. |
| Engineering handoff 0.1 | Original/projection/review fields are separate. Verify exact authorized selection and constant authority notice. |
| Feedback response 0.1 | Shape supports partial context. Validate resolved and unresolved graph relationships consistently (005). |
| Disclosure projection 0.1 | Required correlation tuple, exact values and omission statuses represented. Preimage derivation works for independent mixed fixture. |
| Context profiles 1 | Stable-target, fingerprint and unavailability discriminants exist. Sample validator checks only a representative subset of actual released selectors. |
| Supplemental resources 0.1 | Replicable logical key, bytes and digest; enforce classification/authority and stream counting, plus exact replay receipt. |
| Managed transaction 1 | Closed journal and association states exist. Complete the discoverable durable bootstrap and recovery proof (001). |

**P09 is an implementation-plan blocker.** The issues above concern specifications of the mechanisms and their independent controls. Native and browser executions of a corrected product remain separate.

## 10. Native filesystem feasibility and recovery

Linux `openat`, `flock`, `renameat2(RENAME_NOREPLACE)` and birth evidence were exercised on disposable overlayfs. The probe confirmed no-follow behavior, cross-process exclusion, occupied-target preservation, rename/reversal, namespace sync calls and continuity of birth identity. It did not establish ext4 persistence, APFS behavior, or NTFS behavior. Apple's documented `RENAME_EXCL` is capability-dependent. Microsoft documents relative single-name renames with a parent handle, required DELETE access, no-clobber behavior, and directory rename restrictions when descendant files are open. Explicitly close the verifier's descendant handles at the appropriate transitions. Keep the parent and exclusion lock for the entire transaction and reopen/reverify identities after moving. File flush does not establish Windows namespace persistence. Resolve supported barriers explicitly and preserve ambiguous candidates.

The physical identity and no-ID continuity design correctly requires root, parent, exact leaf, current tree birth identity, logical source/project binding, active manifest digest and a trusted association. A matching D52 UUID can authorize verified occupied replacement with the other guards satisfied. D52 never obtains authority from equal logical keys or unavailable engineering identity. Use independent external path proof where an in-root exclusion proof would require prohibited Git inspection. The 20-case table is a useful recovery outline. It leaves bootstrapping/discovery and independently observable state fields incomplete, most notably in FS-J01/J06/J12/J19. [Filesystem design](../planning/m3-implementation/filesystem.md) · [Recovery matrix](../planning/m3-implementation/fixtures/recovery-cases.tsv) · [Native API evidence](m3-implementation-plan-review-evidence/round-1/platform-docs.txt)

## 11. Canonicalization and deterministic identity

Replayed 2,625 shared lexical vectors independently in Python and JavaScript, 17 domain and canonical digests in each, and 55 Python five-state operator cases. The JS float oracle derives the exact binary64 rational and checks rounding neighbors. Python uses released-compatible number restitution, so the two mechanisms are materially independent even though the input and expected corpus are shared. Six independent literal inputs agreed across both decoders, including subnormal rounding and rejection cases. Additional controls ran through released YAML parsing and independently derived SHA-256 with OpenSSL. `9007199254740993` survives the released integer boundary, `1e2` becomes `100.0`, `-0` becomes `0`, `-0.0` retains sign, and quoted `"1e2"` stays text. U+E000 sorts before U+1F600 and values retain exact scalar sequences. Duplicate decoded keys, unsupported escape sequences, invalid UTF-8, surrogate and nonfinite rejections must occur before conversion or schema materialization. Carry lexical numeric type through static/import decoding, schema validation and IndexedDB/binary encoding where relevant. A JavaScript Number round trip loses the large integer, and materialized Python YAML has already defined the accepted normalized numeric value.

Artifact route hash addresses exact UTF-8 ID. Generation includes normalized facts, semantic settings, version and digest-pinned templates/assets/resources. Content digest hashes ordered inventory and the manifest excludes itself. Context, original, projection and package preimages have distinct domains; verify all exclude their own digest and transport/identity fields as specified. `generation.json` can carry the preimage independently of the manifest. The probe uses a one-byte placeholder for HTML, so it establishes digest graph arithmetic. Semantic correspondence of actual output, resource classification and same-byte replay still requires independent acceptance. [Probe evidence](m3-implementation-plan-review-evidence/round-1/planning-probes.txt) · [Boundary derivations](m3-implementation-plan-review-evidence/round-1/independent-results.txt)

## 12. Rendering and frontend security

Static pagination and routes can expose all available authored values, exact typed relations, diagnostics/rule/waiver populations and status with JavaScript off. One generation identity anchors each page. The proposed enhancement design addresses stale shards, five-state filters, No outcome, known-zero versus unavailable, canonical BFS and independently addressable hierarchy occurrences. Exhaustive static alternatives must remain available when bounded interaction truncates. The explicit authored field list and deterministic relevance admit independent verification, including excluded related/private text. Pin normalization data and test sort/relevance across runtimes and Unicode boundaries.

Escaping, inert unsupported Markdown, allowlisted typed text/DOM sinks, same-origin digest checks, no implicit navigation/fetch and independent authored-copy controls are appropriate. CMP-002 must keep imported/workspace images inert and render exact bytes only for authorized PNG/JPEG/WebP. Test parser consistency, malformed and multi-frame classifications, capped metadata/decompression work, independent format decode and exact input/output hashes. CSP is defense in depth. Browser HTML, JSON, Clipboard behavior, workspace export, manifest and auxiliary/search data require distinct checks. Use the same portal as an offline static site without runtime CDN, backend or external API. The proposed browser digest and chunk boundaries need correction (006). Coverage, evidence assessment and impact inference are outside the proposed design. [Consultation](../planning/m3-implementation/consultation.md) · [Approved rendering](../architecture/m3-rendering.md)

## 13. Workspace, exchange and D53

Origin opt-in before opening local storage, temporary/no-ID isolation, UUID project partition, and single readwrite transaction CAS are feasible. Use confirmation against the latest token, same-transaction get/put, clear only the exact partition, and report success on transaction completion. Snapshot replacement, atomic migration, CAS readback, quota/eviction and a pending export path preserve availability semantics. A→B→A allocates a new revision from the current head; an identical export reuses the current original and keeps receipts independent. Reviewed immutable equality, unresolved predecessor handling, preserve-both remap scope, existing exact projection retention, and irreversible local erase. Require consistent tombstone guards and reference checks across feedback, response, backup merge, migration and explicit replacement, with full-restore effects shown before commit. The draft's public grammar cannot encode all saved local state, and response reference bindings are incomplete.

The original tuple, attribution, type, target and body are mandatory. Full forwarding is byte-exact. The mixed independent example selects title and fingerprint bundle, marks snapshot omitted in original and updated time unavailable in original, and leaves original digest absent. Its projection SHA-256 is `035d1b42e6f0a5ca055ea241d9c764f44045da611cc8e27f207ab0cbe233090f`. Distinct reviewer authorship and optional original digest selection must remain explicit. The author's 20 projected selections cover selected values and omission labels. Its seven returned surfaces share one function, with preview and JSON the same string, metadata only the projection ID and index only its fingerprint. It cannot establish independent preview generation, full package/filename confidentiality, real auxiliary search state or runtime sink behavior. Keep the partial-context response tied to the exact original revision and expose selected personal reviewer and disposition only for the explicit active record. Issues 005 and 007 define the missing controls. [Workspace design](../planning/m3-implementation/workspace.md) · [Independent mixed example](m3-implementation-plan-review-evidence/round-1/independent-results.txt)

## 14. Budget and procedure assessment

| Proposed values | Independent disposition before approval |
| --- | --- |
| Media 8 MiB each, 64 MiB total, 512 unique files, 256 patterns × 1,024 scalars | Keep candidate magnitudes. Define whether charge is by eligible logical path or unique emitted digest, and whether retries/read attempts count. Keep bytes and omitted reference count observable. |
| Raster 8,192 per axis, 16,777,216 pixels, 64 MiB RGBA, one static frame, 134,217,728 pixels/build | Keep as distinct counters, with exact format-backed controls and an explicit charge for metadata, decode attempts and codec working memory. RGBA and pixel limits are mathematically coupled. |
| Tree 1 GiB / 200,000 files / 240 ASCII bytes per relative path / 120 per segment | Keep as proposed operational generation caps. Account for manifest/proof, prior tree, staging and transaction-space demand independently. Record platform full path preflight without changing logical source paths. |
| Shard 256 KiB target, 16 MiB hard max, directory 256 KiB target, bootstrap 64 KiB eager / 8 MiB hard | Keep these wire caps only after specifying verified bounded split/reassembly for oversized admitted records. An observed released-valid record uses 18,874,489 canonical bytes. |
| Page default 50, 10–250 supported; query 512 scalars, 32 terms, 32 facets, 32 selections, 4,096 UTF-8 state bytes | Reasonable presentation limits. Specify decoded canonical vs percent-encoded URL budget and byte-count inclusion of LF; use isolated fixture counters where supported grammar admits fewer keys. |
| Search 256 MiB transfer, 64 MiB normalized data, 64 million work units, four batches and 8 MiB cache | Define exact deterministic work and buffering, byte units, canceled-fetch accounting, and cumulative/peak result retention under concurrent tabs. Define bounded spill or bounded ordered selection. Test candidate-term charging when early failure/cancellation occurs. |
| Graph defaults 100/250, ranges 2–500 and 1–1500, depth 0–16, roots 16, 100,000 edge visits; hierarchy 1,000 occurrences / 10,000 checks | Keep counts as presentation/work limits. Verify separate display and processing truncation, nodes/edges after filters, and expected known vs unknown remainder. |
| Exchange 16 MiB, depth 48, 128 keys/object, 40,000 entries/container, 400,000 tokens, text 64 KiB; snapshot 32 KiB and 128 selectors/omissions, nine profiles | Keep hard caps with tests of parser units, valid neighbors and combined limits. Distinguish authored values, decoded UTF-8 text, schema character counts and snapshot semantics. |
| Workspace 12 MiB, 399,980 tokens, depth 47, 40,000 total entity/revision/reference keys, 10,000 annotations, 20,000 each immutable kind, 1,024 groups/lists/views per kind, 128 refs/entity, 4,096 selective records, 16 MiB export | Retain backup arithmetic. Document 10,000 and 20,000 as secondary ceilings subordinate to the token/byte caps, with unit and reachable-neighbor evidence. Align 4,096 count with per-kind package schemas and count rules. |
| CAS 250 ms medium / 1 s near-size; 5 s blocked watchdog | Keep candidate latency and watchdog values. Define percentage/statistic and right-to-abort boundary, distinct from an already-committed CAS. |
| Generation 180 s wall guard / 2 GiB private working set and RSS 100/200/450/900 MiB | Separate enforceable process/resource guard from measured RSS objectives. Define platform mechanism or change 2 GiB to a measurement target; define stage-safe timeout checkpoints. |
| Installed build p95 2/5/20/90 s; usable HTML 1 s desktop / 2.5 s handheld, eager transfer 256 KiB, ready 1.5/3.5 s | Retain as candidate targets until reproducible workload and cell protocols are fixed. Separate desktop/native/mobile/phases and transfer budgets. |
| Search 200 ms warm / 800 ms cold medium, graph 150 ms warm, cancel 100 ms, large search 1.5 s or labeled partial, browser delta 180/350 MiB | Keep candidate thresholds. Pin actual operations, query limits/hit sets and graph workload, cache conditions and success definition. Define when large partial is expected from the dataset/work cap so it cannot bypass timing. |
| Import preview/merge p95 1/2 s at 1 MiB, 4/6 s near maximum | Capture exact package mix, conflicts, maximum workload definition and preview-to-commit metric boundaries. |

The 173-byte, 20-token and one-container backup overhead is constant for every admitted canonical workspace given the two fixed-width UUID strings, constant kind/version, exact five keys and replacement of the inner terminal LF. The maximal canonical backup is 12,583,085 bytes, leaving 4,194,131 bytes under the 16 MiB cap. Cardinality and key counts are unchanged inside the payload. This proves wire closure if workspace admission applies the same token/depth/container/string constraints everywhere, including migration. It does not prove browser quota or restoration. The author's 54 numbered rows passed structural checks; only some byte and parser arithmetic actually ran. Independent M2 validation accepted S/M/L/T at the exact 100/300 through 50,000/250,000 artifact/edge populations. This supplies input feasibility while the performance and combined-limit oracles require correction. [Budget proposal](../planning/m3-implementation/budgets.md) · [Independent workload results](m3-implementation-plan-review-evidence/round-1/workloads-and-record-size.txt)

## 15. Acceptance registry and P10

Counted **93 approved requirements** (85 in the M3 file plus eight promoted original requirements), **88 approved cases**, **140 criteria**, **53 decisions** and **2,251 unique observations**. Checked reciprocal case/requirement mappings, normative locators, package assignment, unique addresses and NOT_RUN. The detailed ledger covers all 140 criteria. Both fixture materializations produced 19 roots and 40 identical files. The author's released-fixture probe independently validated eight roots using installed M2 in this review. A root being released-valid establishes availability of sample inputs. For example, the generated diamond/hierarchy contain no test case T required by R2-23/R2-24, and the catalogue variant needed for R2-15 must create an actor and two derivations.

The expansion repeats D53 assertions across R2-41/R2-42, adds a common replay sequence list for three distinct criteria, and attaches mostly the same manual task grid to BASE-04/QA-02. It assigns dedicated-looking addresses to some compound oracles and mismatched environment cells. The source definitions remain available, including the complete approved R2-19 and R2-44 examples. Convert those obligations into executable, independently failing observations and bind exact mutation recipes. **P10 is an implementation-plan blocker.** [Criterion ledger](m3-implementation-plan-review-evidence/round-1/criterion-audit.tsv) · [Independently reproduced probes](m3-implementation-plan-review-evidence/round-1/planning-probes.txt)

## 16. Environments and accessibility

The explicit Ubuntu/ext4, Windows/NTFS, macOS/APFS, Playwright three-engine, desktop branded, physical iOS/Android and AT profiles are proportionate. The CPython manifest contains all four patch values, Pillow wheel matrix was acquired, Node/npm ran, and NVDA's proposed tag resolves. Browser engine manifests provide identifiable automation. Native Safari/VoiceOver, exact signed Android Chrome package, retained iOS image and compatible TalkBack build are acquisition items. Require actual package, OS, browser and AT identities, accessible artifact readback and independent applicability/substitution review. Browser engine emulation can support its own cell. Physical touch, keyboard and screen-reader observations need distinct cells with applicable WCAG 2.2 AA checks, and automated axe output remains separately dispositioned. The current cell expansion misses some identity axes even though the human procedure names them (007). [Platform evidence](m3-implementation-plan-review-evidence/round-1/platform-docs.txt) · [Browser registry readback](m3-implementation-plan-review-evidence/round-1/browser-metadata.txt) · [Environment matrix](../planning/m3-implementation/environments.md)

## 17. Packaging, CI and publication

The design can package prebuilt frontend assets, audit notices and hashes, build an offline Python wheel and exercise a relocated installed-wheel entry point with no Node or external requests. The shared asset lock and final bundled entry points must precede the wheel gate (009). Compare output bytes across OS, handle compatible exact browser assets, preserve historical tests, and pin dependency and workflow action identities when implementing. Maintain exact revisions/digests for every artifact and separate trusted from untrusted execution. Independent eligibility checks require corrected build semantic replay (002).

Technical eligibility, CI review artifact, isolated hosting rehearsal and official publication are four distinct outcomes. Deployment requires separate authorization for the accepted source revision, generator, wheel, exact resources/classifications, payload/digests, audience and destination. Stale jobs need target-scoped serial ordering and authoritative last-success checks. Rollback requires new approval. Treat a provider that cannot prove preservation or stale rejection as a release gate failure. Supplemental bytes must be explicitly classified before the official fingerprint and reproduced with the same classification, even when the bytes match the source. [CI plan](../planning/m3-implementation/toolchain.md#L21) · [Publication contract](../architecture/m3-output-publication.md)

## 18. Planning probe results

| Check | Newly observed |
| --- | --- |
| Trace audit and registry | Exit 0, 2,251 unique NOT_RUN observations, ten acyclic WPs. |
| Contract shape and semantic probes | Exit 0, 16 positive roots, 16 shape negatives, 16 shape-valid semantic negatives. |
| Canonical lexeme and domain probes | Exit 0 in both languages, 2,625 common vectors and 17 digest controls per language. |
| Five-state algebra | 55 individual observations in the Python probe. |
| Disclosure | 20 selection fixtures × seven sample surfaces, four omission states, seven independently omitted mandatory key paths rejected. |
| Backup arithmetic | Exact 12 MiB example, +173 bytes and +20 tokens. Independent general arithmetic derivation and different-content control. |
| Companion rows | 15 build decisions, 20 recovery rows and 54 numeric rows checked structurally. |
| Linux native probe | Exit 0 on overlayfs with temporary paths only. |
| Fixtures and sizes | Eight M2-valid generated roots. Independent duplicate materialization matched. Released M2 accepted all four synthetic workloads and the oversized logical record. |
| Additional independent controls | Contradictory terminal states, mismatched diagnostic scope, private-state shape, response identity links, mixed D53 selection, and combined workspace limit challenged. |

[Author probe commands and results](m3-implementation-plan-review-evidence/round-1/planning-probes.txt) · [Review audit source and results](m3-implementation-plan-review-evidence/round-1/)

## 19. Risk dispositions

| Risk | Disposition | Residual risk and owner |
| --- | --- | --- |
| P01 | `IMPLEMENTATION_PLAN_BLOCKER` in its journal/discovery portion | Correct 001, WP03. Native barriers and ACL verification remain acceptance work. |
| P02 | `IMPLEMENTATION_PLAN_BLOCKER` at selected-scope interface | Correct 003, WP01/02/08. Same-run producer feasibility is established. |
| P03 | `PROPOSED_TECHNICAL_CHOICE` for canonical bytes | WP01/04/06. Independent number vectors support the choice. Address wire assembly/availability in 006. |
| P04 | `ACCEPTANCE_EVIDENCE` for native format behavior | WP04. Exact byte/media proof, bounded codec controls and maintenance intake remain. |
| P05 | `IMPLEMENTATION_PLAN_BLOCKER` for local workspace shape and combined admission | WP07/08. Resolve 004/005/008. Browser eviction and environmental quota remain residual. |
| P06 | `PROPOSED_TECHNICAL_CHOICE` for selective serialization | WP08. Exact mixed projection supports the model. Correct distinct sink oracle and response linkage in 005/007. |
| P07 | `ACCEPTANCE_EVIDENCE` for actual native executions | WP10. Correct missing procedure axes via 007/008. Missing required evidence stays blocked. |
| P08 | `RELEASE_OR_PUBLICATION_DELIVERABLE` | WP09. Actual provider, audience, destination and authorizations remain separate. Verify exact consumer semantics under 002. |
| P09 | `IMPLEMENTATION_PLAN_BLOCKER` | WP01/02/03/04/06/07/08/09. Resolve machine-contract and native gaps 001–006. |
| P10 | `IMPLEMENTATION_PLAN_BLOCKER` | WP10 with feature owners. Resolve fixture/registry/budget procedures 007–008. |
| P11 | `IMPLEMENTATION_DETAIL` | WP02/03. Independent safe external proof resolves the supported D52 path. In-root path without proven exclusion fails closed. |

## 20. Findings register

### M3-PLAN-001 · Major · Define restartable journal bootstrap and every required recovery outcome

- **Trace.** D26/D44/D52, RSP-REQ-090/109/110, FS-01/03, R2-06/07 and BLD-A05. WP01/03.
- **Evidence.** [Filesystem design lines 5, 25, 36 and 42–46](../planning/m3-implementation/filesystem.md#L25) · [Recovery table lines 2–21](../planning/m3-implementation/fixtures/recovery-cases.tsv#L2)
- **Defect and consequence.** The journal must be found on restart and record owned missing-parent entries. A nonce-derived sibling journal located under the eventual parent has no defined durable discovery anchor before that parent exists. A crash after a missing parent or initial stage is created but before its ownership record becomes reachable leaves a fresh writer without the proof needed to resume or clean up. FS-J01 acknowledges an unowned entry and blocks, but the spec requires restoration when technically possible and allows absent destinations. The matrix also merges observation points or conditional outcomes. FS-J06 combines the post-quarantine crash with the next restart, FS-J12 leaves both prior restoration and unresolved paths possible without separate premises, and FS-J19 omits exact active identity for each participant.
- **Required correction and oracle.** Define the stable, bound journal discovery and ownership record at the first protected existing ancestor, or an equivalent recoverable protocol. Include temp journal, parent creation, stage verification, association commit/remove and cleanup progression with exact expected names/IDs/digests before and after each crash. Split the alternative states into independently addressable conditions. Native controls must close verifier descendants before Windows renames and assert exact identities, disposition, exit, eligibility and unrelated-content preservation in all affected cases.
- **Disposition.** Blocks approval. Owner arbitration is unnecessary.

### M3-PLAN-002 · Major · Validate stage/result consistency at the trusted publication boundary

- **Trace.** D17/D18/D31/D32/D43, RSP-REQ-081/082/095/096/107, BLD-A04/05/08, R2-04 and CI-01/02. WP01/02/09.
- **Evidence.** [Contracts line 8](../planning/m3-implementation/contracts.md#L8) · [Planning validator lines 62–99](../planning/m3-implementation/evidence/semantic_contracts.py#L62) · [Build cases](../planning/m3-implementation/fixtures/build-cases.tsv)
- **Defect and consequence.** The proposed semantic proof compares eligibility reasons and a subset of outcome facts. It accepts a successful eligible activated D52 result with staging or activation set to `not_run`, or destination authorization set to `rejected`. The plan refers to approved stage descriptions but does not bind the repeated stage, destination, setting, validation and payload facts to a complete consumer transition oracle. A coherent-looking result and matching payload bytes alone cannot establish that the normal invocation actually verified a new activation.
- **Required correction and oracle.** Specify the producer and trusted consumer consistency table, including permitted stage transitions, ordered prerequisites, validated-settings projection, envelope versus actual byte/manifest/exit binding, and failure/gate/transport precedence. Independently mutate each stage and result discriminator on both nominal and cleanup/result-failure cases. Show all impossible combinations fail, while valid D52 and warning-only activation retain their approved outcomes.
- **Disposition.** Blocks approval. Owner arbitration is unnecessary.

### M3-PLAN-003 · Major · Make selected diagnostic scope authoritative at every handoff

- **Trace.** D14/D19/D42/D50, RSP-REQ-078/083/111/130/142, NI-01/04/05, CT-04 and R2-08/29/39. WP01/02/04/08.
- **Evidence.** [Architecture lines 22–23](../planning/m3-implementation/architecture.md#L22) · [Contracts line 9](../planning/m3-implementation/contracts.md#L9) · [Scope definition](../planning/m3-implementation/schemas/shared.schema.json#L8739) · [Planning validator lines 111–120](../planning/m3-implementation/evidence/semantic_contracts.py#L111)
- **Defect and consequence.** The approved input requires source/availability of the evaluator-established scope fact and exact context. The closed proposed shape has availability, a loose candidate and nullable context/lifecycle strings, with no explicit producer-origin field or discriminated exact-key mapping. Cardinality alone accepts an established scope for an unrelated diagnostic/candidate, demonstrated in the independent probe. The binding is particularly consequential for hygiene, clipped detail, and absent-current comparison. A wrong binding can convert unavailable evidence into a confirmed comparison state.
- **Required correction and oracle.** Bind qualified selected ordinal and exact released stable identity to a discriminated authoritative producer fact including origin, context, applicable lifecycle and hygiene declaration binding. Define explicit unknown for absent or unprovable scope. Check joins through selection/reduction and shard transport even for equal sort keys. Test swapped or forged sidecars, omitted scope, hygiene-off/waiver-use, clipped rows and the exact R2-39 old/current fixtures. Verify public M2 bytes and call-count parity, with no hidden candidate ledger.
- **Disposition.** Blocks approval. Owner arbitration is unnecessary.

### M3-PLAN-004 · Major · Represent private saved views independently of public share state

- **Trace.** D05/D06/D35/D37/D41/D47/D49, RSP-REQ-069/070/099/101/124, UI-05/09, WS-05/08 and R2-21/32. WP01/06/07.
- **Evidence.** [Workspace schema lines 95–133](../planning/m3-implementation/schemas/workspace-0.1.schema.json#L95) · [Plan consultation states](../planning/m3-implementation/consultation.md#L38) · [Approved consultation line 32](../architecture/m3-consultation.md#L32)
- **Defect and consequence.** The plan retains saved private predicates locally, but the closed saved-view schema refers to the public URL grammar, which excludes them. A private favorite selection is rejected by the workspace schema. A runtime implementer would have to drop the state from backups or invent another admission grammar and reference treatment.
- **Required correction and oracle.** Define a closed local view grammar and reference checks for active project, lists, and compatible personal predicates, with a specific projection to public state. Add a round trip for public plus private selections through local save, reload, backup and restore, and independently compare previewed public URL bytes with exact exclusions.
- **Disposition.** Blocks approval. Owner arbitration is unnecessary.

### M3-PLAN-005 · Major · Bind D53 response references to the exact original and projection

- **Trace.** D39/D49/D51/D53, RSP-REQ-100/101/103/139/146, FB-02/03, WS-07 and R2-35/36/43. WP01/07/08.
- **Evidence.** [Workspace steps 3–6](../planning/m3-implementation/workspace.md#L11) · [Contracts lines 14–16](../planning/m3-implementation/contracts.md#L14) · [Response schema around line 2317](../planning/m3-implementation/schemas/workspace-0.1.schema.json#L2317) · [Planning validator lines 175–211](../planning/m3-implementation/evidence/semantic_contracts.py#L175)
- **Defect and consequence.** The exact original tuple and optional partial-context reference are structurally expressible. The plan does not define the cross-record oracle when a known projection belongs to a different original revision or when such a mismatch becomes known after out-of-order arrival. Both sample validators accept a response pointing at a known projection of a different exact revision. The response probe also accepts a self predecessor. Without authoritative binding and late-join rules, incompatible partial context can appear resolved or create conflicting retained metadata.
- **Required correction and oracle.** Define equality across response original tuple, resolved projection original tuple, optional fingerprint and originating reviewer record; keep unknown and deleted refs separately labeled. Apply predecessor equality/acyclic checks and late contradictions consistently across import, merge, migration and restore. Test known mismatch, late contradiction before/after exact original, self/cyclic predecessor, deletion, duplicate replay and unchanged transaction state. The original remains the only response correlation key.
- **Disposition.** Blocks approval. Owner arbitration is unnecessary.

### M3-PLAN-006 · Major · Specify portable verified loading and bounded oversized logical rows

- **Trace.** D20/D22/D29/D30/D40/D46/D48, RSP-REQ-084/086/089/092/093/094, UI-01/03, DET-01/03 and QA-04. WP01/04/05/06.
- **Evidence.** [Consultation lines 7–9 and 19](../planning/m3-implementation/consultation.md#L9) · [Toolchain line 14](../planning/m3-implementation/toolchain.md#L14) · [Budget line 10](../planning/m3-implementation/budgets.md#L10) · [Portal-data schema](../planning/m3-implementation/schemas/portal-data-0.1.schema.json) · [Released size control](m3-implementation-plan-review-evidence/round-1/workloads-and-record-size.txt)
- **Defect and consequence.** A released-valid 3 MiB Markdown body expanded to an 18,874,489-byte canonical record, beyond a single 16 MiB shard without approaching the engineering byte limits. The plan says to split such rows, while the closed directory/shard schema has no fragment identity, count/order, final length or digest and reassembly budget. Digest verification uses native Web Crypto, whose SubtleCrypto is restricted to secure contexts. Validation on loopback alone will miss loss of compatible HTTP enhancement on non-loopback origins unless the plan provides a portable digest path and documents where private storage/export capabilities degrade.
- **Required correction and oracle.** Freeze an authenticated-by-expected-digest, bounded fragment or equivalent streaming representation by logical record and generation, with exact cross-boundary text/number preservation. Bind it into the inventory and client error handling. Establish the static and supported interactive HTTP(S) transport assumptions, availability and an offline digest mechanism where required. Test the oversized M2 record, split thresholds, missing/mixed fragments, nested plain HTTP without secure-context privileges and secure/loopback controls. [SubtleCrypto availability](https://developer.mozilla.org/en-US/docs/Web/API/Crypto/subtle)
- **Disposition.** Blocks approval. Owner arbitration is unnecessary.

### M3-PLAN-007 · Major · Turn P10 registry counts into independent executable acceptance procedures

- **Trace.** D04/D09/D27/D28/D34/D47/D48/D51/D53, RSP-REQ-068/073/091/098/118/126/127/147/149, BASE-04, QA-02/07, R2-15/23/24/42/44/46 and related rows in the ledger. WP05/06/08/10.
- **Evidence.** [Input generator lines 48–73](../planning/m3-implementation/evidence/acceptance_inputs.py#L48) · [Observation expander lines 34–99](../planning/m3-implementation/evidence/observation_registry.py#L34) · [Oracles around R2-44](../planning/m3-implementation/fixtures/observation-oracles.tsv#L105) · [Criterion ledger](m3-implementation-plan-review-evidence/round-1/criterion-audit.tsv)
- **Defect and consequence.** R2-15's named catalogue requires an actor and two derivations absent from the source. R2-23/R2-24's graph recipe references a verifying test absent from both named graphs. R2-44 folds major states into one-line assertions and omits distinct X/Y disposition expected sets, combined-filter set, explicit selected reviewer identity and absence after clear. The common manual grid fails to represent exact Windows branded browser/AT pairs and the paired Android keyboard-only lane; touch reuses keyboard-oriented tasks. Some numerical safety rows populate performance cells. Ordinal observation IDs can silently change meaning when earlier prose clauses move. These errors let missing behavior appear addressed by the count.
- **Required correction and oracle.** Supply legal criterion-specific variants or exact transformations, bind independent expected data for each obligation, use stable semantic ID suffixes, and declare actual browser/OS/AT/input applicability per task. Add separate machine-readable disposition rules for missing, skipped, failed and successful evidence. Independently materialize and inspect referenced fixtures, compare every approved obligation to its assertion and demonstrate that injected missing rows fail rollup. Compare preview, serialized package, filenames, local auxiliary index and canonical preimage using independent D53 oracles.
- **Disposition.** Blocks approval. Owner arbitration is unnecessary.

### M3-PLAN-008 · Major · Correct unreachable budget fixtures and specify how performance targets apply

- **Trace.** D28/D34/D37/D48/D49, RSP-REQ-088/092/093/098/101, QA-03/04/05/06 and WS-08/09. WP01/04/06/07/10.
- **Evidence.** [Budgets lines 13–27 and 35–39](../planning/m3-implementation/budgets.md#L13) · [Boundary cases lines 26 and 44–55](../planning/m3-implementation/fixtures/boundary-cases.tsv#L44) · [Companion assertions lines 33–49](../planning/m3-implementation/evidence/companion_cases.py#L33)
- **Defect and consequence.** B45 promises 10,000 legal annotations with competing caps unclipped. A minimum-shaped annotation costs 61 tokens; 10,000 require at least 619,999 even before the workspace envelope. The 399,980 token cap binds first. Other rows need attainable shapes, independent isolated counter tests, and combined negative cases. The 54-row probe checks table structure. Medium/near-limit import state, graph workload, large-search partial acceptance, exact timing cells and enforceability of the 2 GiB target guard are insufficiently defined to produce repeatable approval evidence.
- **Required correction and oracle.** Explicitly make independently unreachable numerical quotas secondary and test both standalone counters and largest reachable legal populations with controlling-cap outcomes. Add test points at size, depth and token intersections for backup closure. Pin package manifests and exact query/graph/workload/cache/device cells, operation start/end markers, partial-success rules, and generator guard mechanism or target classification. Preserve historical limits and choose any numeric replacements before human budget approval.
- **Disposition.** Blocks approval. Owner arbitration on functional behavior is unnecessary. Numerical values and execution criteria need the existing human budget approval.

### M3-PLAN-009 · Minor · Place the final wheel gate after real frontend assets

- **Trace.** D21/D22/D31/D34, RSP-REQ-085/086/098, BASE-02/03 and CI-03. WP06/08/09/10.
- **Evidence.** [WP09 dependencies and gate](../planning/m3-implementation/work-packages.json#L10) · [Bundled assets](../planning/m3-implementation/toolchain.md#L19)
- **Defect and consequence.** The WP09 DAG allows completion once WP02/03/04 finish, while the wheel acceptance deliverable needs bundle inputs from WP06 and the workspace/exchange runtime. A scaffolding wheel could satisfy the declared dependency graph before it can exercise the requested entry points.
- **Required correction and oracle.** Keep early packaging work parallel and require the finished runtime entry points and hashed bundles at the final immutable installed-wheel checkpoint. On a clean relocated install, verify the artifact and generated view behavior with no Node or external network.
- **Disposition.** Nonblocking independently. Owner arbitration is unnecessary.

## 21. Remaining plan blockers

Eight Major, one Minor, zero Critical, zero Observation findings. Resolve M3-PLAN-001–008 and regenerate P09 and P10 evidence. The filesystem mechanisms are plausible and the single-run evaluation architecture fits released M2. The blockers are in specified representation, ordering, verification and evidence conditions.

## 22. Owner decisions

No new functional decision or specification change is required on the evidence reviewed. The owner still needs to approve the revised exact plan, numerical limits and acceptance procedures after independent re-review. Any future environment substitution needs explicit reviewed applicability through the existing process. Implementation authorization, eventual acceptance and official publication each require their own owner decision.

## 23. Future implementation and acceptance obligations

After the existing approval and authorization gates, run installed-wheel and historical parity across supported Python/OS cells, native process-crash/recovery/ACL/rename matrices on ext4/APFS/NTFS, real browser storage and multi-tab fault cases, full D53 sink confidentiality, codec/wheel and cross-OS byte reproducibility, physical mobile/AT and manual accessibility workflows, and fixed performance workloads. Obtain exact vendor images/packages or review substitutes. Rehearse hosting on the isolated approved target and verify unchanged prior content on a denied/stale operation. Official publication requires exact immutable inputs, target and audience authorization. Every M3 runtime observation is still NOT_RUN.

## 24. Readiness

**M3_IMPLEMENTATION_PLAN_NOT_READY_FOR_APPROVAL**

Revise P09 and P10 against the findings, record corrected planning probes and submit the new pinned revision for independent follow-up. The approved specification remains controlling.
