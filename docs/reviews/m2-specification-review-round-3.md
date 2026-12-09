# ReqSpindle M2 independent specification review · Round 3

## Executive summary

**READY_AFTER_MINOR_CORRECTIONS.** The third revision resolves the remaining major ambiguities in engineering evaluation, report recovery, diagnostic selection and acceptance oracles. Of the 16 carried findings, 14 are resolved and two are partially resolved with minor residual defects. One new minor finding concerns the report schema's enforcement of operational failure precedence. No blocker or major finding remains, and no new functional arbitration is needed.

## Pinned revisions and scope

| Role | Revision |
|---|---|
| Approved M1 specification | `d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7` |
| Initial M2 draft | `f4f4859277551051ef384b69ba900554ea72e712` |
| Previous specification and sole parent of the reviewed commit | `1ba5aa0d3d647dd0b0e5821166b17ffe41b01840` |
| Previous independent review | `6cc85d44df9efd83507ce0578b61493ecc0f4b54` |
| Reviewed specification, observed at `spec/m2` | `26e33fcdccf94d443372312aa3b6f1a575e548c1` |
| Reviewed content tree | `758b5608ba57e4c86c4502f44cf7710a65f22430` |
| Existing M1 executable source, observed at `work` | `414253e72a55f7d7ba7905ea617222c8b9fe7fa6`, package 0.1.0 |

