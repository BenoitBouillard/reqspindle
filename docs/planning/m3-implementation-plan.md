# Original M3 implementation plan — suspended for scope reduction

**Historical approved plan; not authorized for further implementation.** The owner has approved a [reduced scope](m3-scope-reduction.md). Codex must revise this plan against the [new portal contract](../architecture/m3-portal.md) before the combined review and renewed authorization. The original plan and supporting documents, including budgets and the observation registry, remain historical evidence at `96ca23abf2041f3f399cff5704f09b2245487e7e`. The following content describes the original scope only.

## Basis and scope

The owner approved specification commit `f923f8579c185fb8707a454774b288882520c8c9`, tree `ea4259a2556dad71f1e9546dbba83b2cf0c5bc66`. The promoted engineering baseline was `1e3fbd4fefce746599a01daf8f05da36a8228124`, tree `6046347029e8cbfedd2fba1387680340c7e2810d`. Planning artifacts are isolated in this directory and its companion directory. The [approval record](../reviews/m3-baseline-approval.md) governs implementation, acceptance and publication authority. All 27 independent specification findings were resolved at the approved gate.

An installed wheel from v0.2.0 validated clean copies of both revisions with byte-identical repeat outputs and exit 0. Both yielded 339 artifacts, 797 resolved typed relationships, 23 files, complete evaluation and valid integrity. The approved lifecycle promotions account for 11 new warnings and expected policy count transitions. The 57 historical warning records survive unchanged. The Linux M2 regression rerun reported 990 passes and one Windows-only skip; M1's 79 passes and one Windows-only skip are archived independent evidence. [Baseline and M2 assessment](m3-implementation/baseline.md)

## Proposed implementation

Open and validate configuration once. Capture authoritative adjudication and restitution facts from the same existing evaluation. Deep-freeze the normalized handoff. Generate static pages with exhaustive no-JavaScript consultation, verify bytes and inventory, activate through managed recovery under physical exclusion, then qualify the new result for the technical publication gate. Keep a versioned static data boundary for the bundled TypeScript client. Keep workspace and exchange data in the user's browser with explicit origin-scoped storage activation, revision-checked atomic transactions and exact projection/export preview.

Use Python, Jinja2, markdown-it-py with allowlisted tokens, the existing JSON Schema validator and Pillow. Use TypeScript/esbuild and pinned Node/npm in build and test. Use browser-native IndexedDB and a bundled local client with no remote runtime dependencies. The highest-risk seams are managed filesystem replacement and cross-platform recovery, exact selected diagnostic scope after restitution, canonical cross-language bytes and D53 selective disclosure.

| Deliverable | Reference |
| --- | --- |
| Git, lifecycle and released implementation | [Baseline and assessment](m3-implementation/baseline.md), [planning evidence](m3-implementation/evidence/) |
| Module ownership, IFC-001–005 and build state | [Architecture and build orchestration](m3-implementation/architecture.md) |
| Confined paths, locking and phase recovery | [Managed filesystem design](m3-implementation/filesystem.md) |
| Static content, progressive enhancement, threat model | [Consultation and rendering](m3-implementation/consultation.md) |
| IndexedDB, review, comparison and exchange | [Personal workspace design](m3-implementation/workspace.md) |
| Exact candidate structures and semantic constraints | [Contract semantics](m3-implementation/contracts.md), [schemas](m3-implementation/schemas/), [fixtures and vectors](m3-implementation/fixtures/) |
| Dependencies, installed wheel and trust-bound CI | [Toolchain and CI](m3-implementation/toolchain.md) |
| Numerical security/performance limits and workloads | [Budgets and protocol](m3-implementation/budgets.md) |
| Bidirectional requirements/criteria/cases and observations | [Criterion index](m3-implementation/criterion-plan.json), [observation registry](m3-implementation/observation-registry.json), [verification plan](m3-implementation/verification.md), [environment matrix](m3-implementation/environments.md) |
| Dependency graph and integration checkpoints | [Work packages](m3-implementation/work-packages.md), [machine-readable DAG](m3-implementation/work-packages.json) |
| Risks, limitations and authorization gates | [Risk register](m3-implementation/risks.md) |

