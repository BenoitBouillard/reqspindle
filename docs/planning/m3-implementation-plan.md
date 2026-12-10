# ReqSpindle M3 implementation plan

**Planning status** `M3_IMPLEMENTATION_PLAN_READY_FOR_INDEPENDENT_REVIEW`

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

WP01 precedes WP02 single-run build, WP03 filesystem, WP04 generation and WP07 storage. WP04 feeds the static and interactive work WP05→WP06. WP06 and WP07 converge at WP08 exchange; WP02–04 converge at WP09 packaging/CI. WP10 integrates and verifies both branches. The authoritative budget table proposes 8 MiB/resource and 64 MiB total media, 1 GiB generated tree, 16 MiB exchange package, 12 MiB workspace, with separate browser presentation and native performance targets. Tests must distinguish bounded displays from engineering validity.

## Planning verification and review gate

The pre-completion checkpoint was `d2422ca417c873c8d0827390fa6ae9995a68a66e`, tree `aa7df64cdcd3a3d6dc9b9b42e3e0c0e5f3873120`. The completion change preserves its historical evidence and confines edits to planning material. Eight components and five interfaces retain their ownership across ten acyclic work packages.

- P09's technical design covers scoped native filesystem handles, no-clobber recovery and compound failure cases, exact typed number/Unicode canonicalization, selective disclosure and semantic invariants across contract roots. The evidence includes Linux overlayfs feasibility checks, CPython/Node golden vectors, 16 semantic root pairs, linked portal proof and disclosure cases. Native ext4/APFS/NTFS durability, product decoder and browser security remain implementation acceptance obligations.
- P10 has a registry of separately addressable proposed observations across 93 requirements, 88 cases, 140 criteria and 53 decisions, with fixed fixture recipes, decision tables, manual workflows and proposed environment cells. The released M2 wheel validated eight generated fixture roots. Each future M3 result remains NOT_RUN. Mobile vendor package acquisition and branded device build readback are execution prerequisites with explicitly reviewed substitution if required.
- The budget protocol reserves 173 UTF-8 bytes, 20 tokens and one container layer for a complete JSON backup. Candidate performance remains unmeasured; historical timing evidence is unchanged. The owner approves budgets and implementation in their separate gates.
- No new owner functional decision was identified. Submit this exact committed revision for independent technical plan review, with the [recorded probe commands and results](m3-implementation/evidence/completion-probes.txt). The separate approval and authorization gates govern any implementation, acceptance or deployment.