I read AGENTS.md, the [round-two independent review](m2-specification-review-round-2.md) and the [author's resolution](https://github.com/BenoitBouillard/reqspindle/blob/26e33fcdccf94d443372312aa3b6f1a575e548c1/docs/reviews/m2-specification-review-round-2-resolution.md). I compared the actual Git trees and reviewed the eight-file delta: report, rule and transition contracts, the resolution, three output schemas, and M2 acceptance definitions. Requirements, functional decisions, use cases, the CLI and declarations contract, configuration schemas and historical source contracts do not change in this delta. The findings below assess the exact revision irrespective of the author's proposed dispositions. [Git diff](https://github.com/BenoitBouillard/reqspindle/compare/1ba5aa0d3d647dd0b0e5821166b17ffe41b01840...26e33fcdccf94d443372312aa3b6f1a575e548c1)

## Verification and observed results

I retrieved the pinned revisions and changed blobs through GitHub, materialized the round-three tree in an isolated Git repository and matched its indexed Git tree to the remote commit's tree. The local synthetic HEAD `6ce1b441a65597c0381beec676981d5aaaae4868` provides clean local provenance for the M1 run. The review commit is based on the previous review, so references to changed specification files use the exact specification SHA.

Commands run on Linux, Python 3.12.14 and Git 2.56.1:

```sh
diff -ru --exclude=.git /tmp/rsp/revised /tmp/rsp/r3 > /tmp/rsp/r3-specification.diff
git -C /tmp/rsp/r3 write-tree
git -C /tmp/rsp/r3 status --porcelain
PYTHONPATH=/tmp/rsp/m1-install python -m reqspindle validate --project /tmp/rsp/r3 --format json > /tmp/rsp/m1-on-r3.json
python /workspace/reqspindle/docs/reviews/m2-specification-check-round-3.py /tmp/rsp/r3 /tmp/rsp/1 > /tmp/rsp/r3-results.txt
```

- The unchanged M1 validator exited **0**, report 0.1 `success`, with **16 files, 141 artifacts, zero errors and zero warnings**. The round-one isolated install and its pinned upstream format helpers were reused.
- The independent checker verified **141 distinct IDs**, **349 resolved typed edges**, and a use-case, component and test link for each of the **24 M2 requirements**. All approved M1 records and **16 historical files** matched. **207 relative Markdown file or directory targets** resolved. That link probe excludes anchors and external links.
- All **seven schemas** parsed and passed Draft 2020-12 meta-schema validation. All **64 references** resolved offline. The updated checker ran **90 schema instance probes**. It confirms the corrected schema behavior and explicitly records where semantic checks remain required. These include dynamic counter arithmetic, duplicate waiver keys with different rationales, and actual witness edges and closure.
- The checker reran the old anomalies for complete report status versus severity, settings, catalogue inventories, truncated cycle payloads, and recovery. It also checked typed cycle locations and edges, exact recovery diagnostic shape, established provenance, global-only hygiene and built-in versus explicit context bypass. The schema rejects the old positive-error success, warning-only complete invalidity, typed cycle mismatches and wrongly configurable SCC metadata. It still admits the two localized schema cases described below.
- The dense acyclic input size model reproduces **2,002,225 edges**, **41 files**, **90,963,834 bytes** total and a **4,493,828-byte** maximum file. The count-cap removal remains effective in the specification. The serialization probes cover one byte below, exactly at and one byte above both new byte budgets. These are fixture measurements without M2 execution.
- A separate M1 probe copied the existing ApiScale multi-source config into an isolated directory and invoked the same installed M1 CLI. It exited **1** with `SOURCE_COUNT_UNSUPPORTED`, empty sources and project `ApiScale reference example`. The exact probe commands and consequence are in RV-001.

## Disposition of all carried findings

| Finding | Disposition | Round-three assessment |
|---|---|---|
| M2-RV-001 M1 transition | PARTIALLY_RESOLVED · Minor | Adds TST-005/010/016 successors, corrects the attribution of M1 cycle behavior and identifies the historic executable assertions. The transition still needs to record the changed project-name retention for a rejected config, reproduced below. |
| M2-RV-002 State and recovery | RESOLVED | Distinguishes discovery rejection, artifact parse/structure violations and later limits or reads. One fixed recovery diagnostic and one attempt are specified, with no second envelope after committed bytes. The checker verifies normal, early and late failure shapes. |
| M2-RV-003 Resource and selection contract | RESOLVED | Full-or-absent rationale and witness, mandatory oversized-item skipping, longest fitting prefixes without refill, and the representable cumulative overflow stop are defined. Golden byte arithmetic below confirms the observable distinction. |
| M2-RV-004 Typed cycle output | PARTIALLY_RESOLVED · Minor | Cycle IDs are requirement-typed and full-detail witness and list minima are constrained. A cycle with a null primary location still passes schema despite the normative requirement. Dynamic SCC, location and count joins remain semantic checks by design. |
| M2-RV-005 Waiver declaration and persistence | RESOLVED | Shared declaration semantics, exact typed edges, duplicate keys independent of rationale, recurrence and Git review are preserved. Schema/semantic boundary unchanged. |
| M2-RV-006 State and error reconciliation | RESOLVED | The schema rejects positive per-policy error subtotal on success and requires a positive subtotal on complete invalidity. Complete failure requires the exact recovery diagnostic and one exported row. The semantic oracle supplies the dynamic `summary.errors = E + 1` assertion and rejects an excess of two. |
| M2-RV-007 Git independence | RESOLVED | The CLI and policy contracts are unchanged. The policies schema still excludes sources and preserves success versus failure nullability. TST-021 now checks metadata opens and process execution. |
| M2-RV-008 SCC restitution | RESOLVED | One detected diagnostic per SCC, primary least ID, canonical member/edge/location arrays, closed witness and exact clipped prefixes are explicit. TST-024's exhaustive expectation now applies only within budgets. Locator schema enforcement is tracked under RV-004. |
| M2-RV-009 Acceptance oracles | RESOLVED | TST-024/026/028/029/030/031/032/033 distinguish full versus clipped, invalid versus nonexistent IDs, engineering interruption versus restitution failure, and semantic versus structural negatives. TST-031 specifies exact no-refill output and budget boundaries. The additional minor cases below deserve companion assertions. |
| M2-RV-010 Minimal project | RESOLVED | TST-019 retains standalone zero-warning and requirement-only lifecycle-warning cases under both input versions. |
| M2-RV-011 Consumer comparison | RESOLVED | Version-aware graph use and the inconclusive meaning of a missing diagnostic from clipped or incomplete output are preserved. |
| M2-RV-012 Canonical ordering | RESOLVED | Rule/code/status and SCC orders, identity tuple ordering, Unicode and complete diagnostic order before clipping remain explicit. |
| M2-RV-013 Discovery inventory | RESOLVED | Exactly 27 inherited checks, one SCC invariant and 15 policies. The checker confirms the normative and schema code sets match and excludes operational and retired codes. |
| M2-RV-014 Component ownership | RESOLVED | Shared resolution, source/config ownership and reporting handoff remain documented in CMP-001–004 and IFC-001. |
| M2-RV-015 Progressive adoption | RESOLVED | The existing example and its nonblocking/contextual workflow are unchanged. |
| M2-RV-016 Discovery metadata | RESOLVED | Catalogue capabilities, units and ordered default rows are constrained per code. Both settings schemas reject wrong built-in severity and incorrect bypass. The policies schema rejects a status-origin hygiene row. |

## Functional decision coverage

The functional register is byte-identical to round two. Coverage reflects agreement among the recorded choices, normative contracts and machine-facing gates. **18 fully represented, 3 partially represented, 0 incorrectly represented.**

| Decision | Coverage | Basis |
|---|---|---|
| M2-D01 adaptable process and mandatory invariants | Full | Rules and Policies preserve fixed integrity and optional strictness. TST-019 and 022–024. |
| M2-D02 nonblocking defaults | Full | Discovery now constrains exact catalogue defaults. All policies remain warning or off. TST-019/020. |
| M2-D03 global and lifecycle severity | Full | Status-over-global-over-default, valid status population and hygiene's global-only setting agree. TST-021–023/029. |
| M2-D04 context and explicit override | Full | Intrinsic applicability precedes off and contextual gating. Explicit non-off bypass is schema-consistent. TST-021/022. |
| M2-D05 non-obsolete endpoints | Full | Completeness eligibility and separate lifecycle outcomes remain consistent. TST-022/023. |
| M2-D06 exact justified Git-versioned waivers | Full | Shared typed declarations, rationale and Git review preserved. TST-025–027. |
| M2-D07 individual issues and aggregates | Partial | Exact result population and counters are in place. The cycle primary locator output remains underconstrained. RV-004. |
| M2-D08 rules, policies and validate | Full | Three command contracts remain distinct. TST-020/021/028/030. |
| M2-D09 compliance independent of severity | Full | Non-compliant info/warning can succeed, waived errors alone remain nonblocking. TST-028/029. |
| M2-D10 graph despite blocking policies | Full | Normal complete policy-only invalidity retains the full validated graph. TST-028. |
| M2-D11 backward-compatible inputs | Full | Config 0.1 remains supported, no hidden count cap added. Prior M1-valid dense DAG is within the specified input bounds. TST-019/030/032. |
| M2-D12 unchanged artifact schema | Full | Artifact schema 0.1 is byte-identical. TST-030. |
| M2-D13 one new invariant and fifteen policies | Full | Exact rule set, units and capability flags verified. TST-020/024. |
| M2-D14 stable waiver identity | Full | IDs remain stable across path and content changes, and clipped rationale is recoverable from the declaration. TST-025/029. |
| M2-D15 one diagnostic detected per cyclic SCC | Full | Detection is independent of budget. Prefixes and omission counts are explicit. TST-024/031. |
| M2-D16 evaluation precedence | Full | Applicability, severity, context, condition and waiver precede hygiene correctly. TST-021–023/025–027. |
| M2-D17 truncation independent of outcome | Full | Normal clipping leaves outcome and counters unchanged. TST-031. |
| M2-D18 explicit M1 supersession | Partial | One changed rejected-config metadata behavior remains unmapped. RV-001. |
| M2-D19 engineering evaluation distinct from restitution | Partial | The normative recovery behavior is coherent, but a schema-valid invalid envelope can carry an exported operational error. RV-017. |
| M2-D20 preserve input limits, bound restitution | Full | Chosen limits, deterministic no-refill, exact-size accounting and unrepresentable-item handling agree. TST-024/031/032. |
| M2-D21 Git-independent policies | Full | Confined config-only operation, no Git access or provenance, no artifact dependency. TST-021/026/030. |

## Targeted contract checks

### No-refill reduction and deterministic selection

The procedure is single-valued. It starts with the complete item, removes rationale and then witness only when required, and tries canonical prefixes in the given detail-list order. If even an empty prefix cannot fit, that list stays empty and the procedure advances. Reducing the member list simultaneously clamps its locations. A retained witness is the complete path, while a clipped witness is null. A deterministic producer may count encoded bytes without keeping a second serialized copy. Maximum export count and both byte budgets are inclusive. Accumulated bytes include the array brackets and separators. An unrepresentable item is skipped. A representable item that would cross the cumulative cap stops selection, even if a later record could fit.

The checker builds a 350-member cycle fixture in which both related locations and member locations overflow independently. After dropping the witness and emptying related locations, the expected no-refill result retains **73 of 350 member locations**, the full member and relationship lists, and zero related locations while retaining their exact pre-clip count. The golden item is **65,343 bytes**. Adding the next location yields **65,825 bytes**. An independent array fixture confirms a representable follower would cross the array budget by one byte while an even smaller later item would still fit. These are direct serialization and expected-output calculations. The checker does not run or implement an M2 reducer.

### Single-diagnostic recovery

After failed normal restitution and before any bytes are committed, the contract permits one recovery attempt. For a complete blocking run with one detected policy error, the recovered report retains the complete policy results and non_compliant status, drops the graph, sets process exit to 2, and exports one fixed `INTERNAL_FAILURE` diagnostic with null locators. Total errors and detected are 2, exported and omitted are 1 each, and diagnostics_complete is false. For a prior zero-issue complete run, the same procedure yields detected/exported 1, omitted 0 and diagnostics_complete true. Recoverable restitution for incomplete evaluation keeps established facts without policy results. The schema accepts these examples and rejects extra diagnostics in the complete failure case, a wrong recovery message, a non-null locator and a retained graph. The one-attempt rule, partial transport behavior and exact count reconciliation require process and semantic acceptance tests. The schema cannot determine whether transport committed bytes.

### Acceptance and regression boundary

The 15 M2 acceptance artifacts remain draft and all links resolve. Important additions include exact structure and ordering checks, a known full SCC and retained-prefix oracle, previously rejected incompatibilities separated from accepted absent/foreign IDs, injected late recovery in both compliant and blocking runs, and numeric byte boundary scenarios. The independent evidence verifies report shapes and fixture arithmetic only. M1-specific old report bytes, graph/exit assumptions and the former diagnostic marker remain version-scoped. The future implementation must run the mapped old/new tests, no-Git policy inspection checks, cross-platform canonicalization and resource measurements.

## Remaining corrections

### M2-RV-001 · Minor residual · Explicitly map rejected-config identity retention

**Affected** — M2 transition table's config and report rows, M2 report “Validation report 0.2”, M1 report 0.1 project identity, TST-016/021/030. **Decision** — D18.

M2 requires project, settings and waivers to be null together until full config validation and resolution. M1 can expose the logical project name from a schema-valid config before rejecting the number of sources. This is an observable consumer migration detail beyond the version change. The transition maps command, exit, graph and diagnostics changes, but does not name this nullability difference.

Observed commands and result:

```sh
probe_dir=$(mktemp -d /tmp/rsp/m1-config-probe.XXXXXX)
cp /tmp/rsp/r3/examples/apiscale/reqspindle.yaml "$probe_dir/"
PYTHONPATH=/tmp/rsp/m1-install python -m reqspindle validate --project "$probe_dir" --format json > /tmp/rsp/m1-config-probe.json
```

Exit 1, project `ApiScale reference example`, `SOURCE_COUNT_UNSUPPORTED`, sources empty. Record the M2 transition to null project on this class of invalid config and add the observation to TST-030 alongside historical M1. **Human arbitration** — No. The current M2 retention rule supplies the target behavior.

### M2-RV-004 · Minor residual · Exported SCC diagnostics still permit a null primary locator

**Affected** — report-0.2 schema `$defs.diagnostic` cycle conditions, M2 report “Diagnostic identity and detail”, M2 rules “Decomposition invariant”, TST-024/030. **Decisions** — D07, D15.

The contract requires the primary location of the least member, retained even if the member arrays are clipped. The schema rejects a non-requirement primary artifact ID but accepts `location: null` for the same complete SCC. The checker changes only this field and reproduces acceptance. A consumer using the primary location for navigation can lose the locator despite the item claiming complete details.

Require a non-null complete logical location for exported cycle diagnostics, including clipped ones. Equality with the least member's actual locator remains semantic. Add full and clipped null-locator negatives to TST-030 plus the producer-side positive join. **Human arbitration** — No.

### M2-RV-017 · Minor · Report schema permits operational errors under invalid status

**Affected** — report-0.2 schema root status/diagnostic conditions, M2 report “Validation report 0.2” and “Counters and populations”, TST-028/030. **Decisions** — D09, D19.

The schema requires at least one operational diagnostic on failure. It does not impose the converse. An incomplete report with `status: invalid`, `integrity: not_evaluated`, null graph and results, one error counted, and `INTERNAL_FAILURE` as its sole diagnostic validates. Its tested arithmetic is internally consistent, but operational failure must take precedence over invalid data. A consumer could accept a contradictory exit/status despite recognizing the operational code.

For validation report 0.2, forbid exported operational codes when status is success or invalid. Add the checker mutation to TST-030 and retain TST-028's positive failure case after established invalidity. **Human arbitration** — No.

## Residual risks and limitations

Only the pinned M1 implementation and static verification tools were executed. M2 acceptance cases, producer implementation, actual peak RSS, execution time, output transport fault behavior and cross-platform behavior remain unverified. The intentionally uncapped complete graph and essential arrays can still dominate memory and report sizes. During implementation acceptance, measure the dense DAG, long chains, large and numerous SCCs, and large waiver rationales. Exercise recovery before and after byte commitment, including recovery failure. Verify canonical bytes across supported hosts only where normalized paths and observed Git state are equivalent. Consumers still need the documented semantic checks and must treat absent issues in incomplete or clipped results as unknown.

## Final recommendation

**READY_AFTER_MINOR_CORRECTIONS.** Record the one missing M1 transition detail and tighten the two expressible schema constraints. The 21 decisions, core contracts and acceptance oracles otherwise provide a coherent basis for human approval. No new functional arbitration is required.