WP01 precedes WP02 single-run build, WP03 filesystem, WP04 generation and WP07 storage. WP04 feeds the static and interactive work WP05→WP06. WP06 and WP07 converge at WP08 exchange; WP02–04 support early WP09 packaging/CI. Its final asset-bearing wheel gate additionally requires WP06 and WP08. WP10 integrates and verifies both branches. The authoritative budget table proposes 8 MiB/resource and 64 MiB total media, 1 GiB generated tree, 16 MiB exchange package, 12 MiB workspace, with separate browser presentation and native performance targets. Tests must distinguish bounded displays from engineering validity.

## Round-one corrections and follow-up gate

The independent review of `2ac40db37e6d0c2fa39b161428a4bebba7ab9973` (tree `db1092bbdbeb2ef463f0807645de75e8a8bc1893`) is archived at `6da6de9e728a9456b3212043db1c0437f7ff20f3` (tree `a68aa3826483f00fc6873bffa2db22cb19dd6aaa`). It identified eight Major approval blockers and one Minor finding. The revised plan adds addressed counterexamples and exact follow-up controls for those findings.

| Finding | Revised planning deliverable |
| --- | --- |
| M3-PLAN-001 | Stable ancestor journal discovery, reservation and identity protocol, distinct crash and restart states, and Windows descendant-handle transitions. [Filesystem](m3-implementation/filesystem.md) |
| M3-PLAN-002 | Terminal prerequisites and verified delivery checks plus four positive stage lanes and 56 mutation/transport/payload controls. [Architecture](m3-implementation/architecture.md) |
| M3-PLAN-003 | Same-run selected ordinal, exact post-restitution record digest and discriminated lifecycle/hygiene scope. [Contracts](m3-implementation/contracts.md) |
| M3-PLAN-004/005 | Closed private saved views with public-only sharing and atomic exact response-to-projection/review/predecessor binding. [Workspace](m3-implementation/workspace.md) |
| M3-PLAN-006 | Verified descriptor and fragment assembly, portable bundled SHA-256, oversized released-M2 record and nonsecure HTTP acceptance cells. [Consultation](m3-implementation/consultation.md) |
| M3-PLAN-007 | Specific valid criterion fixtures, separate reviewer/filter transitions, stable semantic evidence addresses, modality-specific cells and missing-result rollup controls. [Verification](m3-implementation/verification.md) |
| M3-PLAN-008 | Reachable combined workspace/backup boundaries and frozen input, cache, timing and success conditions. [Budgets](m3-implementation/budgets.md) |
| M3-PLAN-009 | Real frontend and workspace bundles required at the final relocated offline wheel gate. [Work packages](m3-implementation/work-packages.md) |

P09 and P10 remain open pending independent follow-up disposition. This revision proposes corrections for review. Review the [correction probe evidence](m3-implementation/evidence/round1-correction-results.txt) with the intact independent archive. All proposed M3 runtime observations remain NOT_RUN. The numerical limits and acceptance procedures require the existing human gates after independent follow-up. No additional owner functional decision was identified.

## Round-two follow-up corrections

The owner-reported independent follow-up reviewed `89562994655addf4c3f79c020fd12c4b1db773da`, tree `b5ba7db6e368bc72ecf1130782a8d25140fca378`. It closed six Major findings and the Minor wheel-gate finding at the planning level. P09 remains open on M3-PLAN-002 and P10 remains open on M3-PLAN-007 pending independent verification of this revision.

- The trusted-consumer planning verifier checks exact D52 validation values before deciding technical eligibility. The author probe rebuilds the portal, bootstrap, inventory and manifest around each independently false field and confirms semantic rejection despite consistent hashes.
- The expanded BLD-A04 matrix pins 470 expected outcomes. It covers each applicable policy, cleanliness, cleanliness requirement, gate and activation combination, plus rejection before evaluation. The receipt gate binds the observation to the exact wheel and oracle and checks canonical observed-result evidence against the expected result. Missing or misbound receipts, conflicting actual results and unsupported PASS labels block aggregation.

[Round-two author probes](m3-implementation/evidence/round2-correction-results.txt) · [Policy matrix](m3-implementation/fixtures/build-policy-matrix.tsv) · [Receipt disposition contract](m3-implementation/fixtures/evidence-disposition.json)
