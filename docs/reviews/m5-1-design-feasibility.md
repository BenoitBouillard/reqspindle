# M5.1 — Consolidated validation and feasibility evidence

Date: 2026-12-15. Evidence provider: Codex local execution, supplied by owner as report.md and evidence.zip. Tested candidate `e1e0212f4ff009414b63736bd885819c98f72b0e`, tree `aac75748dde87b7dd3d228017adbc0990944fdcc`. Previous deterministically validated specification `feae1dfa4f798ee921a272546b4435def4f0d921` and v0.5.0 are reported ancestors. This is a sanitized evidence record, not a new execution or independent review.

## Source integrity and limitations

Original report SHA-256: `82fcd9ac4e2136e5e82c9b79dd66ec177a2f4b3a5c81cc04e6a0ebb98f6d5b0b`.
Original evidence.zip SHA-256: `d01d605289fc3c5ed3c248f9996d094fe05ce4dd4ba0c4c040196deac7c1d95f`.

The design author inspected the supplied report, machine-readable result files and archive inventory. The separately supplied report matches the report in the archive byte-for-byte; all 40 listed file digests match sha256.json (the manifest itself is the sole unlisted entry). Hash verification establishes consistency, not independent execution or authenticity of the experimental results. Original archive and report remain with the owner; do not publish raw evidence containing local filesystem paths, private client configuration details or other local operational data. Source filenames below identify original evidence members, not files added to this repository.

Environment: macOS 27.2 (26B123), arm64, APFS, Python 3.11.7, Git 2.54.0, jsonschema 4.26.0, referencing 0.37.0, PyYAML 6.0.4. ReqSpindle 0.5.0 built from tag commit `d7277debda5b7bc413e83999758ddf25ce7fffc7`, not independently verified published release asset. Existing local dependencies reused; isolated MCP environment. No product implementation, source changes, regression/acceptance suite execution or approval. No Linux native execution.

## 1. Deterministic engineering validation — PASS

Command (local paths normalized): `PYTHONPATH=<disposable-runtime> <python> -m reqspindle validate --project <clean-detached-checkout> --format json`. Both baseline and candidate returned exit 0, integrity valid, complete evaluation and diagnostics, compliant policies, zero omissions.

| Metric | Baseline | Candidate |
| --- | ---: | ---: |
| Collected files | 40 | 40 |
| Artifacts | 669 | 675 |
| Assessed approved requirements covered | 249/249 | 285/285 |
| Draft requirements excluded | 71 | 35 |
| Detected / exported diagnostics | 0 / 0 | 0 / 0 |

69 approved specification records and six draft architecture records confirmed; 102 allocation edges exactly match the approved table. 49 edges target draft components; APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION was already off, not changed for this validation. Effective policies unchanged; waivers empty. Shared records changed only as authorized (69 statuses and relationships in 36 requirements). No added/removed/severity/outcome-changed diagnostics. Coverage is definition coverage only. Evidence: candidate.json, baseline.json, engineering-results.json, git-evidence.json, commands.txt.

## 2. Schema and canonical encoding — PASS with S1

Six Draft 2020-12 meta-validations, 46 registered schemas (40 released + six design catalogues), 953 resolved reference occurrences offline, 61 selected roots with valid instances. 289 shape vectors, 286 matched expectations; three unexpected acceptances of terminal LF in canonical ID, source key and snapshot guard. Full 675-record EvaluationFacts projection validated. Shape checks deliberately do not establish semantic equality, authority, completeness or eligibility.

S1: replace terminal dollar anchors consistently in MCP exact-string patterns; retain full-string semantic validation. The design author reproduced the three failures and tested the proposed fix in memory using a separate Python/jsonschema environment: each of the three invalid strings rejected and its valid counterpart accepted. This is a focused check, not a rerun of the 289-vector suite on the successor. Record correction separately; independent review and targeted successor evidence still required.

Canonical vector SHA-256 `2cd5daa87f5872eee85719c510a2cea8f98470de85e1947d5ba2bb47bfd9278f`. Canonical UTF-8 bytes, domain separation, YAML/JSON equivalence, operation permutation equivalence and authored-array significance verified. OpenSSL agreed. Rejected floats/nonfinite values, surrogates, duplicate keys and aliases. Evidence: schema-results.json, vector-results.json, canonical-results.json, schema-fixtures.json.

## 3. Integration feasibility — FEASIBLE, D1 correction

