# Approved baseline and released M2 assessment

| Reference | Commit | Tree |
| --- | --- | --- |
| Starting spec/m3 | `1e3fbd4fefce746599a01daf8f05da36a8228124` | `6046347029e8cbfedd2fba1387680340c7e2810d` |
| Human-approved normative text | `f923f8579c185fb8707a454774b288882520c8c9` | `ea4259a2556dad71f1e9546dbba83b2cf0c5bc66` |
| Human approval record | `175e122941c319aa4d2f89b176bdf0f1fb8bf1ea` | `aca96adc5065085e1323ed5c52e251696833013c` |
| Review integration | `521479988f10245a13a397a59eac1de31ef17e52` | `94058b8db2682616db85bf2cc6a5f8faada2a83a` |
| Round five archive | `6690094cf2fef4420d362c045dc8123aa7267106` | `d441c853843c4d61d82d56c302f44c6097adf952` |
| v0.2.0 | `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` | `20130531896c00fc6a56fb0d85d5b87fa0fa315e` |
| v0.1.0 | `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f` | `03ec5ba935052a9805b079d1464912df69ea8d4e` |

Both annotated remote tags peel to the expected commits. The merge has the reviewed candidate and final archive as parents. It preserves all 158 candidate path/blob/mode entries and adds exactly 90 matching review/archive entries. Its child adds only the approval statement. The next commit changes lifecycle metadata for 93 M3 requirements, 88 tests, nine dedicated use cases and three ADRs (also proposed → accepted). The roadmap, open questions and resolution tracker changes record planning and review status. Engineering data comparison verifies all relationship tuples and authored payloads modulo these promotions. [Audit](evidence/tree-and-lifecycle.json) · [Probe source](evidence/tree-audit.py) · [Remote refs](evidence/remote-refs.txt)

Built an isolated v0.2.0 wheel and installed it in Python 3.12.14. Used clean, ordinary detached clones. All ten command invocations exited zero with empty stderr. Both validation outputs repeated byte-for-byte; the exact reviewed output also matches the round-five archive. Policies bytes match across checkouts. Rules required no project. [Exact commands](evidence/commands.txt) · [Hashes](evidence/sha256.txt) · [Environment](evidence/environment.txt) · [Packages](evidence/packages.txt) · [Wheel](evidence/wheel-sha256.txt) · [Approved report](evidence/approved-validate-first.json) · [Policies](evidence/approved-policies-first.json) · [Rules](evidence/rules-first.json)

Both checkouts have 339 artifacts, 797 resolved typed relationships, 23 files, complete evaluation, valid integrity, non_compliant policy, and zero errors, info, waivers and diagnostic omissions. Reviewed warning count is 57; promoted count is 68. All 57 historical records survive exactly. The 11 additional warnings are APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE on existing addresses edges from the following newly approved requirements to still-draft historical use cases.

| Requirement | Use cases |
| --- | --- |
| 016 | 003, 007 |
| 017 | 003 |
| 018 | 003 |
| 019 | 003, 004 |
| 020 | 003 |
| 021 | 003, 004 |
| 022 | 003 |
| 023 | 007 |

Of 98 newly applicable edges in this row, 87 pass and 11 warn. REQUIREMENT_WITHOUT_ALLOCATION and REQUIREMENT_WITHOUT_ORIGIN each move 93 disabled → passed. USE_CASE_WITHOUT_ACTOR and USE_CASE_WITHOUT_REQUIREMENT each move nine disabled → passed. APPROVED_REQUIREMENT_FROM_UNAPPROVED moves 46 not_applicable → passed. APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION moves 170 not_applicable → disabled under unchanged effective defaults. All remaining policy rows match. Git HEAD changes as expected. No new structural defect or unexpected compatibility change was observed. BASE-07 uses the archived 57-warning control at its exact revision and separately compares M2 and candidate wheels on the same promoted input.

Reran the M2 default pytest suite against the installed package on Linux. An initial run elected pytest importlib mode and failed during collection because the released fixtures use bare sibling imports. The stock invocation passed 990 with one Windows-only skip. M1 79 passed and one Windows-only skip is reused round-five evidence. [M2 log](evidence/m2-pytest-retry.txt) · [JUnit](evidence/m2.junit.xml) · [Round five](../../reviews/m3-specification-review-round-5.md)

## Code integration inventory

| Released entry point | Current contract and integration seam |
| --- | --- |
| `cli.main`, `Once`, `raw_stdout`, `transport.deliver` | Argparse dispatch, unique options, byte commitment tracking and bounded recovery. Add build dispatch and a distinct build result constructor. |
| `configuration.configuration`, `resolve_configuration`, `identity_key`, `schema.validator` | Confined fixed configuration, version/schema checks, resolution/semantic errors, keyed exact waivers and offline registry. Factor raw/common projection and engineering resolution behind current commands; check 0.1/0.2 rejection parity. |
| `parsing.yaml_data`, `parse`, `filesystem.Directory`, `discover`, `read_input` | Strict UTF-8 YAML/Markdown, custom conversion and YAML depth limits; scoped input discovery and open-time checks. Reuse classification and pattern vocabulary for resource authorization. Managed output needs mutation-specific handles and transactions. |
| `git_source.inspect`, `trusted_git`, `git_command`, `copy_metadata` | Constrained local metadata mirror and sanitized Git. Extend with explicit safe blob comparison and protected ignore/tracked checks. Distinguish Git comparison unavailable from untracked. |
| `engine.authorize`, `inspect_source`, `discover_paths`, `collect_graph`; `graph.Collection.resolve`; `decomposition.check_cycles` | Root authorization, source discovery, declarations, authored edge indices and reverse references, iterative SCC integrity. Reuse collection once. Full graph is private until normal restitution confirms availability. |
| `evaluation.Evaluation`, `EvaluationSnapshot`, `evaluate_stages`, `engine.validate_project` | Frozen dataclass is currently shallow, holds private diagnostic ledger. Factor an entry accepting pre-resolved configuration without reparse, and an internal qualified handoff. Preserve M2 bucket counts and terminal precedence. |
| `rules.catalogue`, `effective_settings`; `policies.evaluate_policies`, `record_outcome` | Fifteen ordered aggregate rows. Adjudication has matched waiver keys, candidate identity and lifecycle lookup. Capture sidecar scope only for selected diagnostics, commit matched set/definitive uses before hidden accumulator disposal. |
| `restitution.select_diagnostics`, `reduce_item`, `validation_report`, `discovery_report`, `report.render_json` | Canonical ordered bounded selection and independent detail clipping. Preserve selection provenance internally through ordinal/sidecar. Reuse exact selected released objects, capped at 1,000 records, plus per-item and aggregate encoding caps as implemented. |
| `setup.py:BuildWithSchemas`, `pyproject.toml`, `MANIFEST.in` | Installed wheel contains canonical runtime schemas and console script. At implementation, package prebuilt static assets/templates; test without a checkout. |
| `tests/m2`, `tests/acceptance`, `tests/integration`, `tests/unit`, `.github/workflows/m{1,2}.yml` | M2 default suite, separate historically pinned M1 suite and engineering acceptance definitions. Keep version-targeted workflow and evidence behavior. |
