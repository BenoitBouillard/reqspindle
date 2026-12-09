# ReqSpindle M2 implementation plan review

**Recommendation: NOT_READY_FOR_IMPLEMENTATION**

The proposed plan covers the approved requirements and procedures. Before starting implementation, resolve how discovery rejections stop collection and define the state and diagnostic handoff between work packages. Those decisions affect observable counts, integrity, and recovery. The catalogue, waiver semantics, SCC algorithm and report budgets can proceed as specified once the plan addresses those gaps.

## Review basis and coverage

- Reviewed plan commit `3c9e212d17a576d5708bbe6cf4ad962c0a9e103b` on `plan/m2`. GitHub comparison showed it is one commit ahead of `a10e74c2a9e3afe745d006a7da09238d18cce4f8` and adds only the plan document. [Plan](../planning/m2-implementation-plan.md)
- Resolved `m2-spec-approved` to `c8f7ac10488265e5a23d8e4b556a10219d145355`. Compared the integrated tree with the approved specification and accepted M1 source commit `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`. The latter comparison showed no changes to M1 implementation, packaging, executable tests, fixtures, or workflow. Reviewed those source files in the M1 checkout. [Approval](m2-baseline-approval.md) · [Integration record](m2-integration-report.md)
- Matched the exact set of 24 approved M2 requirement IDs, 15 procedure IDs and 31 distinct typed `verifies` pairs against plan §§5–6. There are no missing, extra or duplicate pairs. The compact audit below uses the numeric suffixes of `RSP-TST` and `RSP-REQ`. [Requirements](../requirements/requirements.yaml) · [Acceptance catalogue](../../tests/acceptance/m2.yaml)

| Procedure | Approved requirements reflected in plan |
| --- | --- |
| 019 | 013, 058 |
| 020 | 044, 059 |
| 021 | 014, 045, 046, 064 |
| 022 | 047, 048 |
| 023 | 049 |
| 024 | 015, 057 |
| 025 | 050, 054 |
| 026 | 051 |
| 027 | 052 |
| 028 | 055, 056, 057 |
| 029 | 053, 054, 064 |
| 030 | 058, 059 |
| 031 | 053, 056, 060 |
| 032 | 061, 063 |
| 033 | 062 |

This is a source and plan review. No M2 acceptance procedures, resource measurements, transport fault tests or platform jobs were executed for it.

## Technical assessment

