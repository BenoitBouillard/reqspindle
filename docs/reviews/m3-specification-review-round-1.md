# M3 Independent Specification Review

## Executive Summary

**Hold the M3 baseline.** The draft captures the intended read-only engineering workbench and the independent review workspace, and all 39 recorded decisions have draft requirement and test links. Several commitments still lack a contract that can be implemented and verified consistently. The most serious issues are the conflict between complete authored content and credential exclusion, and the lack of a defined same-origin trust boundary for private browser data. The build state model, staged replacement, feedback exchange and acceptance oracles also need resolution before baseline approval.

The installed M2 validator accepted the pinned M3 artifact graph with 240 unique artifacts and 526 typed edges. Validation exited 0 with valid integrity, complete evaluation and 57 nonblocking policy warnings. Those warnings are identical to the released M2 baseline. The M2 regression suite yielded 990 passed and one Windows-only skip. The historical M1 suite yielded 79 passed and one Windows-only skip.

## Reviewed Baseline

| Item | Verified reference |
| --- | --- |
| Repository | [BenoitBouillard/reqspindle](https://github.com/BenoitBouillard/reqspindle) |
| Approved M2 | Remote annotated tag `v0.2.0`, tag object `e29ac480eff7893b9b030b57395f0d87419b67ec`, peeled commit `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` |
| Proposed M3 | Remote branch `spec/m3` at `08950fbff7d5b6d9ef0e414fc5f161357aa9132e` |
| Target release | `v0.3.0`, proposed |
| Historical test baseline | `v0.1.0`, peeled commit `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f` |

Remote references were checked with `git ls-remote` and matched the isolated checkouts. The annotated M2 tag is unsigned (`git tag -v` exited 1 with “no signature found”). Reference verification establishes the requested Git identities. The project owner's M2 acceptance is recorded separately in `docs/reviews/m2-acceptance.md`. The M3 draft and decision register reserve formal baseline approval and implementation authorization for later human action.

## Review Scope and Method

Reviewed D01–D39, REQ-016–023 and REQ-065–103, UC-017–025 and the applicable older use cases, TST-034–072, components and interfaces, M3 open questions, roadmap, risk register, architecture and data/relationship contracts, ADR-003 and ADR-009–011. Compared them with the M1/M2 CLI, configuration, policy, report, input, and transition contracts, acceptance catalogues and approval/verification records. Inspected the released collector, evaluator, policy and restitution handoffs, dispatch and schemas, packaging and CI. The coverage matrix distinguishes a written obligation from an operationally specified behavior and a usable acceptance oracle.

All investigation used separate clones and virtual environments outside the reviewed checkout. The report and evidence are outside the repository. Findings describe specification defects or expressly identified risks. No M3 implementation, approval, lifecycle change, commit, push or deployment was performed. References to source paths and line numbers below use the pinned M3 tree unless identified as historical.

## Repository Validation Results

Linux x86-64 kernel 6.18.64, CPython 3.12.14, Git 2.56.1, pytest 9.2.0, PyYAML 6.0.4 and jsonschema 4.26.0. Wheels were built from exact approved source commits using separate virtual environments. M2 wheel SHA-256 `86a4383656e7524b6809f2f5f553f07f55095c725f4ad893f03a47e8ea767639`. M1 wheel SHA-256 `9e644d9074d0e10fd67b2cb423ac92ad99315107d96451ac08cc0cbf7a3058b0`. These are the locally built wheels.

| Executed command | Exit and result |
| --- | --- |
| `git ls-remote origin refs/heads/spec/m3 refs/tags/v0.2.0 'refs/tags/v0.2.0^{}'` | 0, matched pinned references |
| `python -m venv venv` then `venv/bin/python -m pip --disable-pip-version-check wheel --no-deps --wheel-dir dist ./m2` and `venv/bin/python -m pip --disable-pip-version-check install 'dist/reqspindle-0.2.0-py3-none-any.whl[dev]'` | 0, installed 0.2.0 from pinned M2 source |
| `venv/bin/reqspindle validate --project m3 --format json` | 0, report 0.2, clean pinned HEAD, 23 files, 240 artifacts, integrity valid, evaluation complete, compliance non_compliant, 57 warnings, 0 errors/infos/waived |
| `venv/bin/reqspindle validate --project m2 --format json` | 0, report 0.2, clean pinned HEAD, 16 files, 141 artifacts, identical 57 diagnostic objects |
| `venv/bin/reqspindle rules --format json` and `venv/bin/reqspindle policies --project m3 --format json` | Each 0. Rules 0.1 exposed 43 entries. Policies 0.1 exposed 15 effective rows, matching validation, and no waivers |
| M3 validation repeated and compared with `cmp evidence/m3-validation.json evidence/m3-validation-repeat.json` | Both 0. Identical bytes, SHA-256 `f8a8f60e2b52051361b9ed93a8400bba08a08f7d0d37fd6ff0ef07f5492e8ed2` |
| `venv/bin/python evidence/audit.py` | 0 after correcting the checker’s initial expected relationship vocabulary count from ten to nine. Four output schema validations, 23 artifact bundle schema checks, unique IDs, 526 typed edges and reverse joins, and 47 typed M3 requirement-to-test links passed. All 47 requirements and all 39 cases remain draft |
| `git diff --exit-code v0.2.0 HEAD -- src schemas .github pyproject.toml setup.py MANIFEST.in tests/m2 tests/unit tests/integration tests/acceptance/m1.yaml tests/acceptance/m2.yaml scripts reqspindle.yaml AGENTS.md` | 0, no protected-path difference. Normalized comparison of all original records found changes only to draft REQ-017 and REQ-018 |
| From M2 clone, `PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python -m pytest -q -p no:cacheprovider --junitxml=../m2-regressions.xml` | 0, 990 passed, one skip in 19.36 s |
| Separate M1 venv, `venv-m1/bin/python -m pip --disable-pip-version-check wheel --no-deps --wheel-dir dist ./m1`, then install the resulting wheel with `pytest>=8.4,<10`. From M1 clone, `PYTHONDONTWRITEBYTECODE=1 ../venv-m1/bin/python -m pytest -q -p no:cacheprovider --junitxml=../evidence/m1-historical.xml` | 0, 79 passed, one skip in 7.48 s |
| `venv/bin/reqspindle validate --project probe --format json`, isolated clone with one added draft actor with 300-digit suffix | 0, integrity valid, ID 308 bytes, proposed leaf filename 313 bytes versus local `getconf`-equivalent `pathconf` NAME_MAX of 255 |
| Same isolated probe with `config_version: "0.3"`, using `validate` and `policies` with `--project probe --format json` | Each 1, structured `invalid` and `CONFIG_VERSION_UNSUPPORTED` |

Both suites skipped `test_windows_junction` because the fixture requires Windows. All 57 warnings in both exact baselines are `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`. All 57 were exported with complete details. There were zero integrity diagnostics, omissions, or declared/applied waivers. M3 has 15 policy aggregate rows. The new draft artifact links add no new warning objects. The successful exit alongside noncompliance provides a concrete dashboard and publication-policy fixture.

M2 verifies graph syntax, typed endpoints and configured policies. The additional audit verified structural trace links. Coverage of the functional obligations, quality of test oracles and readiness for human approval require independent review. Historical acceptance cites OS/Python evidence from separate revisions and runs. It is not recertification of those platforms during this review.

Evidence: [M3 validation JSON](m3-review-evidence/round-1/m3-validation.json), [M2 validation JSON](m3-review-evidence/round-1/m2-validation.json), [audit](m3-review-evidence/round-1/audit.py), [M2 JUnit](m3-review-evidence/round-1/m2-regressions.xml), [M1 JUnit](m3-review-evidence/round-1/m1-historical.xml), [M2 dependencies](m3-review-evidence/round-1/pip-freeze.txt), [M1 dependencies](m3-review-evidence/round-1/pip-freeze-m1.txt).

## M1/M2 Compatibility Assessment

| Contract | Assessment and M3 constraint |
| --- | --- |
| Artifacts 0.1 and nine typed relationships | Unchanged schemas and implementation. Preserve ten artifact kinds, unique IDs, endpoint typing, one authored edge plus reverse references, test cardinality and `derives_from` SCC rejection. M3 must accommodate released ID lengths and preserve authored strings, including strings that look numeric. |
| Configuration 0.1/0.2 | Unchanged at the reviewed SHA. Released strict schemas reject extra keys. Exact 0.3 probe rejected by both existing project-aware commands. M3 must define how new configuration affects old tooling, portal error isolation and dispatch. |
| Existing CLI | `validate` defaults to current directory and text. Exit 0 successful, 1 invalid data or blocking policy error, 2 operational/usage. `policies` only reads config, without Git or artifact access. `rules` works without a project and rejects `--project`. Preserve help, one-document JSON, transport/recovery exceptions and no writes. |
| Reports and discovery | Keep validation report 0.2 and rules/policies 0.1 with existing meanings and ordering. The M1 0.1 validator remains historical, as set out in the M2 transition contract. Build needs its own versioned envelope. |
| Collection and resources | One authorized ordinary Git root, strict UTF-8/YAML/Markdown, safe logical paths and tracked/unignored eligibility. Preserve 5 MiB per file including config, 100 MiB combined, 10,000 files, depth 50, and existing discovery and Git safety. No new engineering count ceilings. |
| Policies and waivers | Preserve intrinsic applicability, severity selection and context bypass precedence, exact matching and rule/edge identity, retained original severity and distinct hygiene. Fifteen policy rows and exact aggregate populations on complete evaluation. Warning/info violations can still mean noncompliance. |
| Diagnostic restitution | Keep 1,000 entries, 64 KiB/item and 16 MiB array, canonical full ordering and explicit counts/detail reduction. Evaluation outcome derives from detected diagnostics. Portal disclosure and presentation omissions require separately named completeness signals. |
| Portability and determinism | Linux, Windows and macOS, Python 3.11–3.14 as documented. Existing output encoding and byte stability stay intact. Regression should compare schema and semantics, and bytes when tool version and other effective inputs are equivalent. Candidate frontend build tooling adds a separate reproduction concern. |

The branch diff preserves approved M1/M2 requirements and operational paths. Compatibility of the proposed M3 interfaces remains an approval issue (SR-003–006, SR-010–012, SR-015).

## Functional Decision Coverage Matrix

IDs are abbreviated in tables. For example D01 means M3-D01, REQ-065 means RSP-REQ-065, and SR-001 means M3-SR-001. UC and CMP columns show the primary drafted typed links of each new requirement. Related original M3 requirements and narrower contexts are addressed below. **Partial** means the obligations are captured in prose with a material gap in precision, allocation, or acceptance. **Blocked** indicates an unresolved contradiction, safety boundary or feasibility condition. Every row was checked against the obligation paragraph, not against the decision title alone. SR-001 and SR-002 apply across the matrix.

| Decision | Requirements | Use case / allocated component | Acceptance | Coverage and principal gap |
| --- | --- | --- | --- | --- |
| D01 Read-only workbench | 065, 016 | 018 / 008 | 034, 053 | Partial. UI coverage exists. Define observable no-write boundaries for personal actions, export and CI plus reuse of machine contracts. SR-009, 023. |
| D02 Personal workspace | 066, 099–103 | 018 / 008, related 022–024 / 009 | 035, 068–072 | Blocked. Hosted flow expressed, workspace allocation incomplete and private storage trust undefined. SR-001, 017–021. |
| D03 Hybrid navigation | 067, 018 | 018 / 008 | 036, 039 | Partial. Mixed and requirements-only fixtures omit other type subsets and diagnostic-only navigation. SR-009. |
| D04 Dashboard | 068, 017 | 018 / 008 | 037 | Partial. Test refers to mandatory status which REQ-068 never makes explicitly non-hideable. State labels/count availability unresolved. SR-006, 009. |
| D05 Catalogue engine | 069, 018 | 018 / 008 | 038, 039 | Partial. Membership, metadata, columns and personal actions appear. Per-type fields, fallback and persistence oracle absent. SR-009, 013. |
| D06 Search | 070, 018 | 018 / 008 | 039 | Partial. Ranking only in rationale and test step, with no ranking/tie contract. Facet completeness and personal URL boundary lack oracles. SR-013. |
| D07 Artifact page | 071, 019 | 018 / 008 | 040, 042 | Blocked. All fields plus lossless copy conflict with unconditional exclusions. Availability and static/client ownership incomplete. SR-001, 007, 009. |
| D08 Identity URLs | 072, 019 | 018 / 008 | 041 | Blocked. Stability captured. Candidate ID filename cannot represent valid long IDs. Fragment and collision contracts absent. SR-010. |
| D09 Direct edges | 073, 019 | 019 / 008 | 042 | Partial. Both directions and exact edges represented. Define grouping, ordering and exhaustive static pagination. SR-009, 013. |
| D10 Progressive graph | 074, 022 | 019 / 008 | 043 | Partial. Expansion/collapse, saved state, link sharing and text alternative listed. Root/depth/filter semantics and omission inventory undefined. SR-013, 014. |
| D11 Decomposition | 075, 022 | 019 / 008 | 044 | Partial. Multiple parents and unique counts listed. Root direction, filtered ancestors, coordination and bounded reachability lack oracle. SR-013, 014, 023. |
| D12 Diagnostics | 076, 021 | 020 / 008 | 045 | Partial. Many obligations named. Category, all three completeness axes, artifactless locations, selection export and personal actions lack independent criteria. SR-006, 007. |
| D13 Rule/policy explorer | 077 | 020 / 008 | 046 | Partial. Discovery, settings and aggregate scope stated. Distinguish severity, activation gates, complete populations and omitted records. SR-004, 006. |
| D14 Waiver explorer | 078 | 020 / 008 | 047 | Blocked. Authoritative usage requires an evaluation handoff beyond bounded diagnostics. Hygiene off needs an oracle. SR-004, 006, 007. |
| D15 Provenance | 079, 020 | 018 / 008 | 048 | Partial. Committed links, dirty warnings and logical origins stated. Define template safety and dirty location mismatch behavior. SR-007, 008. |
| D16 Adaptive generation | 080, 016 | 017 / 007 | 049 | Blocked. Core graph gate aligns, but stages, recovery and availability of workspace in diagnostic mode lack a complete contract. SR-004–006, 017. |
| D17 Publication policy | 081 | 021 / 007 | 050 | Partial. Policies, clean predicate and local eligibility stated. Define all state combinations and exact authority binding. SR-005, 016. |
| D18 Build | 082, 023 | 017 / 007 | 051, 064 | Blocked. Syntax, schema, transport, configuration and failure precedence are candidates or unspecified. SR-003, 005. |
| D19 Generator input | 083 | 017 / 007 | 052 | Blocked. Single-run prohibition is explicit. Input lacks availability, usage, restitution and resource interfaces. SR-004. |
| D20 Hybrid static | 084, 016 | 017 / 007 | 053 | Partial. No-JS intent clear, inventory of needed pages/sections and offline oracle unclear. SR-009, 011, 014. |
| D21 Stack/packaging | 085 | 017 / 007 | 054 | Partial. Stack and local assets specified. Wheel completeness, pinned asset build and offline dependency provision need criteria. SR-012, 015, 016. |
| D22 HTTP(S) | 086 | 017 / 007 | 055 | Partial. Loopback and no internet required. Define browser feature profile, secure-context behavior and external-network test boundary. SR-011, 014, 017. |
| D23 Config | 087 | 017 / 007 | 056 | Blocked. Version, precedence and separate portal validation behavior unresolved across the commands. SR-003, 005. |
| D24 Rendering | 088 | 017 / 007 | 057 | Blocked. Browser sink, resource authorization, configuration provenance and portable CSP behavior need concrete safety boundaries. SR-007, 008, 018. |
| D25 Exposure | 089 | 017 / 007 | 058 | Blocked. Completeness and exclusion conflict for values authored in allowed fields. Disclosure boundary missing across outputs. SR-007, 016. |
| D26 Staging | 090 | 017 / 007 | 059 | Blocked. Ownership, modified files, overlapping paths and interrupted activation semantics unspecified. SR-012. |
| D27 Accessibility | 091 | 018 / 008 | 060 | Partial. Target, keyboard, themes, mobile and static requirements named. Define conformance scope and measurable manual oracles. SR-014. |
| D28 Performance | 092 | 019 / 008 | 061 | Partial. Resource/validity separation stated. Work bounds, exact vs incomplete counts and latency objectives unresolved. SR-013, 014. |
| D29 Determinism | 093 | 017 / 008 | 062 | Blocked. Wrong primary owner and incomplete canonicalization/inventory rules. SR-001, 012, 015. |
| D30 Relocation | 094 | 021 / 010 | 063 | Blocked. Relative hosting specified. Cross-context workspace and no-JS mixed-generation guarantees unresolved. SR-010, 011, 017. |
| D31 CI | 095, 023 | 021 / 010 | 064 | Blocked. Independent results and retention intended. No trusted deployment input/provenance and stale-job rules. SR-005, 016. |
| D32 Self-hosting | 096, 023 | 021 / 010 | 065, 064 | Partial. Candidate install and test deployment specified. Define publication authorization and evidence without official release. SR-012, 016. |
| D33 Scope | 097 | 025 / 010 | 066 | Partial. Core exclusions explicit. Legacy architecture and multi-source UC reference undermine allocation clarity. SR-001, 023. |
| D34 Verification | 098 | 025 / 010 | 067 | Blocked. Sequence in narrative, compound oracles remain. Define explicit plan review, owner authorization and disposition of deviations. SR-002, 022. |
| D35 Personal model | 099 | 022 / 009 | 068 | Blocked. Entities defined conceptually. Project identity, restore/clone and origin rules missing. SR-017–019. |
| D36 Annotation model | 100 | 023 / 009 | 069 | Partial. Types/targets listed. Target matrix, selectors and individual original versions unresolved. SR-018–020. |
| D37 Persistence and exchange | 101 | 023 / 009 | 070 | Blocked. Transactions and explicit conflicts stated, document atomicity and recovery behaviors unresolved. SR-017–019. |
| D38 Context comparison | 102 | 023 / 009 | 071 | Blocked. State names present, target-specific evidence and comparison precedence unspecified. SR-004, 019, 020. |
| D39 Handoff and responses | 103 | 024 / 009 | 072 | Blocked. Bidirectional intent present. Revision correlation, unmatched responses, consent, AI authority and complete lifecycle untestable. SR-019, 021. |

Mandatory decisions include Python plus modular TypeScript, offline HTTP(S), all declared policy modes, personal review and structured round-trip responses. A particular IndexedDB design, a JSON Pointer selector, `artifacts/ID.html`, `build/portal`, a SHA-256 manifest scheme, a named frontend library and response Markdown are candidate choices in the architecture. “Optional” source links, secondary references and snapshot inclusion are supported capabilities whose activation or use is optional. Candidate dataset sizes and disposition labels are examples pending agreement.

## Requirements Quality Assessment

The 39 new descriptions largely reproduce the decision obligation paragraphs. REQ-065 is a reasonably scoped authority requirement once its effects and actors are explicit. REQ-067–075 and 076–079 mix page content, controls, navigation, persistence and prohibits; independently testable requirements are needed for projections, controls and each unknown/incomplete state. REQ-080–090 mix pipeline guarantees, public interfaces, dependencies, storage and safety. Separate outcome, invocation, data exposure and activation contracts. REQ-091–098 combine compatibility, measurable quality, architecture and process gates; allocate and verify them at the relevant levels. REQ-099–103 combine records, identity, state transitions and user workflows; separate persistent invariants, user-visible operations and each import/export contract. REQ-103 also lacks a verb after “shall” (SR-024).

| Original requirement | Reconciliation and assessment |
| --- | --- |
| REQ-016 | TST-053 links it with 084. Specify core static content and distinguish the obligations in engineering and diagnostic-only modes. |
| REQ-017 | Its two-line change limits summaries to available M1/M2 facts. TST-037 links 068. Clarify mandatory indicators and counts versus personal widgets. |
| REQ-018 | Changed from ID/title search and type/status filtering to full-text and combinable facets. TST-039 links 070. Retain the original explicit ID/title/type/status criteria and incorporate specialized catalogue 069. |
| REQ-019 | TST-042 links 073. Page completeness and stable addresses also depend on 071/072 and TST-040/041. Resolve responsibility across generator and client. |
| REQ-020 | TST-048 links 079. Legacy UC-006 describes multi-source collection. Link to single-source consultation and define unavailable provenance. |
| REQ-021 | TST-045 links 076. Unavailable artifact/file and clipped details require their own assertions. |
| REQ-022 | TST-043 links 074. General graph and decomposition behaviors need separate acceptance and a shared traversal vocabulary. |
| REQ-023 | TST-064 links 095. Coordinate build outcomes, GitHub Pages reference and the TST-065 candidate release rehearsal. |

All eight are still allocated to CMP-004 even where CMP-007/008/010 own the new implementation. The link vocabulary permits multiple ownership allocations. Preserve existing IDs, give umbrella and subordinate requirements a defined relationship, and keep operational rules normative in one place. Use testable verbs, explicit preconditions and observable results, particularly for “all applicable”, “complete”, “safe”, “compatible”, “responsive” and “preserve”.

## Actors and Use Cases Assessment

ACT-001–008 cover authors, architects, developers, verification engineers, engineering reviewers, release engineers, AI agents and external stakeholders. The catalogue lacks an automated CI actor, and authority to approve a specification, accept an implementation, authorize disclosure and approve a deployment is not modelled. A release engineer operates a workflow. A principal identified by the project governs each approval. Define role assignments without forcing any particular organization chart.

| Use case | Main missing behavior |
| --- | --- |
| UC-017 | Invocation/configuration errors, dirty/unknown provenance, rejection with a preserved local output, and post-activation reporting failure. |
| UC-018 | JavaScript-disabled and diagnostic-only consultation, direct bookmarks, link failures, and mandatory status while personalizing. |
| UC-019 | Empty, cyclic general and dense graphs, invalid deep links, incomplete expansion, textual equivalent and preservation of structural context. |
| UC-020 | External stakeholder participation, waived severity, unknown waiver usage, incomplete populations and explicit export preview. |
| UC-021 | Separate untrusted CI producer, review recipient and trusted release actor. Denial, stale jobs and failed deployment preserve the prior release. |
| UC-022 | Reopen after relocation or unavailable graph, storage denial, tab conflict, restore or transfer. Define progress for the same item on multiple lists. |
| UC-023 | Split authoring, export, preview/import and conflict recovery. Include recipients, storage failure, wrong project and immutable original versions. |
| UC-024 | Add developer/architect as handoff consumers and model the external Git boundary. Separate stakeholder response import and response triangulation with actual updated portal facts. |
| UC-025 | Define evidence producer, independent reviewer and approval authority. Distinguish specification and plan decisions, implementation acceptance and later official deployment. |

UC-003/004/007 overlap current M3 scenarios and should have a defined relationship to the new flows. UC-006 is future multi-source context. UC-015 is the M2 evaluation reference that already models retaining a graph for policy errors. See SR-001, SR-021–023.

## Architecture and Interface Assessment

The single-run design is sound in principle. Define which stage establishes each normalized fact and which projections may transform or omit it. The generator should receive a frozen or contractually immutable snapshot and bounded, authorized resource inputs. It needs no Git, working tree or policy calls. Isolated input fixtures should cover the same states as installed CLI fixtures. The browser may traverse authored edges and compare content fingerprints within a declared profile. Policy activation, integrity, exact outcomes and waiver matching remain evaluator results.

M2's outer dataclasses are frozen, but snapshots contain mutable dicts/lists, no committed waiver usage field and no portal resource access interface. Report construction makes final graph availability depend on operational and restitution state. Use the same authoritative execution and explicitly account for M2 selection rather than consuming pre-selection findings opportunistically. Resolve ADR-003's graph-output wording and CMP-004 overlap with ADR-009, and specify how the four new interfaces own the contracts. See SR-001, SR-004, SR-006.

## CLI and Configuration Contract Assessment

The following is a proposed closure matrix using the draft's candidate 0/1/2 build exits. The triples are eligible under `validated / integrity_valid / diagnostic_allowed` before applying the cleanliness predicate. For actual eligibility, require a verified active generation and, when configured, known clean provenance. Git inspection failure is operational. Missing provenance from pre-Git invalid input is a distinct case.

| Authoritative run / build stage | Validation exit | New portal | Eligibility before clean | Build exit without / with gate |
| --- | ---: | --- | --- | --- |
| Completed, no unwaived error, including warning-only noncompliance | 0 | Engineering | Y/Y/Y | 0/0 if eligible, 0/1 if clean predicate rejects |
| Completed, unwaived policy error | 1 | Engineering | N/Y/Y | 0/0 or 0/1 by selected policy and cleanliness |
| Invalid input before established integrity, e.g. unsupported engineering configuration | 1 | Diagnostic-only if usable build options | N/N/Y | 0/0 or 0/1 by selected policy and cleanliness |
| Confirmed structural or SCC violation, or input limit after confirmation | 1 | Diagnostic-only if usable build options | N/N/Y | 0/0 or 0/1 by selected policy and cleanliness |
| Operational failure before or after integrity establishment, including after valid integrity but before complete policies | 2 | None | N/N/N | 2/2 |
| Recoverable M2 restitution failure after complete evaluation | 2 | None | N/N/N | 2/2 |
| Parsed command rejected on portal options or destination before evaluation | No validation executed, or explicitly retained if done first | None | N/N/N | Specify a distinct named generation outcome and documented exit |
| Failure during generation before activation | Retained if evaluated | None newly active | N/N/N | 2/2 |
| Replacement interrupted or activation cannot be verified | Retained if evaluated | Recovery state with explicit old/new/none/unknown destination result | N/N/N | 2/2 when deliverable |
| Output transport fails after activation | Retained internally | New verified portal may exist | No trustworthy deployable decision received | 2 when possible; no second JSON document |

With the draft default, `validated + clean`, a clean warning-only build is eligible even when policy compliance is `non_compliant`. If this differs from the intended default, seek clarification instead of changing M2 semantics. Specify defaults, precedence including invalid overridden values, output-path anchor, rejects vs usage, result schema/nullability, stdout/stderr and post-activation semantics, gate reasons and stable exit precedence. A versioned portal extension and a configuration 0.3 change have different compatibility consequences. See SR-003, SR-005, SR-012.

## Engineering Semantics Assessment

Keep integrity, compliance, severity, validation blocking, evaluation completeness, diagnostic selection completeness, per-item detail completeness, publication projection omissions, generation, eligibility, deployment authorization and disclosure authorization separately observable. A complete graph remains available for a completed run with blocking policy errors. An evaluation can establish valid integrity before an operational failure and retain internal stage facts. That failure blocks generation and the public report suppresses the graph. A diagnostic-only portal can identify diagnostics, rules and known settings or provenance. Counters describing discoveries are not a full graph or canonical artifact catalogue.

There is no general per-candidate results table in M2. Preserve exact aggregate counts including zero population, enforce scope of absence claims and retain waived severity. Existing `WAIVER_UNUSED` output can be disabled or clipped, so a missing diagnostic is insufficient evidence of usage or nonusage. SR-004 and SR-006 give closure tests.

## Security and Publication Assessment

The trust boundaries run from repository content, Git/worktree metadata and config through the evaluator and generator, then across the static host into a browser holding personal data. Additional ingress occurs at URL state and imports, and additional egress at exports, handoffs and deployment. Treat visible and invisible surfaces as subject to publication and rendering rules, including JSON shards, search indexes, attributes, manifest, links and resource copies. Keep authored values intact in the normalized model. Rendering and disclosure must have separately defined outcomes.

Specify URL validation and user-initiated external navigation. Define a content profile, allowed resource classes, input and decoding bounds and confinement for resources, imports and templates. Protect object handling against inherited properties and ambiguous/duplicate data, and ensure the same inert handling across previews and generated content. CSP and explicit host capabilities are complementary. Use planted benign sentinel data to verify absence of operational metadata, private content and unintended network reads. Treat exported source text and feedback as data for humans or agents, with authority supplied separately. See SR-007, SR-008, SR-016–019, SR-021.

## Filesystem Safety Assessment

Specify ownership, destination authorization and recovery invariants before choosing an OS mechanism. In particular, inventory identity and file bytes both matter. A same-name modified file may be user-owned content. Sources, config, Git metadata and unknown paths are protected through activation and cleanup. Cross-platform expectations should cover aliases, symlinks/junctions, overlapping destinations, a concurrent build, deterministic staging and failure after each durable transition. A multi-rename algorithm can temporarily lose the current directory. Define whether a transient unavailable state is acceptable and what happens next. Build generation and host deployment are distinct transactions. See SR-012 and SR-016.

## Determinism Assessment

Define equivalence on observed M2 provenance, normalized engineering input, authorized resources, effective public options and pinned producer inputs. Delineate canonical path encoding, sorted set-like collections, authored ordering of meaningful lists, UTF-8 and line endings, Unicode comparison, numeric representation and main-content versus manifest hashes. Keep local destinations, absolute checkout paths, timings, private preferences and unrelated environment out of public identity. Prove matching wheel assets across source builds separately from identical portals from the same assets. Pin a semantic comparator for search and traversal. Differences in pixel layout are outside this byte/semantic guarantee. See SR-010, SR-012, SR-015.

## Personal Workspace and Exchange Assessment

One active workspace per logical project in a browser storage context is feasible with a stable project identity and an explicit origin trust model. Same-origin paths are namespaces within shared browser storage. Port, host and scheme changes can change origin. Storage may be denied or evicted. A portable backup has different semantics from local autosave or a selected feedback package. Define entity identity, primary keys and immutable original versions, restore vs merge, conflict resolution, retry, quota and preview/commit guarantees. A temporary workspace must remain usable with clear durability state and recovery/export actions.

Views reevaluate with current data, lists use explicit ordered membership, favorites and annotations keep canonical references, and personal progress survives absent/changed data. Define whether progress is per list entry, artifact, or both, and how labels indicate context changes without modifying the review state. Personal records, preferences and fingerprints that depend on personal selections stay outside generated output. See SR-017–020.

## Annotation Provenance Assessment

Record original project/target identity, available source and HEAD, cleanliness, generation identity, compatible profile and bounded snapshot. Keep target fingerprint, artifact fingerprint and snapshot completeness independent. Source moves and unrelated commits need explicit comparison behavior. Fields require stable selectors and a distinction between absent, null and unknown. Relationships retain authored source/type/target. Rule and waiver targets need semantic profiles; an apparent code or declaration match alone is insufficient to identify unchanged content. M2 policy/hygiene identities can work within defined scope, while invariant/configuration diagnostics lack that identity and can require comparison unavailable. Missing is justified only by a complete authoritative population for the target in question. No annotation change status implies an engineering disposition. See SR-004 and SR-020.

## Stakeholder Feedback Workflow Assessment

| Steps | Required observable transition |
| --- | --- |
| 1–3 | Stakeholder uses static hosted files without Git credentials, selects contribution versions and previews exactly which original context and personal data will leave the browser. |
| 4–5 | Reviewer imports into matching project after preflight and confirmation. Reimport of the same original is idempotent and conflicts leave existing contributions intact. |
| 6–7 | Reviewer can inspect current and original context, including unavailable or incompatible targets, and record locally attributable dispositions and rationale without editing originals. |
| 8–9 | Group and export explicitly selected originals and review metadata. Verify exact membership and no unrelated content. Handoff refers to untrusted content as data and records recommendations without conferring authority. |
| 10–11 | Authorized human or coding agent prepares changes via the external Git process. Change approval and validation evidence remain authoritative in Git and its approved procedures. |
| 12–13 | Reviewer exports structured response with stable reference to the original contribution and its revision. Stakeholder imports after preview, sees conflicts and reviewer attribution, and can correlate a response after personal archival or revision. |
| 14 | Stakeholder consults updated portal and sees response, personal progress and current engineering comparison independently. A changed target does not decide the feedback disposition. |

UC-024 and TST-072 cover the broad shape. Explicit scenarios remain needed for replay, response arriving before the original, response to an earlier revision, multiple reviewers, storage failure and mismatched or unknown projects. See SR-019–021.

## Accessibility and Performance Assessment

A static baseline makes direct consultability practical. Specify exact no-JS pages and exhaustive access to direct links, keyboard/focus restoration on view updates and dialogs, screen-reader comparability of graph/table/text results, status text, contrast, zoom/reflow, theme behavior and test devices. Document which browser/feature combinations permit persistent storage and interactive operations through plain HTTP(S). Test the real browsers named by the contract, with blocked internet and local host access preserved.

Specify bounded search/graph/decomposition operations and distinguish loss of optional presentation detail from refusal to generate because of exhausted resources. Relevant workloads include high-degree incoming references, dense valid DAGs, deep decomposition, many long bodies, index failure and large exchange packages. Baseline the hard categories and failure semantics for file bytes, nesting, record sizes, workspace growth and browser work. Define a measurable initial payload and representative workload envelope. Calibrate concrete tunable interaction defaults and benchmark thresholds during planning before implementation authorization, and verify them before acceptance. Absolute implementation tuning and benchmark runners can follow in planning. See SR-011, SR-013–015, SR-018.

## Verification and Acceptance Assessment

Each test below has an initial direction. The right-hand column is a minimum missing oracle or check, additional to the cross-cutting test baseline in SR-002. Examples describe fixtures and observable behavior. Exact product semantics requiring owner choice remain open.

| Test | Minimum addition to make the check independently verifiable |
| --- | --- |
| 034 | Snapshot source/config/Git, authoritative result and generated files before/after consultations and personal actions. Check allowed side effects precisely. |
| 035 | Serve generated files only. Verify an exported contribution imports on a separate origin/device and matches the original, with no Git/backend operation. |
| 036 | Assert expected domain, catalogue and workspace navigation for one-type, mixed and diagnostic-only fixtures; verify direct-entry routes. |
| 037 | Use M2 warning-only and waived fixtures plus invalid/unavailable states; assert each independent indicator and immunity to hiding. |
| 038 | Assert each type’s columns, exact identity membership, persisted layout and personal action effects. |
| 039 | Golden query sets for each field and normalized text, stable sorting ties, AND/OR rules, pagination, missing index and sanitized URLs. |
| 040 | Compare normalized field values for all kinds including long numeric-looking strings and other long text, authored ordering and unavailable states; assert lossless copy. |
| 041 | Verify stable paths/fragments after each supported modification, including long legal IDs and collision checks. |
| 042 | Fixture with several types between the same endpoints and high-degree relations; compare directed tuples and all pagination. |
| 043 | Assert expansion/recenter/collapse and root-set rules, omission indicators, textual content, save/share round-trip. |
| 044 | Assert explicit diamond ancestor/descendant sets, direct order and counts, identity de-duplication, filtered connectors and deep traversal bounds. |
| 045 | Compare detected, selected, clipped and projected independent markers plus artifactless/waived export payload. |
| 046 | Compare all 43 catalogue entries and 15 aggregate rows; distinguish off, gated, explicitly bypassed, empty and not evaluated. |
| 047 | Verify known used/unused with hygiene enabled and off, clipped or missing diagnostics, unknown on incomplete evaluation, full rationale. |
| 048 | Confirm links for committed location and disambiguation on dirty move/edit; validate safe URLs without remote discovery. |
| 049 | Cover eight M2 state rows, including late operational/restitution failure, and both transition directions with workspace kept. |
| 050 | Derive expected eligibility from a fixed truth table including unknown cleanliness; independently exercise authorization denial. |
| 051 | Check exact installed process exit, stdout schema, stderr, output tree and transport failure with and without activation. |
| 052 | Assert one pipeline invocation, no graph/engineering recomputation, immutable input, fixed golden projections and defensive failure on inconsistent input. |
| 053 | Keep local HTTP reachable while blocking internet. Compare the full named static page/section inventory and linked pages without JS. |
| 054 | Install wheel from controlled local dependencies away from source without Node. Enumerate required package assets and check dependency/license evidence separately. |
| 055 | Loopback HTTP and representative HTTPS; test supported interaction and degraded storage on each, with external network blocked. |
| 056 | Use a known option precedence table, legacy and future version fixtures, partial-invalid settings, independent commands and before/after bytes. |
| 057 | Cover all declared browser data/rendering sinks and safe local resource boundaries; preserve authored values as an independent assertion. |
| 058 | Plant operational and authored canaries separately. Assert the adopted conflict policy across every public file, export/projection and manifest. |
| 059 | Inject process/IO failures before and after each activation step, concurrent and overlapping roots, modified owned files and unknown staging remnants. |
| 060 | Manual keyboard, screen reader, layout and theme workflows with exact task outcomes, documented acceptance deviations and tested hardware/browser. |
| 061 | Fixed data/device benchmarks with latency/RSS/transfer bounds, exact result coverage and distinguishable resource-limit failures. |
| 062 | Golden path/byte inventories for both modes with pinned assets, equal provenance, cross-platform canonicalization and manifest tamper checks. |
| 063 | Root and arbitrary nesting under plain static serving, direct links, cache mismatch in both modes and same/different origin trust cases. |
| 064 | Exercise status/payload bindings and all denial/failure routes, including stale workflow and credential isolation, outside public deployment. |
| 065 | Verify the candidate wheel and exact project HEAD, generated path exclusion, retained review output, test hosting and official release gate. |
| 066 | Inspect accepted M1/M2 and deferred requirement diffs, and assert absence of new coverage, evidence judgment and impact results on selected fixtures. |
| 067 | Audit versioned acceptance records and independent closure evidence against phase-specific gates; fail with any unresolved blocker or absent human approval. |
| 068 | Verify separate project/workspace identity and per-list progress across changed, absent and unavailable targets plus device/origin transfer. |
| 069 | Define supported type/target pairs and required fields; verify additions without an official ID, revision retention and explicit export selection. |
| 070 | Specify exact before/after state for replace, merge, duplicate, conflict, failed migration, tab race, quota and temporary-mode retry/export. |
| 071 | Use per-target truth tables, known fingerprint vectors and missing/currently unavailable cases; prove original context is immutable. |
| 072 | Trace one particular contribution revision through both exchanges, duplicate/conflict cases, handoff authority markers and updated portal. Include second contributor/reviewer and out-of-order response. |

The historical M1/M2 acceptance plans provide a model of installed-wheel command assertions and exact outputs. M3 also needs browser component, cross-browser E2E, manual accessibility, failure-injection and independent review evidence. TST-035/054/064/065 include documentation, dependency, permissions or deployment assessments alongside automated behavior; give the manual parts identifiable procedures and evidence. The test-catalogue `expected` field directly repeats decision obligations in every new case. That yields trace links, not independent expected outputs.

## Milestone Boundary Assessment

The roadmap and future requirement records are unchanged except for the M3 row and narrative addition. Displaying explicit `verifies`/`executes` edges, test definitions and already-authored execution facts is consistent with D25. Generating new eligibility, coverage, verification verdicts or evidence applicability from those artifacts anticipates M4/M7. M2 policy summaries may be rendered in their existing semantics. General graph navigation and annotation-specific comparisons are within M3. Persisting baseline histories and generalized impact or suspect-link assessment anticipates M8. Assume one Git source in M3, allow an extensible input shape without collecting several repositories, and use independent generic fixtures. ApiScale-specific onboarding and multi-root operation remain M5/M6. See SR-001 and SR-023.

## Detailed Findings

### M3-SR-001 — MAJOR — Requirement ownership and legacy architecture overlap

- **Affected** — `docs/requirements/requirements.yaml:220–323`, `docs/requirements/m3.yaml:12–20,57–74,255–289`, `docs/architecture/components.yaml:21–25,53–114`, `docs/architecture/architecture.md:5–12`, ADR-003 §Proposal, ADR-009 §Proposal. D02/07/08/20/29/30/33, REQ-016–023/066/071/072/084/093/094/097, UC-006/017/018/021–025, TST-035/040/041/053/062/063/066.
- **Problem and impact** — The new responsibilities span generator, client, workspace and deployment, but CMP-004 still claims portal rendering and owns all original M3 requirements. REQ-066 points to the client and consultation only, REQ-071/072 allocate static creation and path identity to the browser, and REQ-093 assigns byte generation to the browser. ADR-003 also anticipates versioned machine graph output, leaving unclear whether it means the existing report or a new artifact embedded in the portal. Legacy architecture places matrix and evidence views in the same component, and REQ-020 links to a multi-source scenario. Engineering acceptance could leave gaps in ownership or introduce a second public graph contract.
- **Resolution and closure** — Reconcile ADR-003 and ADR-009 and assign producer, consumer and contract owners for all interfaces. Trace original requirements to their detailed obligations and responsible components. Demonstrate that every obligation has an owner and test and that M2 report output has the same scope as before. Preserve IDs and approved historical requirements.
- **Additional human functional approval** — No if clarified within existing commitments. Yes for a new independent public engineering output contract or any scope change.

### M3-SR-002 — MAJOR — Structural traceability masks compound obligations and weak test oracles

- **Affected** — `docs/requirements/m3.yaml:3–353`, `tests/acceptance/m3.yaml:3–556`, `docs/verification/m3-traceability.md:3–47`, draft review record §M3 initial specification draft. D01–D39, all 47 M3 requirements, UC-017–025, TST-034–072.
- **Problem and impact** — A `verifies` edge proves only that a test references a requirement. The test `expected` clauses reproduce the decisions. For instance TST-039 says to check tie order without specifying it, TST-050 delegates to an unresolved matrix, and TST-070 cannot determine a correct merge or migration outcome from its text. Requirements combine outcomes that fail independently. Passing an implementation-defined check would leave mandatory commitments unverified.
- **Resolution and closure** — Decompose or specify independently identified acceptance criteria for each observable behavior and prohibition. Link each criterion to its decision, use case, component and named positive, negative or boundary test with fixture, independent expected results and evidence. Cross-check all 47 requirements, 39 cases and supplementary scenarios against the matrix in this report. Use real expected values where available.
- **Additional human functional approval** — No for traceability and test structure. Required where the test would fix unresolved product behavior.

### M3-SR-003 — MAJOR — Portal configuration dispatch breaks the assumed cross-tool workflow

- **Affected** — `docs/architecture/m3-portal.md:23–25`, `docs/planning/m3-open-questions.md:5`, `src/reqspindle/configuration.py:11–35`, config 0.1 and 0.2 schema roots, M2 CLI §configuration dispatch. D18/23/31/33, REQ-082/087/095/097, UC-017/021, TST-051/056/064/066.
- **Problem and impact** — M2 rejects 0.3 before evaluating engineering configuration, and 0.1/0.2 reject additional top-level properties. The active probe confirmed both existing project-aware commands return exit 1 for 0.3. The draft does not decide how a newly configured project can still be passed to pinned M2 tooling, or how invalid portal options affect `validate` and Git-free `policies` in M3. Sharing a monolithic validation pass would couple an optional portal failure to an otherwise correct engineering project.
- **Resolution and closure** — Specify the selected root/config extension contract, exact behavior of all commands in both versions, migration and handling of future versions, and whether malformed overrides invalidate a command even when overridden. Establish the precedence and origin granularity for defaults, config and CLI, including portal settings without usable engineering configuration. Test legacy versions unchanged, each cross-version path and invalid/unknown portal and engineering options.
- **Additional human functional approval** — Yes if adopting root 0.3 deliberately drops validator interoperability for opted-in projects or alters published compatibility; record the choice and migration. No for a design preserving the approved interoperability envelope.

### M3-SR-004 — MAJOR — Single-run interface lacks committed facts needed for presentation

- **Affected** — `src/reqspindle/evaluation.py:25–39,66–106`, `src/reqspindle/policies.py:28–65,98–111`, `src/reqspindle/restitution.py:101–151`, `docs/architecture/m3-portal.md:5–7`, IFC-002. D12–16/19/24/38, REQ-076–080/083/088/102, UC-017/020/023, TST-045–049/052/057/071.
- **Problem and impact** — M2 computes exact matched waiver keys in private policy state and does not commit them to the snapshot. With hygiene off, an unmatched declaration has no individual hygiene diagnostic. Clipping also hides known results. Restitution independently gates qualified graph availability. The frozen snapshot is shallow and contains mutable collections. The M3 draft supplies neither a committed usage/completeness handoff nor an explicit sanctioned input for local resources. Reading only the public report loses required facts. Looking through the raw ledger indiscriminately changes restitution exposure. Reevaluation would violate D19.
- **Resolution and closure** — Define the evaluator-owned handoff at stage completion, including exact usage when adjudication completes, unknown states on interruption, report selection versus independent presentation omission, operational status, options/origins and authorized resource metadata. Keep M2's public results unchanged. Isolate generator tests from access to the project and assert exactly one evaluation plus equivalence of portal facts to the committed snapshot. Verify usage for used/unused with hygiene off and clipped diagnostics and quarantine inconsistent input.
- **Additional human functional approval** — No to expose already-authoritative committed facts within D14. Yes to change which diagnostic population is publishable relative to D12, D19 and D25.

### M3-SR-005 — MAJOR — Build outcomes lack a normative state machine and result envelope

- **Affected** — `docs/architecture/m3-portal.md:9–25`, `docs/architecture/m2-report.md:7–24`, M2 CLI §JSON output, IFC-005. D16–18/23/31, REQ-080–082/087/095, UC-017/021, TST-049–051/056/064.
- **Problem and impact** — Candidate exits and field names do not specify stage reached, nullable values, failure precedence or whether output is already active. Invalid portal settings and an unreadable project can be conflated. Recoverable restitution can fail after completed evaluation, and result transport can fail after activation. CI could consume invalid or stale output if exit 1 alone means rejection.
- **Resolution and closure** — Ratify or revise the matrix above. Define the complete parseable build envelope, schema/version, stable reason codes, exit/output contract, failure diagnostics and old/new destination status. For invalid or missing envelopes, CI must withhold deployment. Verify exact CLI outcomes and files for every M2 state, with/without gate and clean predicate, plus fault injection at output activation and transport.
- **Additional human functional approval** — Resolve the intended default validation/clean semantics if decision discussion equated validation success with compliance. Command syntax and wire details consistent with D18 are technical.

### M3-SR-006 — MAJOR — Presentation can turn incomplete results into false engineering facts

- **Affected** — `docs/requirements/m3.yaml:30–38,102–128,138–155`, `docs/architecture/m3-portal.md:13–21,35–37`, `docs/architecture/m2-report.md:7–42`. D04/12–14/16–17/29, REQ-017/021/068/076–078/080/081/093, UC-018/020/021, TST-037/045–047/049/050/062.
- **Problem and impact** — Descriptive counts and diagnostic completeness are underspecified by scope. Empty exported rows can reflect clipping, projection omission, absent graph or genuine zero. Warning-only noncompliance already occurs in ReqSpindle. Waived severity can be error and still nonblocking, and an operational failure can follow valid integrity. Counts for invalid data may be observed discoveries only. A single green indicator or a facet asserting “none” would misstate authoritative results.
- **Resolution and closure** — Define dashboard, explorer, export and filtering labels using separate dimensions, and make mandatory signals non-hideable. Mark evaluated zero, not applicable, unavailable, partial and projection omission explicitly. Use exact fixtures covering warning-only, waived error, off, not applicable, blocking policy, partial discovery and clipped details, with independently known values and labels.
- **Additional human functional approval** — No for fidelity to approved semantics.

### M3-SR-007 — CRITICAL — Complete authored output and absolute disclosure exclusions conflict

- **Affected** — `docs/planning/m3-decisions.md:67–75,147–155,237–255`, `docs/requirements/m3.yaml:57–65,129–137,210–227`, `docs/architecture/m3-portal.md:25,31–37`, ADR-011 §Proposal. D07/15/17/24/25/31/32, REQ-071/079/081/088/089/095/096, UC-017/018/021, TST-040/048/050/057/058/064/065.
- **Problem and impact** — D25 requires complete authored fields and literal exclusion of credentials, absolute paths and remotes. Schema-valid free-text descriptions, Markdown and waiver rationale can contain those values. D07 exposes and copies normalized values and D06 indexes text. An allowlist of field names suppresses operational fields but cannot guarantee the exclusion of those values when authored. Redacting values silently violates fidelity. A successfully generated static tree also carries no audience restrictions by itself. This is a specification contradiction about what may become publicly retrievable.
- **Resolution and closure** — Adopt an explicit precedence and responsibility for authored content, detected secrets, explicit refusal/quarantine when applicable, tool-generated operational fields and human disclosure authorization. Define whether a local review tree and a public tree differ and how eligibility binds to the version actually authorized. Test a valid authored sentinel plus equivalent operational-only sentinel, including search, copy, references, resource bytes, manifest, and CI payload. Verify source records remain exact and all omissions or refusals are observable under the chosen policy.
- **Additional human functional approval** — **Yes.** Must resolve the conflict without silently reducing completeness or disclosure protection.

### M3-SR-008 — MAJOR — Rendering and local resource authorization lack a portable safety contract

- **Affected** — `docs/architecture/m3-portal.md:25,29,33–37`, `docs/architecture/m3-workspace.md:9,17,21`, `docs/risks/risks.yaml` RSK-003, M1 local input §§scope/paths. D15/21/24/25/30/36/37/39, REQ-079/085/088/089/094/100/101/103, UC-017/018/023/024, TST-048/054/057/058/063/069/070/072.
- **Problem and impact** — “Controlled Markdown” leaves the rendering subset, URL policies and resource authorization undefined. Trust applies to imported content, URL state, structured diagnostics, settings, templates and output sinks as well as Markdown. An explicit local resource may still point outside an authorized root through a symlink/junction or refer to private content. Static CSP options depend on host and response headers; browser safety cannot depend exclusively on a particular host supporting them. Configured commit links can incorrectly label a dirty path or line as the collected content.
- **Resolution and closure** — Define allowed rendering and navigation capabilities, trusted roots/resource types and resource bounds, and apply the same safe interpretations at static, client, import-preview and export boundaries. Specify safe URI component handling and dirty links to committed sources. Use golden fixtures proving inert rendering, exact underlying text, confined authorized reads, no automatic remote loading and clear handling of rejected links/resources on a minimal supported host.
- **Additional human functional approval** — Required if defining the supported rich-content/resource envelope changes a recorded mandatory capability. Library and CSP mechanics may be planned afterward.

### M3-SR-009 — MAJOR — Static consultation and dashboard requirements lack an accessible completeness contract

- **Affected** — `docs/requirements/m3.yaml:21–47,57–83,174–182,237–245`, `docs/architecture/m3-portal.md:27–37`, `docs/use-cases/m3.yaml:12–23`. D01/03–05/07/09/20/27, REQ-016–019/065/067–069/071–073/084/091, UC-018/019, TST-034/036–038/040–042/053/060.
- **Problem and impact** — “Fundamental” is undefined across modes and overlaps with all fields and all direct relationships. The design can render first-page edges only with remaining pages requiring JS despite D20. Dashboard indicators must remain visible through personalization. The drafted REQ-068 enumerates indicators without the non-hideability rule found in D04 rationale and the test step. Catalogue/field requirements lack type-by-type coverage.
- **Resolution and closure** — List the addressable pages, sections and link/pagination capabilities required with JS disabled in each mode. Define field representation and no-JS access versus interactive filtering/copy, and state limits gracefully. Assert all authored direct edge tuples remain reachable after static pagination. Test diagnostic-only navigation, a one-type project and a ten-type project, invalid direct routes and personalization in every status.
- **Additional human functional approval** — Clarify what qualifies as fundamental consultation if the original discussions do not settle it. Maintain D07 and D09 completeness.

### M3-SR-010 — MAJOR — Candidate URLs cannot represent all released IDs portably

- **Affected** — `docs/architecture/m3-portal.md:27–29`, `schemas/artifacts-0.1.schema.json:35–39,219–235`. D08/28–30/33, REQ-072/092–094/097, UC-018/019/021, TST-041/061–063/066.
- **Problem and impact** — The grammar is uppercase ASCII and numeric but has no short maximum. The isolated 308-byte ID fixture passed released validation, while `ID.html` would be a 313-byte path component on a 255-byte-limited volume. Naive truncation would sacrifice uniqueness and a project-wide collision suffix can change past URLs. Even encoded paths have host and request-length constraints.
- **Resolution and closure** — Define an ID-only stable portable route scheme, collision detection/handling, stable section fragments, path-component and host expectations, and a controlled failure when a supported host cannot safely represent an input. Do not silently drop a valid artifact or change its engineering validity. Verify long and boundary IDs across supported filesystems, root/nested relocation and document updates.
- **Additional human functional approval** — No if a portable scheme honors D08 and D28. Yes for a new content validity ceiling or reduced hosting guarantee.

### M3-SR-011 — MAJOR — Mixed-generation detection and host compatibility lack explicit scope

- **Affected** — `docs/architecture/m3-portal.md:27–29`, `docs/requirements/m3.yaml:174–200,264–272`, ADR-011 §Proposal. D20–22/29/30, REQ-084–086/093/094, UC-017/021, TST-053–055/062/063.
- **Problem and impact** — Host-agnostic static pages can be served through partially updated caches. A stale HTML document can independently follow links to a different generation, and JS-off navigation cannot run a generation check. With JS on, checking asset generation IDs only at bootstrap misses later stale partitions and old app/new data combinations. Network tests that “disable network” can accidentally remove the local HTTP server or rely on fallback residue.
- **Resolution and closure** — Define minimal host semantics, caching expectations, direct entry and nested link behavior, generation/version scope for every resource and user-visible degradation if parts are missing or inconsistent. Specify what can be guaranteed for static no-JS navigation, and test old/new HTML, scripts and shards, repeated partial loads and offline first visit over local HTTP.
- **Additional human functional approval** — Clarify the intended mixed-generation guarantee where it extends across no-JS documents or an arbitrary host serving inconsistent files.

### M3-SR-012 — MAJOR — Output ownership and interrupted replacement lack safe invariants

- **Affected** — `docs/architecture/m3-portal.md:11,31–33`, `docs/planning/m3-open-questions.md:8`, REQ-090/096, `docs/architecture/m1-local-input.md:7–16`. D16–18/26/29/32, REQ-080–082/090/093/096, UC-017/021, TST-049–051/059/062/065.
- **Problem and impact** — “Compatible managed” and “unexpected files” lack definitions for edited generated files, foreign matching markers, target aliases and same-parent staging. Interrupted rename between old and new can leave no active tree. Concurrent destinations can overlap even with distinct lock names. The candidate default `build/portal` is ignored in ReqSpindle, but generic repositories may count it as unignored content on the next run. User additions at owned paths, source directories included by globs and non-generated sibling files could be lost or become inputs.
- **Resolution and closure** — Specify protected input and parent overlap checks, ownership and inventory verification including modified files, alias-aware locking, staging/recovery and durable activation predicates. Define an unambiguous old/new/recovery outcome after each fault, including marker creation, first rename, new activation and cleanup. Guarantee stable observed Git state under the adopted output layout by using authorized external or ignored outputs and verifying no input contamination. Test modified expected files, unmanaged targets, interruptions, open handles, disk exhaustion, races and engineering↔diagnostic swaps.
- **Additional human functional approval** — Clarify acceptable reader downtime and treatment of user-modified managed paths where not settled. Mechanics remain implementation planning.

### M3-SR-013 — MAJOR — Search, graph and decomposition lack independent semantics and limits

- **Affected** — `docs/requirements/m3.yaml:39–101,246–254`, `docs/architecture/m3-portal.md:35–37`, `docs/architecture/traceability.md:5–17`. D05/06/09–11/28, REQ-018/019/022/069/070/073–075/092, UC-018/019, TST-038/039/042–044/061.
- **Problem and impact** — Search relevance appears in the rationale and test step without a requirement for deterministic ranking logic and ties. Facet behavior under unavailable evaluation, Markdown indexing scope, Unicode matching, sort order, phrase semantics and sharing without personal values are unspecified. Multi-root depth and direction, cycles, bounds, filtered connector visibility and de-duplicated ancestor/descendant counts are likewise unresolved. `derives_from` source means child, so an undefined root rule could invert decomposition. Enumerating all paths in a multi-parent DAG can be exponential while all inputs satisfy M2.
- **Resolution and closure** — Specify fields, query/filter combination, completeness, deterministic ordering, view serialization, traversal/limit behavior, exact vs unknown counts, and exhaustive direct-edge alternative. Define hierarchy orientation and filtering while preserving canonical identity. Test golden match/order sets, symbolic query state with personal criteria excluded, cycles, diamonds, disconnected multiple roots, deep/DAG/high-degree cases and no inferred edges or satisfaction.
- **Additional human functional approval** — Confirm ambiguous relevance, shareable external views and bounds behavior when consequential to the approved experience. Index/traversal libraries are technical choices.

### M3-SR-014 — MAJOR — Accessibility and performance targets lack release oracles

- **Affected** — `docs/requirements/m3.yaml:237–254`, `docs/verification/m3-traceability.md:47`, `tests/acceptance/m3.yaml:374–401`, M2 report §Restitution and resources. D10/11/20/22/27/28/34, REQ-074/075/084/086/091/092/098, UC-018/019/022–025, TST-043/044/053/055/060/061/067.
- **Problem and impact** — WCAG 2.2 AA “target”, “modern” browser and “responsive” do not establish an acceptance threshold. Browser families and candidate dataset sizes are named, but transfer, CPU/memory, first-load, search latency and graph responsiveness objectives are absent. A full multi-megabyte payload may meet graph correctness while making baseline consultation unusable on mobile.
- **Resolution and closure** — Define targeted WCAG conformance/exception process and tested screens and critical tasks, supported versions or policy, viewport/zoom and assistive tech, baseline static payload constraints, response and repeatability measures with representative data/devices. Separate graph presentation limits, browser/import protection and generation resource failures from engineering validity. Test measured objectives, keyboard/focus, announced omissions, high-contrast status, and narrow screen workflows.
- **Additional human functional approval** — Confirm conformance expectations and any accepted support/performance exceptions. Measurement runner and performance tuning can remain open.

### M3-SR-015 — MAJOR — Canonical output and fingerprint contracts are underspecified

- **Affected** — `docs/architecture/m3-portal.md:29,33`, `docs/architecture/m3-workspace.md:13`, `docs/planning/m3-open-questions.md:8–9`, `docs/architecture/m2-report.md:57–end`. D21/26/29/30/38, REQ-085/090/093/094/102, UC-017/021/023, TST-054/059/062/063/071.
- **Problem and impact** — A candidate hash over paths excluding the manifest does not define serialization, inventory membership, generation-ID placement or whether any hashed file embeds the final hash. Such embedding has a circular dependency. Unicode normalization and order can change authored values or match results. The M1 scalar parser and the artifact schema are separate. Schema 0.1 has no authored numeric field, so the immediate fidelity risks include coercing numeric-looking strings and accepting invalid numeric values in new projection or fingerprint contracts. Different assets built from nominally identical release inputs can defeat byte identity.
- **Resolution and closure** — Specify UTF-8/LF, canonical number and ordering rules for generated counters and new fields, preservation of numeric-looking strings, path normalization, hash domain/version, authoritative authored order, asset build inputs, inventory/manifest coverage and noncircular generation identity. Distinguish M2 report, portal and target fingerprints. Compare all bytes including manifest separately from fingerprint self-reference exclusions. Golden vectors should cover Unicode, numeric-looking strings and generated counters, authored lists, CRLF-equivalent normalization as defined by M2, dirty provenance and both portal modes.
- **Additional human functional approval** — No for fidelity, deterministic representations or pinned production. Clarify any proposed change to the meaning of unchanged content.

### M3-SR-016 — MAJOR — CI retention and trusted deployment lack immutable authorization binding

- **Affected** — `docs/requirements/m3.yaml:147–155,273–290`, ADR-011 §Proposal, `docs/architecture/m3-portal.md:11,21,31–33`, `.github/workflows/m1.yml` and `m2.yml` permissions/triggers, TST-065 steps. D17/25/31/32/34, REQ-023/081/089/095/096/098, UC-021/025, TST-050/058/064/065/067.
- **Problem and impact** — A successful build, eligible payload and human authorization are separate facts. The current reference workflows resolve actions through mutable major-version tags, so their pinning practice provides no immutable deployment supply-chain baseline. The draft does not bind them to the exact content inventory, project SHA, trusted wheel identity and accepted release. Untrusted review outputs and operational reports may need confidential retention. Concurrent releases can finish out of order. Existing workflows are read-only verification and contain no M3 deployment evidence. A successful test deployment cannot authorize the official public portal.
- **Resolution and closure** — Define release authorization and disclosure inputs bound to immutable artifact provenance and digest, verify the payload at a least-privilege trusted deployment stage, separate review and deployment credentials/artifact access, preserve the last authorized successfully published release on denial/failure and define ordering. Rehearse on an isolated host, exercising selected negative states and foreign/stale artifacts. Verify official release follows independent verification and owner acceptance, with no circular generation inputs.
- **Additional human functional approval** — Confirm the authorized publication/disclosure roles and release target. Workflow provider details and retention mechanism may be planned separately.

### M3-SR-017 — CRITICAL — Logical project isolation is conflated with browser security isolation

- **Affected** — `docs/planning/m3-decisions.md:297–305,347–355`, `docs/architecture/m3-portal.md:27–29`, `docs/architecture/m3-workspace.md:3–7,17,23`. D02/22/25/30/35/37/38, REQ-066/086/089/094/099/101/102, UC-018/021–023, TST-035/055/058/063/068/070/071.
- **Problem and impact** — The architecture notes that origin storage is not security isolation, while requiring independent colocated portals and private personal review. Paths at one origin share browser storage authority. A logical project key namespaces records and cannot protect them from another application with the same origin. The title, path, source HEAD and configurable namespace cannot alone supply stable collision-safe project identity. Diagnostic-only builds with invalid configuration may lack even a valid project identity. A fallback or permissive import can disclose a stakeholder’s context or attach it to the wrong project.
- **Resolution and closure** — Make the same-origin trust contract explicit, decide whether independently controlled projects require isolated origins for personal functionality, and define the permitted fail-closed or temporary behavior when identity/trust is indeterminate. Establish stable logical ID issuance and clone/fork semantics, rename/relocation, deliberate transfer and legacy compatibility. Test two distinct projects with equal titles and namespaces, same project across generations, diagnostic-only unknown project, and distinct versus shared browser origins. Disclose real isolation limits in hosting and workspace behavior.
- **Additional human functional approval** — **Yes.** Define the threat model and acceptable same-origin workspace support without silently dropping D02/D30/D35.

### M3-SR-018 — MAJOR — Exchange ingestion and degraded persistence lack bounded behavior

- **Affected** — `docs/architecture/m3-workspace.md:3,15–23`, REQ-088/101, `tests/acceptance/m3.yaml:332–345,514–528`. D24/28/35–37/39, REQ-088/092/099–101/103, UC-022–024, TST-057/061/068–070/072.
- **Problem and impact** — “Validate structure/size/depth” leaves scopes and enforcement timing undefined. Invalid or oversized content can reach preview or storage before validation. Ambiguous keys, unsupported kinds and unsafe object handling can change merge meaning. Browser eviction, quota and denial have different outcomes. A temporary copy reopened next session may disappear, and exporting after transition to degraded mode may omit the last durable state if the UI does not distinguish it.
- **Resolution and closure** — Specify when bounds are enforced, validation on both parsing and referencing, accepted kinds/versions and fail-closed schema behavior. Define observable saved/pending/temporary status, preservation of last durable state, retry and backup recovery. Test each boundary, malformed and ambiguous records, unsupported versions, denied storage, quota failure mid-write, eviction, and explicit export of the selected recoverable state. Enforce no storage mutation during import preview.
- **Additional human functional approval** — Confirm safety-related workspace limits and expected degraded feature scope if they restrict an approved workflow. Schema/library and database choice are technical.

### M3-SR-019 — MAJOR — Backup, feedback and response identity and merge semantics are incomplete

- **Affected** — `docs/architecture/m3-workspace.md:7–9,15–23`, ADR-010 §Proposal, `docs/requirements/m3.yaml:309–353`. D35–39, REQ-099–103, UC-022–024, TST-068–072.
- **Problem and impact** — One ID per annotation is insufficient for edited contributions, independent reviewer records and response references unless scope and version semantics are defined. The conceptual contract does not state whether restore replaces the complete workspace, when local IDs change, how deletes/archive survive merges, or how exact-repeat comparisons work after schema migration. Preview and commit can race between tabs. “Explicit conflicts” does not choose safe outcomes for conflicting edits, duplicate packages or a response after deletion.
- **Resolution and closure** — Specify versioned discriminated exchange envelopes and identity/parent tuples, original immutable versions, per-workspace mutable review records, equality and conflict decisions, absent references and full restore versus merge semantics. Bind preview to a revision and commit atomically against it. Define whether deletion requires a retained reference or a tombstone. Verify deterministic aggregate state across repeated import, edits from two tabs, cross-device backup, unknown responses, merge conflict, abort and readback after failed migration.
- **Additional human functional approval** — Yes for observable restore/merge, original-version and conflict/deletion behavior where the register is insufficient. Internals may be chosen later.

### M3-SR-020 — MAJOR — Annotation comparison lacks per-target identities and state precedence

- **Affected** — `docs/architecture/m3-workspace.md:7–13,23`, `docs/architecture/m2-report.md:32–42`, REQ-099/100/102. D14/35/36/38/39, REQ-078/099/100/102/103, UC-020/022–024, TST-047/068/069/071/072.
- **Problem and impact** — An array index in a field pointer can identify different authored content after reordering. Identity for policy and hygiene diagnostics is available, but nonpolicy diagnostics lack a generic stable identity. Rule content can change under the same code, and declaration rationale can change without usage changing. A retained diagnostic's core may remain comparable while explanatory details are clipped. Project and proposed additions may lack artifact applicability. A generic complete-population rule does not give the right outcome for all these cases.
- **Resolution and closure** — Specify target-by-type key, canonical content scope, completeness and state precedence. Explicitly decide comparisons of absent fields versus null, modified order, deleted edge, disabled rule, omitted diagnostic and unsupported profile. Use `missing` only with compatible identity and a complete relevant population, `unavailable` for missing evidence, `incompatible` for unsupported comparison/profile and `not_applicable` where no comparison is meaningful. Allow core comparisons only with an explicitly core-only profile. Compare saved original and refreshed snapshots independently, preserve list progress, and test immutable original bytes with golden vectors and suppression of resolution labels.
- **Additional human functional approval** — Confirm target scope, supported type/target pairs and behavior when a comparable selector cannot exist. Technical fingerprint algorithm can remain open subject to those results.

### M3-SR-021 — MAJOR — Feedback round trip and AI handoff authorization are underspecified

- **Affected** — `docs/use-cases/m3.yaml:62–80`, `docs/architecture/m3-workspace.md:17–21`, `docs/planning/m3-decisions.md:387–395`, `tests/acceptance/m3.yaml:543–556`. D01/02/36–39, REQ-065/066/100–103, UC-023/024, TST-034/035/069–072.
- **Problem and impact** — The single reviewer scenario mentions response export/import but leaves the direct stakeholder and external implementer transitions implicit. An example disposition “already_addressed” could be mistaken for engineering fact or applied to the wrong revision. The words “untrusted” and “no implementation authorization” do not establish a structured distinction between contributor content, reviewer recommendations and a separate trusted instruction channel. Blind interpretation of imported text by an agent is a foreseeable authority error.
- **Resolution and closure** — Model the 14-step workflow with actor/authority transitions, separate immutable original content from review fields, reference original revision in responses and define unresolved correlation. Specify selection/preview for stakeholder feedback, handoff and response, and annotate content trust in JSON and readable exports. Require independent explicit implementation authorization through the external engineering workflow. Verify two contributors, an edited original, two reviewer records, an out-of-order response and a reviewer recommendation with no engineering changes until an approved Git action occurs.
- **Additional human functional approval** — Confirm unresolved response matching and disposition meaning. A separate authority channel follows the existing functional choice.

### M3-SR-022 — MAJOR — Acceptance governance and evidence conditions are incomplete

- **Affected** — `docs/verification/strategy.md:1–9`, `docs/verification/m3-traceability.md:47`, `docs/use-cases/m3.yaml:81–89`, `tests/acceptance/m3.yaml:445–486`, AGENTS.md approval rules. D31–34, REQ-095–098, UC-021/025, TST-064–067.
- **Problem and impact** — The new traceability page lists the phase sequence, but verification strategy is largely historical and UC-025 does not distinguish reviewers from approval authority. TST-067 audits evidence abstractly and TST-065 combines technical deployment rehearsal with acceptance. There is no reliable checklist for revision binding, independence, unresolved blockers, justification of skips and deviations, or preventing an official portal before authorization.
- **Resolution and closure** — Define phase-specific required evidence, approval actor, exact revision binding, handling of deviations and independent closure for blocking findings. Treat reference test hosting as technical acceptance evidence. Verify review/plan/authorization gates, manual plus automated procedures, unchanged protected contracts, and separate human acceptance and official release action.
- **Additional human functional approval** — No for applying the recorded gates. Approval of any actual deviation remains with its designated human authority.

### M3-SR-023 — MINOR — Existing deferred capabilities need explicit allocation and risk alignment

- **Affected** — `docs/architecture/architecture.md:4–12`, `docs/use-cases/use-cases.yaml:50–97`, `docs/planning/roadmap.md:8–15`, `docs/risks/risks.yaml`. D01/11/33/34, REQ-020/075/097/098, UC-004/006/017/019/025, TST-044/048/066/067.
- **Problem and impact** — The roadmap appropriately reserves M4–M8, but the general architecture and old use cases describe multiple sources, inferred matrix/evidence views and analysis that can be read as belonging to portal responsibilities. The M3 risk catalogue remains limited to historical risk entries despite this scope. These are legacy ambiguities; no changed approved future artifact or project-specific runtime exception was found.
- **Resolution and closure** — Label milestone ownership in overview and trace; include explicit negative acceptance cases and risk owners for workspace, staged output and publication. Verify no M3 allocation depends on a future evaluator, evidence importer, additional repository or general impact engine.
- **Additional human functional approval** — No unless changing accepted milestone boundaries.

### M3-SR-024 — MINOR — Wording and test method defects weaken audit readability

- **Affected** — `docs/requirements/m3.yaml:345–353`, `tests/acceptance/m3.yaml:291–303,430–486`, `docs/verification/strategy.md:1–9`. D21/31/32/34/39, REQ-085/095/096/098/103, UC-017/021/024/025, TST-054/064/065/067/072.
- **Problem and impact** — REQ-103 says “shall dedicated received feedback view”. TST-067 duplicates “acceptance” in the title. Several cases labelled automated include qualitative documentation, license, accessibility or permission inspection. The M1 section of the strategy still says all procedures are unexecuted without a historical qualifier, while formal acceptance records record actual work. These issues can obscure responsibility and the evidence expected.
- **Resolution and closure** — Correct the draft wording and titles, label historical text, and assign automated and manual evidence to explicit test procedures.
- **Additional human functional approval** — No.

### M3-SR-025 — OBSERVATION — Released self-validation warnings are a valuable regression fixture

- **Affected** — `reqspindle.yaml:1–13`, M2 report §Counters and populations, `docs/requirements/m3.yaml:30–38,147–155,282–290`. D04/17/32, REQ-068/081/096, UC-018/021/025, TST-037/050/065.
- **Evidence and consequence** — Both pinned checkouts produce 57 identical warning-level policy violations, no waivers and exit 0. This should not be read as new M3 warning debt or cleared by altering historical lifecycle records. It provides a fixture where integrity, compliance and blocking outcomes visibly differ.
- **Resolution and closure** — Record the expected status tuple in self-hosting acceptance and verify the configured default publication eligibility separately from explicit approval. Preserve existing records unless an independently approved change resolves their underlying lifecycle links.
- **Additional human functional approval** — No for the fixture. Any change to approved historical engineering records follows normal approval rules.

## Open Questions Requiring Human Decisions

1. **Authored values and disclosure** — Decide what complete authored publication means when free text, rationale, links or resource bytes contain protected values. Approve explicit refusal, scope or publication-authorization behavior. SR-007.
2. **Project and browser trust** — Decide whether untrusted colocated projects may offer personal persistence at one origin, and what mode is supported with unresolved project identity. Clarify project fork/duplicate and cross-origin behavior. SR-017.
3. **Configuration interoperability and publication default** — Decide whether projects opting in to new config may cease working with the released M2 executable, and confirm whether validated means M2 exit 0 even for noncompliance. SR-003, SR-005.
4. **Review and exchange behavior** — Resolve conflicting revisions, replace/merge, deletions, responses to missing or earlier originals, per-list progress identity and meanings of personal dispositions. Approve behavior where no stable target comparison exists. SR-019–021.
5. **Portable consultation and quality envelope** — Confirm minimum static/no-JS access and mixed-generation guarantees, resource permissions, host/browser assumptions and error/degraded behavior, accessibility target and supported workflow performance. SR-008–014, SR-018.
6. **Publication ownership** — Confirm who authorizes disclosure and deployment, and acceptable replacement downtime/recovery responsibility. The recorded choices do not establish these operational authorities. SR-012, SR-016, SR-022.

## Recommended Specification Changes

Resolve the two critical boundaries first, then baseline a normative build/configuration matrix, single-run input/projection schema and activation/deployment contract. Baseline observable workspace identity, persistence, exchange and target-comparison behavior together so they can be independently verified. Reconcile original requirements, components, ADRs and use cases without changing approved M1/M2 engineering semantics. Replace decision-text acceptance assertions with independent expected states, fixture content and stage-specific evidence.

Technical choices that may remain open for the implementation plan include the parser/template/graph libraries, database implementation, lock and atomic-replacement primitives for each OS, exact sharding/indexing algorithm, UI layout and test runner. Their selection remains constrained by baseline behaviors, failure and trust invariants, supported environments and verification criteria. The numerical workload and resource budgets can be calibrated in planning when the baseline already fixes representative workloads, metric definitions, required limits/threshold-setting gate and negative behavior. An optional improvement is to promote the reviewed baseline’s existing warning-only case to a named self-hosting fixture beside clean compliant and blocking-error cases.

## Specification Approval Readiness

**M3_SPECIFICATION_NOT_READY_FOR_APPROVAL**

Blocking critical findings are **M3-SR-007** and **M3-SR-017**. Blocking major findings are **M3-SR-001–006, M3-SR-008–016 and M3-SR-018–022**. They require normative correction and independent re-review before a human M3 baseline decision. Human functional ambiguities are called out separately in the findings and open questions. Mechanism choices consistent with those resolutions may proceed in later planning after the human baseline checkpoint. M3-SR-023 and M3-SR-024 are localized corrections. M3-SR-025 is an observation.

A passing M2 validation report establishes structural suitability of the draft artifacts. It does not close any approval blocker on product behavior, publication safety or acceptance criteria. The human baseline, implementation plan, authorization, implementation verification and acceptance, and publication remain separate decisions.

## Review Limitations

The supplied decision register is a paraphrase. No transcript of the 39 decisions was available to resolve ambiguities. No M3 runtime or release candidate exists in the pinned tree, so this review has no observed M3 browser, accessibility, load, fault injection, packaging, security or deployment results. Those cases and closure tests are proposed. Operating-system evidence newly executed here is Linux only; historical records supply the other OS context. The 0.3 probe established released version rejection and did not evaluate a future schema. The long-ID probe established an accepted input and local filename constraint and did not test a completed M3 routing scheme. The custom audit uses released schemas and the pinned relationship table and does not establish semantic completeness of the M3 baseline.

## Final Conclusion

Return the draft for specification resolution. Preserve the 39 functional decisions and the released M1/M2 behavior while closing the disclosure and origin-trust contradictions, binding evaluated facts to verified output and external authorization, and making the review workspace and acceptance lifecycle reproducible. Reassess the corrected pinned baseline before requesting human approval.