WP1–WP6 can reuse the existing evaluator. Standalone captured-byte overlay matched summary, graph, coverage, policy results/compliance and diagnostics without writes; an in-memory actor edit evaluated. Federation virtual equivalence and new-file Git eligibility not exercised. Use engine.collect_graph / evaluation.evaluate_resolved_stages and federation.collect_source / federated_graph.evaluate_graph with shared byte/membership provider. Capture via filesystem.read_input, git_source.PreparedSource.capture/finish, verify_observations and federation.RootBinding.check; current frozen EvaluationSnapshot is shallow and requires deep isolation. Full internal diagnostic population retained 6,000 vs displayed 1,000: use pre-clipping ledgers and ownership for blocking sets. Reuse coverage.compute_coverage, traceability.Matrix, schema.REGISTRY, parsing.parse, graph.envelope, next_id.Inspection.scan; introduce complete multi-allocation inspection. managed_files.publish(replace=True) uses unconditional os.replace and is not sufficient. Bare pytest selects tests/m2; include M5.1 and applicable regression explicitly.

D1: unignored untracked files within configured scope are eligible; only ignored untracked files excluded from collection, while next-id can inspect them. Correct wording in detailed Change Set design. No staging. External operational storage and existing-parent constraint are proposed refinements, not independently approved scope restrictions. Evidence: integration-results.json, integration_probe.py.

## 4. MCP feasibility — GENERAL-PURPOSE CLIENT DEMONSTRATED

Official Python MCP SDK v1.26.0, protocol 2025-11-25 negotiated over local stdio; SDK client discovered/invoked eleven synthetic tools, advertised input/output schemas, equivalent structured and compact JSON text, invalid input rejected, bundled definitions resolved offline. No network listener. Standard CLI and validation ran without MCP package installed/imported. Actual optional wheel extra not implemented or tested. Tested SDK 1.x API is the candidate, not an unrestricted major-version dependency.

Claude Desktop 19.9903.1 normal chat: owner reported successful get_project with expected synthetic M51-DISPOSABLE-PROBE response; server audit corroborates calls. General-purpose ChatGPT compatibility not demonstrated; Codex invocation is not a general-purpose client. Temporary Claude configuration entry removed by agent; user restart still advised; user-controlled Codex test entry not removed. This meets basic real-client feasibility, not TST-317 or a product engineering workflow. Discovery input/output schema sizes about 226 KB total, largest output about 58 KB; not business-envelope size or model token measurement. Evaluate schema overhead in TST-318; 64 KiB business limit does not bound tools/list. Evidence: mcp-results.json, mcp-audit.jsonl, client-results.json.

## 5. Native writing and recovery — BLOCKED on N1

Disposable APFS repositories demonstrated Darwin renameatx_np RENAME_EXCL (4) and RENAME_SWAP (2), exclusive creation, no-follow access, cooperative flock, file/directory fsync and F_FULLFSYNC. Parent substitution detectable by recheck but anchored descriptor stays attached to old parent. Uncontended restoration retained dirty bytes/mode 0640. Controlled interruption after publish before progress retained preimages and intent; other failure-boundary probes preserved second file. These are native prototypes, not a product transaction engine or verified pending-apply gate, and not proof of power-loss durability.

N1: open-descriptor edits persisted in displaced inode; check-to-restore exchange retained later external bytes but displaced their target name; check-to-remove quarantine retained unexpected replacement bytes but removed its target name. No compare-and-swap or pathname noninterference. Re-exchanging to undo can race again. Must explicitly decide the concurrency contract and acceptance interpretation before architecture approval/implementation authorization, especially TST-314 unchanged-created-file removal. Stop on observed conflict, retain all versions, no applied/restored claim; do not silently weaken REQ-329–332.

Metadata: modes demonstrated, custom xattr not copied to staged inode; ownership/ACLs/flags/xattrs need concrete inspect/copy/verify or fail-closed strategy. Probe used xattr command, not approved dependency. Root/lock identity, cross-filesystem staging, durable allocation/discovery and directory creation/cleanup remain design tasks. No unconditional replace or blind unlink.

PyYAML candidate retained: default SafeDumper altered interpretation of string 1e3 under strict parser; quoted-string representer round-tripped all 40 collected documents' authored values and synthetic scalar corpus. Preserve raw Markdown body, untouched records and no-op bytes, strict reparse and bind exact virtual/published bytes. Formatting preservation best effort. Evidence: native-results.json, native-supplement-results.json, canonical-results.json, native_probe.py, native_supplement.py.

## Disposition

Engineering validation PASS for exact candidate. Schema meta/ref PASS, S1 correction prepared; D1 wording correction prepared. Standalone integration and real general-purpose client feasibility established within reported scope. N1, metadata and related native details remain open. No architecture approval or implementation authorization; independent review after owner resolution of concurrency contract and design refinements. A documentation/schema-only successor outside artifact collection may reuse engineering validation subject to revision/change-impact check, but corrected schema vectors and affected native behavior require their own evidence. Do not repeat unaffected full validation merely for recording evidence.