- **M1 seams and transition.** The plan correctly identifies early project assignment, provenance assignment before discovery, retention of invalid declarations for ambiguity, the old report heap and success-only graph gate, the narrow CLI exception boundary, the three-schema runtime registry and the broader packaging glob. The inventory accounts for all 30 executable test functions at the source level (8 unit, 16 integration, 6 acceptance). It identifies the version, graph/exit, source-count identity, cycle, clipping and CLI supersessions. The exact parametrized inventory belongs in WP1 before harness changes. [Transition contract](../architecture/m2-transition.md)
- **Policies and waivers.** The proposed traversal follows the ten completeness domains and four lifecycle domains, source-status overrides, typed opposite endpoints and direct edge semantics. The plan preserves the distinction between origin satisfaction and use-case activation. Its ordered evaluation and hygiene precedence match the contracts, including absent edge targets, matched declarations in hygiene, and exact identity across edits. WP2 can verify configuration independently of collected data once the shared boundary is defined. WP4's independent population and precedence oracles are appropriate. [Rules](../architecture/m2-rules.md) · [Policy semantics](../architecture/m2-policies.md)
- **SCC and diagnostics.** Iterative Kosaraju fits the normalized graph and its incoming indices. Reverse distances from the least ID identify shortest return paths, and choosing the least eligible successor at each step provides the lexicographic tie-break. The approved gating, related-location order, primary location even after clipping, and reference selector are represented. The selection plan distinguishes the inclusive per-item and aggregate budgets, skip versus permanent stop, and pre-selection totals. Reuse the simple oracle and defer production selector optimizations until measurements justify them. [Rules](../architecture/m2-rules.md) · [Report contract](../architecture/m2-report.md)
- **Completion and CI.** The final gates require exact-revision installed artifacts, independent schema and semantic oracles, platform evidence, and separate owner acceptance. The record distinguishes deferred integration macOS jobs from the eventual M2 matrix. Exact bytes must be compared on both macOS Python targets alongside the Linux and Windows results for equivalent input and observed Git state. The remaining CI issue is the mechanics of pinning and accounting for evidence. [Integration record](m2-integration-report.md) · [Plan §§7–9](../planning/m2-implementation-plan.md#7-resource-robustness-and-cross-platform-verification)

## Findings

### M2-PLAN-01 — High — Make a rejected discovery result stop dependent stages

**Evidence.** M1 `engine.collect` marks `discovery_errors` via the callback and can still read and resolve files when `discover` returns a nonempty selection. The plan summarizes discovery as sorted and Git-eligible and calls for phase outcomes, but never names this fall-through or says which outcome controls entry into artifact reads. In M2 the CLI orders discovery before collection and stops dependent stages after invalid prerequisites. A fixture with a forbidden matched path beside an eligible file containing malformed YAML would produce a structural finding if the M1 fall-through were carried forward, changing integrity and file counts. An unreadable selected file could also introduce an operational failure from a stage that should never start. [M1 engine](https://github.com/BenoitBouillard/reqspindle/blob/a10e74c2a9e3afe745d006a7da09238d18cce4f8/src/reqspindle/engine.py#L45) · [CLI](../architecture/m2-cli.md) · [Report matrix](../architecture/m2-report.md)

**Affected requirements.** RSP-REQ-056, 057, 061, 063. RSP-TST-028, 032.

**Correction.** In WP3 distinguish rejected discovery from successful discovery with eligible paths, and reserve collection for the latter. Gate on a mixed-path fixture that asserts retained configuration and Git, invalid exit 1, integrity `not_evaluated`, zero artifact reads and counts, and no policy results or graph. Separately test a rejection or operational read error reached after a confirmed violation during collection so it exercises the approved retention rule.

**Human arbitration required.** No.

### M2-PLAN-02 — High — Specify the stage handoff before parallel implementation

**Evidence.** WP2 and WP3 are described as independent after WP1, but M1 `collect` owns configuration and `Collection` mutates the old report's counters and diagnostics directly. WP3 and WP4 must track facts and exact reliable detections before WP5 integrates reporting. WP1 currently calls for expectation data and a harness, with no producer/consumer seam or ownership for interrupted transitions. M1 `validate_project` also wraps collection in the same `OSError`/`RuntimeError` handler as root authorization, which can mislabel later internal failures as `PROJECT_UNAVAILABLE`. During an SCC pass a nontrivial group may already prove invalidity before witness construction succeeds. A failure at that boundary must preserve established integrity without fabricating a completed diagnostic. [Plan §§2–4](../planning/m2-implementation-plan.md#4-work-packages-and-dependency-order) · [M1 engine](https://github.com/BenoitBouillard/reqspindle/blob/a10e74c2a9e3afe745d006a7da09238d18cce4f8/src/reqspindle/engine.py#L89) · [Report contract](../architecture/m2-report.md)

**Affected requirements.** RSP-REQ-015, 053, 056, 061, 064. RSP-TST-024, 028, 029, 032.

**Correction.** Make WP1 define and exercise a small shared configuration result, stage facts and diagnostic recording interface consumed by WP2–WP5. Keep root authorization's exception scope distinct from later work. Assign ownership for committing completed configuration, provenance, established integrity, individual detections, and full policy tallies with completeness. Specify when a diagnostic enters the reliable tally and how it can still be emitted if later detail work fails. Verify the seam with test doubles before WP4, including a coded unreadable artifact, failure after a group is known but while details are built, and interruption partway through hygiene. Run the exact recovery-envelope cases after WP5 integrates.

**Human arbitration required.** No.

### M2-PLAN-03 — Medium — Exercise representative resource risks before final acceptance

**Evidence.** The dense fixture arithmetic in §7 is correct. The proposed scale measurements come only after installed CLI integration, while M1 `Collection.resolve` keeps authored records and constructs new normalized edge objects plus one incoming object per accepted edge. In-memory JSON staging adds full encoded output, and a production reducer that repeatedly serializes large prefix candidates can add substantial temporary work. The proposed waiver lookup also leaves open how a missing edge is distinguished from a present edge with a non-violating outcome. Repeated linear scans per declaration can multiply large fan-out by the number of unmatched waivers. [Plan §§3–4, 7](../planning/m2-implementation-plan.md#7-resource-robustness-and-cross-platform-verification) · [M1 graph](https://github.com/BenoitBouillard/reqspindle/blob/a10e74c2a9e3afe745d006a7da09238d18cce4f8/src/reqspindle/graph.py#L95)

**Affected requirements.** RSP-REQ-050, 052, 060, 063. RSP-TST-025, 027, 031, 032.

**Correction.** Validate generated fixture dimensions and run a dense collection/SCC smoke measurement in WP3, a high-fan-out fixture with many present and missing declared edges in WP4, and large-SCC reduction and full-output staging measurements in WP5. Use existing sorted edge lists or a single streaming match against declared keys to avoid repeated scans or a second graph index. For reference-selection boundary cases that need exact byte lengths, allow controlled diagnostic inputs and retain separate public fixtures for reachable end-to-end clipping. Confirm dedicated runner capacity and name the OS-specific peak-RSS collector, including process scope and units, before WP7. Keep final measurements on the installed candidate and preserve the approved limits and outcome rules.

**Human arbitration required.** No. Any change to approved limits would need separate approval.

### M2-PLAN-04 — Medium — Prove byte-preserving stdout and recovery on the installed Windows entry point

**Evidence.** The preference for observable, unbuffered writes is sound, but a raw descriptor implementation can inherit Windows CRT text mode and translate LF to CRLF unless binary mode is established. M1 uses `sys.stdout.buffer`. The plan has generic short-write and flush tests and a downstream byte check, but no early gate for the actual Windows writer or for a short write that subsequently completes successfully. A positive short write alone does not establish a transport failure. [Plan §§3, 7](../planning/m2-implementation-plan.md#7-resource-robustness-and-cross-platform-verification) · [M1 CLI](https://github.com/BenoitBouillard/reqspindle/blob/a10e74c2a9e3afe745d006a7da09238d18cce4f8/src/reqspindle/cli.py#L31) · [Report contract](../architecture/m2-report.md)

**Affected requirements.** RSP-REQ-059, 061, 062. RSP-TST-030, 032, 033.

**Correction.** Add a WP5 sink case that completes a sequence of positive short writes exactly once. Keep the existing zero-progress, partial-then-failed and unknown-delivery cases. Require binary, byte-preserving output at the real descriptor boundary, then verify raw redirected and piped stdout on Windows in WP6, including the final LF, Unicode, and observable exit behavior on failed delivery.

**Human arbitration required.** No.

### M2-PLAN-05 — Low — Make historical and candidate CI evidence independently reproducible

**Evidence.** The current M1 workflow runs on push and pull request. It has no workflow-dispatch input for replaying a pinned historical revision. It tests and validates the same checkout using report 0.1. The plan proposes dispatch as a fallback and a successor schema check, but does not assign who adds the replay mechanism, which tree supplies historical tests and fixtures, or what happens to the inherited workflow on implementation pushes. A comparator also needs to account for every expected job and fixture before accepting a byte match from the available subset. [M1 workflow](https://github.com/BenoitBouillard/reqspindle/blob/a10e74c2a9e3afe745d006a7da09238d18cce4f8/.github/workflows/m1.yml) · [Plan §§4, 6–7](../planning/m2-implementation-plan.md#7-resource-robustness-and-cross-platform-verification)

**Affected requirements.** RSP-REQ-013, 058, 059, 062. RSP-TST-019, 030, 033.

**Correction.** In WP1 pin the source, tests and fixture tree for the historical release run independently from the integration replay and candidate runs. In WP6 state how the inherited M1 job is replaced or scoped. If the integration rerun is unavailable, name an executable fallback that checks out the pinned merge and runs its original installed-wheel steps. In WP7 use an expected job and fixture manifest with per-job skip reasons, and fail the evidence gate for missing artifacts until recovered or explicitly arbitrated.

**Human arbitration required.** No for the corrections. Yes for an acceptance-time exception if required evidence remains unavailable.

The high-severity findings are plan corrections within the approved baseline. None requires reopening an approved functional decision.
