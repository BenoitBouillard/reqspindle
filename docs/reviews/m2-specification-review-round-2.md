# ReqSpindle M2 independent specification review · Round 2

## Executive summary

**NOT_READY_FOR_APPROVAL.** The revision fixes the Git-dependent policy-inspection workflow, removes the additional input count ceilings, and separates completed engineering evaluation from diagnostic restitution. The revised schemas reject many of the first review’s counterexamples. Seven original findings still need specification work, chiefly around recovery after restitution failure, diagnostic reduction and the machine-readable interpretation of status and counters. Eight original findings are resolved. No original finding is left wholly unaddressed. One new minor finding concerns discovery metadata.

| Original findings resolved | Partially resolved | Unresolved | Accepted limitation |
|---:|---:|---:|---:|
| 8 | 7 | 0 | 0 |

| Functional decisions fully represented | Partially represented | Incorrectly represented |
|---:|---:|---:|
| 14 | 7 | 0 |

## Reviewed revisions and actual changes

| Role | Revision |
|---|---|
| Approved M1 specification | `d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7` |
| Initial M2 draft | `f4f4859277551051ef384b69ba900554ea72e712` |
| First independent review | `1c1119e42c90ad2cd6e1c3a5ba10d3dcb65e775e` |
| Revised M2 draft, observed at `spec/m2` | `1ba5aa0d3d647dd0b0e5821166b17ffe41b01840` |
| Revised content tree | `f9a9262249774c531937ad2dce59f4465f12d27f` |
| M1 executable source, observed at `work` | `414253e72a55f7d7ba7905ea617222c8b9fe7fa6`, package 0.1.0 |

The revised commit's sole parent is the initial draft. I read [the original review](m2-specification-review.md), the [revised resolution](https://github.com/BenoitBouillard/reqspindle/blob/1ba5aa0d3d647dd0b0e5821166b17ffe41b01840/docs/reviews/m2-specification-review-resolution.md), and the actual diff against the initial draft under AGENTS.md. GitHub's compare result lists 15 changed files. The two additions are the transition and resolution documents. Changes to the eight requirements, use-case, component, planning and architecture files make D18–D21 explicit and refine responsibilities and workflows. Five M2 requirement descriptions change (015, 045, 060, 061, 063) without changing their IDs, lifecycle statuses or traceability. The four schema changes add population, endpoint and report-state constraints. All fifteen M2 acceptance definitions add assertions. [Initial-to-revised Git diff](https://github.com/BenoitBouillard/reqspindle/compare/f4f4859277551051ef384b69ba900554ea72e712...1ba5aa0d3d647dd0b0e5821166b17ffe41b01840)

## Verification methodology and observations

The GitHub connector read the exact commit, parent, tree and per-file blob IDs. I materialized the revised content in an isolated Git repository and matched its indexed tree to the revision. The isolated commit provides a clean synthetic HEAD for the M1 provenance check. Its SHA is `3287b92ead81e18f885fea99724eb13960190b9d`. The round-two review branch retains the first review commit as its parent, so the two round-two files reference the revised specification by pinned SHA.

Commands run against the materialized trees on Linux x86-64, Python 3.12.14 and Git 2.56.1:

```sh
diff -ru --exclude=.git /tmp/rsp/0 /tmp/rsp/revised > /tmp/rsp/r2-specification.diff
git -C /tmp/rsp/revised write-tree
git -C /tmp/rsp/revised status --porcelain
PYTHONPATH=/tmp/rsp/m1-install python -m reqspindle validate --project /tmp/rsp/revised --format json >/tmp/rsp/m1-on-revised.json
python /workspace/reqspindle/docs/reviews/m2-specification-check-round-2.py /tmp/rsp/revised /tmp/rsp/1
```

- The Git tree matched `f9a9262249774c531937ad2dce59f4465f12d27f` and the isolated checkout was clean. The M1 validator exited **0**, report 0.1 `success`, with 16 files, 141 artifacts, zero errors, zero warnings and no diagnostics. This reused the first-round isolated install of the pinned implementation and the upstream RFC format dependencies documented in that review.
- The independent checker found **141 globally unique IDs**, **349 resolved typed edges** and **44 IDs added since M1**. Each of the 24 draft M2 requirements has a use-case, component and test link. Against M1, the changed records are the three draft M2 requirements 013–015, four draft components, IFC-001 and UC-011. The approved M1 requirement records and 16 historical files are byte-preserved. **207 relative Markdown link targets** resolved. That link probe checks paths, not anchors or external hyperlinks.
- All **seven** schemas parsed and passed Draft 2020-12 meta-schema checks. All **69** references resolved offline through a registry. The round-two checker ran **60 schema instance probes**. It asserts rejection for corrected cases and explicitly records where schema acceptance persists. The supplemental semantic checks are fixture assertions for counts, wrapped policy states, selected identity/graph conditions and witness consistency. The script is a review artifact, not a normative semantic validator.
- The rerun rejected wrong waiver edge kinds, success with null graph or unevaluated compliance, invalid complete report with zero errors, incomplete output retaining policy results/graph, repeated policy result rows, recursive hygiene, empty rules success, and policies success with null waivers or a sources field. Rationale-different duplicate declarations, cross-field count corruption and malformed cycle output still need semantic checks. New state and catalogue metadata counterexamples are listed below.
- Independent serialization checks produced a 2,002,225-edge acyclic input size model, and measured the exact 65,536-byte individual and 16,777,216-byte array boundaries and one byte over, including multibyte UTF-8. These checks do not execute M2 selection or estimate the process memory envelope.

## Disposition of original findings

Identifiers below retain the original review numbering. Remaining severity reflects the revised draft. Resolved findings require ordinary future acceptance execution.

| Finding | Disposition | Remaining severity | Evidence and correction |
|---|---|---|---|
| M2-RV-001 M1 supersession | PARTIALLY_RESOLVED | Minor | The transition maps the central breaking behaviors and preserves historical assets. Its duplicate-location row still does not name TST-005, and version-specific M1 executable assertions are left to a later inventory. The mapping corrections are detailed in D18. |
| M2-RV-002 Report-state contract | PARTIALLY_RESOLVED | Major | Report 0.2 fixes the original gross root contradictions. The state table still leaves discovery failures such as NO_ARTIFACTS and PATH_UNSAFE without a precise integrity assignment. “Minimal failure document” does not bind recovery after the failure of diagnostic selection. See D19. |
| M2-RV-003 Resource envelope | PARTIALLY_RESOLVED | Major | Unapproved input count caps are gone. The approved count and byte caps are present. The reduction and fallback clauses still admit divergent exports, including when two detail lists each exceed the budget alone. See D20. |
| M2-RV-004 Typed output shapes | PARTIALLY_RESOLVED | Minor | Rule-specific policy/waiver shape and severity constraints close the key original loopholes. A cycle marked complete can still validate with a null witness and empty details arrays. Require expressible completeness conditions and typed cycle member/edge IDs, and apply the documented semantic joins. |
| M2-RV-005 Waiver declaration and persistence | RESOLVED | — | Both commands use the same typed declaration/duplicate rules. Incompatible IDs are invalid independent of membership. Missing target maps to relationship_missing, recurrence and Git review duties are explicit. Duplicate identity across different rationales is a documented semantic check. |
| M2-RV-006 Populations and counters | PARTIALLY_RESOLVED | Major | Schema finite populations and applicable status rows are complete and unique. Counter arithmetic is defined. The schema accepts a complete invalid report with only policy warnings, and a failure report whose detected errors are fully accounted for by blocking policy results. The first is straightforward to constrain structurally and the second needs a precise aggregate/recovery invariant. See D19. |
| M2-RV-007 Git dependency and discovery failures | RESOLVED | — | D21 explicitly removes all Git dependencies from policies. CLI, report, UC-013/014, REQ-045, TST-021 and schema agree. Success/failure nullability and allowed codes are stated. |
| M2-RV-008 SCC restitution and canonical order | PARTIALLY_RESOLVED | Minor | Primary least ID, member-location ordering, witness tie-break and detected versus exported group semantics are defined. Tie the cycle detail fields and completeness rules to one exact restitution procedure and scope the old exhaustive TST-024 oracle. |
| M2-RV-009 Acceptance oracles | PARTIALLY_RESOLVED | Major | The catalogue now covers all principal boundaries in scenario form, including >1,000 errors and exact byte limits. Several old and new expectations conflict or leave the output oracle implicit. See acceptance review. |
| M2-RV-010 Minimal-project lifecycle expectation | RESOLVED | — | TST-019 distinguishes a standalone requirement from requirement-only lifecycle warnings in 0.1 and 0.2. |
| M2-RV-011 Consumer comparison | RESOLVED | — | UC-011/015/016 and the report now distinguish missing graphs, clipped comparisons and recurring waivers. |
| M2-RV-012 Canonical ordering | RESOLVED | — | Status order, null ordering, identity tuples, Unicode, complete-details tie-break and cycle location order are explicit. Residual reduction uncertainty falls under RV-003/008. |
| M2-RV-013 Exact discovery inventory | RESOLVED | — | The normative 27 + 1 + 15 inventory matches the schema and excludes operational codes and DIAGNOSTIC_LIMIT. Exact count and presence are schema constrained and TST-020 asserts the set. |
| M2-RV-014 Component ownership | RESOLVED | — | CMP-001–004 and IFC-001 now assign config dispatch, shared definitions and evaluation facts, canonical output and restitution. |
| M2-RV-015 Progressive adoption example | RESOLVED | — | The policy contract shows requirements-only adoption, contextual activation, strict overrides and justified exceptions. |

## Functional decision coverage

Full means the recorded choice has a coherent normative representation. Partial means an inconsistency or gap materially affects how the choice is represented or verified. Requirements and tests use the prefixes `RSP-REQ-` and `RSP-TST-`.

| Decision | Req. | Contract | Tests | Round-two assessment |
|---|---|---|---|---|
| M2-D01 adaptable process, mandatory invariants | 013,015,046–049 | Rules, Policies, ADR-006 | 019,021–024 | Full. Fixed integrity, contextual guidance and explicit opt-in coexist. |
| M2-D02 nonblocking defaults | 014,047–049,052,056 | Rules defaults, Report | 019,022,023,027,028 | Full. All configurable defaults are warning or off. |
| M2-D03 global/per-status severity | 014,045–047,064 | Policies, Report populations | 021–023,029 | Partial. Resolution and applicable-status rows are clear. Discovery schema permits a status origin for global-only hygiene. RV-016. |
| M2-D04 context and explicit override | 047,048 | Rules, Policies evaluation | 021,022 | Full. Intrinsic exclusion and off retain precedence. |
| M2-D05 non-obsolete endpoints | 048,049 | Rules completeness/lifecycle | 022,023,029 | Full. Mixed live and obsolete endpoints have distinct, compatible effects. |
| M2-D06 exact justified Git-versioned waivers | 050–052,064 | Policies declarations, ADR-007, config 0.2 | 025–027,029 | Full. Typed declarations, recurrence and Git review are explicit. |
| M2-D07 individual issues and aggregate counters | 053,054,059–061,064 | Report, output schemas | 025,029–032 | Partial. Major shapes and arithmetic are specified, with recovery and completeness checks still open. RV-002/004/006. |
| M2-D08 rules, policies, validate | 044,045,056,059 | CLI, Report discovery | 020,021,028,030 | Full. Each command has a coherent precondition and exit contract. |
| M2-D09 compliance independent of severity | 055,056 | Report classification, ADR-006 | 028 | Full. Noncompliant warning/info runs may exit 0. |
| M2-D10 graph despite blocking policies | 057,061 | Report matrix, ADR-006, Transition | 024,028,032 | Full. Complete policy-only invalid reports retain an integrity-valid graph. |
| M2-D11 backward-compatible inputs only | 058,059,063 | CLI, Policies, Report budgets, Transition | 019,030,032 | Full. Prior extra input caps are gone and no input migration is required. New integrity checks may change validation outcomes. |
| M2-D12 unchanged artifact schema | 058 | Artifact schema 0.1, CLI | 019,030 | Full. Byte identity verified. |
| M2-D13 one new invariant and fifteen policies | 015,044,048,049,052 | Rules, ADR-006 | 020,022–024,027 | Full. Exact code population is verified. |
| M2-D14 stable waiver identity | 050–052,054 | Policies, Report typed identities | 025–027,029 | Full. Identity excludes severity, message, rationale and path. |
| M2-D15 one diagnostic detected per cyclic SCC | 015,057,060 | Rules decomposition, Report restitution | 024,031,032 | Partial. Detection is coherent; the complete-detail schema and large-SCC acceptance oracle still disagree. RV-004/008/009. |
| M2-D16 evaluation precedence | 014,047,050,052 | Policies evaluation, Rules | 021–023,025–027 | Full. Override/disable/applicability and exact waiver matching are ordered. |
| M2-D17 truncation independent of outcome | 053,056,060,061 | Report counters/budgets, ADR-008 | 028,031–033 | Partial. Outcome-before-selection holds. Exact restitution and failure fallback are underspecified. RV-002/003. |
| M2-D18 explicit M1 supersession | 015,056–061,063 | Transition, ADR-005/006/008 | 024,028,030–032 | Partial. Exact historical acceptance mapping needs a localized correction. RV-001. |
| M2-D19 engineering evaluation complete independently of restitution | 053,056,057,061 | Report state and schema | 028–032 | Partial. Main states work; early classification, post-evaluation recovery and severity consistency need closure. RV-002/006. |
| M2-D20 preserve M1 input and bound restitution | 015,058,060,063 | Report resources, Transition, config schema | 024,031–033 | Partial. Approved values and input compatibility are preserved. Reduction and fallback are underspecified. RV-003/008/009. |
| M2-D21 Git-independent policy inspection | 045,046,059,063,064 | CLI, Policy declarations, policies schema | 021,026,030,033 | Full. Git-free authorized configuration access, no sources field and common validation semantics. |

## D18 · M1 transition and regression boundary

The transition correctly makes the cutover conditional on human approval. It preserves REQ-002/004/005/011/012/041/043, the one authorized Git root and source rules for validate, typed edge precedence/cardinality, provenance, read-only and offline behavior, and canonical serialization. It introduces no legacy runtime option or new artifact relationship. TST-009/013/015 have identified successors for changed assertion families. A pinned M1 executable remains the way to consume report 0.1. No historical source record or case needs to be edited.

**Remaining correction (RV-001, Minor).** The REQ-006 row points forward to TST-031/032 without identifying historical TST-005, the explicit all-duplicate-locations oracle. TST-031 adds duplicate locations as a stimulus but never asserts which declaration remains primary, equality of repeated logical locations, exact pre-clip related count, and preservation of the historical behavior under budget. Add that exact mapping, include TST-010 → TST-033 for the portion tied to old report bytes, and name TST-016 → TST-021/030 for the config version/support split. The REQ-007/ADR-005 row should attribute the positive cycle acceptance to M1 TST-013 and ADR-002's deferral of cycle checking. REQ-007 itself specifies edge validity rather than a guarantee that decomposition cycles are accepted. Clarification requires no new functional choice.

The existing M1 executable tests are on the implementation revision. `tests/conftest.py::payload` validates against the bundled M1 report and assumes `graph is None` exactly when exit is nonzero. `tests/integration/test_local_input.py::test_overflow_preserves_diagnostic_order` asserts the 999-entry prefix plus DIAGNOSTIC_LIMIT and emitted summary behavior. Keep the M1 checks version-scoped, use a report 0.2-aware harness for M2, and migrate a fixture's report assertions only where the boundary changed. The new harness must distinguish policy-only invalidity, early integrity rejection and failure after valid integrity. Reuse the valid graph reverse-edge, file/provenance, confinement, format, encoding and structural edge/ID assertions. Preserve old report bytes and old caps in historical fixtures. TST-033 should assert inherited canonical output as well as M2-specific ordering, with observed rather than assumed equality of Git state across hosts.

## D19 · Engineering evaluation and failure semantics

The intended matrix below combines the normative table, per-stage metadata retention and the separate diagnostic budget rules. `C` means valid configuration identity, settings and declared waivers are retained together. `G` means successful Git provenance is retained. Before those observations the respective fields are null or, for sources, empty. Full policy rows are exported only on completed engineering evaluation.

| Case | Status / exit | Integrity | Evaluation complete | Compliance | Graph / policy results | Established metadata |
|---|---|---|---|---|---|---|
| No unwaived or waived violation | success / 0 | valid | yes | compliant | full / 15 | C+G |
| Info/warning unwaived, with or without waived issues | success / 0 | valid | yes | non_compliant | full / 15 | C+G |
| Waived issues only, including waived errors | success / 0 | valid | yes | compliant_with_waivers | full / 15 | C+G |
| Unwaived error, including mixed with waived issues | invalid / 1 | valid | yes | non_compliant | full / 15 | C+G |
| Invalid configuration or config input limit | invalid / 1 | not_evaluated | no | not_evaluated | null / null | neither |
| Collection input limit prevents integrity phase | invalid / 1 | not_evaluated | no | not_evaluated | null / null | C+G |
| Confirmed structural violation | invalid / 1 | invalid | no | not_evaluated | null / null | C+G where established |
| Detected SCC | invalid / 1 | invalid | no | not_evaluated | null / null | C+G |
| Recoverable failure before integrity established | failure / 2 | not_evaluated | no | not_evaluated | null / null | C/G where established |
| Recoverable failure after confirmed integrity violation | failure / 2 | invalid | no | not_evaluated | null / null | C+G where established |
| Recoverable failure after valid integrity, including interrupted policy/hygiene | failure / 2 | valid | no | not_evaluated | null / null | C+G |
| Recoverable restitution failure after complete evaluation | failure / 2 | valid | yes | derived from full evaluation | null / 15 | C+G |
| Truncated diagnostic selection | base status and exit | base | base | base | base | base |
| Truncated details in selected item | base status and exit | base | base | base | base | base |
| Unavailable transport or catastrophic termination | no valid envelope guaranteed | unavailable as output | unavailable | unavailable | unavailable | unavailable |

`diagnostics_complete` expresses whether all detected individual diagnostics were exported. Each exported `details_complete` separately expresses whether its explanatory payload was reduced. A clipped cycle can therefore yield `evaluation_complete=false`, `diagnostics_complete=true` and `details_complete=false`. A completed policy run can have its blocking diagnostic omitted and still report invalid, non_compliant, a complete graph and exact detected counts. The checker exercises both shapes. Counters describe reliable observations on early exit. For any delivered report, the detected total is the sum of errors, warnings, infos and waived and equals exported plus omitted. The exported count is the actual array length. The schema rejects inconsistent completeness flags against the declared omitted value. Array length and sums across arbitrary values remain semantic constraints.

**Early classification and recovery (RV-002, Major).** The normative matrix has rows for invalid configuration or collection limits and for confirmed structural/SCC violations. It lacks an explicit state for NO_ARTIFACTS or PATH_UNSAFE during discovery. Neither establishes a malformed engineering graph, but neither fits the literal “collection limit” clause. The catalogue classifies both as mandatory integrity checks for discovery only. Amend the table to distinguish pre-integrity discovery rejection, file parse/structure violations, and limits encountered after an invariant has already been established. Pin examples for a path rejected before opening, no eligible files, malformed artifact YAML, and a later fatal read/limit with a prior structural violation. Define a recoverable restitution path that specifies which diagnostics the fallback may omit after selection/serialization fails, the operational code retained, and how counters incorporate that recovery diagnostic without losing established results. For example, with 1,000 previously selected policy errors, a bounded failure envelope cannot just append INTERNAL_FAILURE. Test recovery both from a previously successful policy run and from a blocking run, then inject failure while forming or writing the recovery envelope. No output promise is possible once transport is unavailable. These are normative clarifications within D19.

**Severity reconciliation (RV-006, Major).** The schema accepts a complete invalid envelope reporting one summary error with zero per-policy errors and one warning violation. The report contract requires an unwaived policy error. Conversely, success can accept a non_compliant result containing a policy error if the summary falsely claims zero errors. A failure envelope may even contain only a detected policy error and no operational diagnostic when checked against the schema alone. For complete normal rows, use schema conditions with `contains` or `items` to require a positive per-policy error subtotal on invalid and forbid it on success. Specify the semantic invariant that complete failure adds a reliably detected operational error beyond policy subtotals, and how detected versus exported code presence can prove it. Define provenance/config retention on all cases where integrity was reached even if evaluation is incomplete. Add negative TST-028/029/030 mutations whose count arithmetic alone would pass and a failure fixture that intentionally retains the aggregate of a formerly blocking run. No functional arbitration is needed.

## D20 · Input compatibility and restitution

No former artifact, relationship or waiver count ceiling remains in the reviewed contracts or schemas. Configuration waivers have no maxItems cap. The inherited 5 MiB file limit, 10,000 selected-file limit, 100 MiB total and depth 50 remain. The original size model, 2,830 requirements in two sets of 1,415 and every source deriving from every target, still produces **2,002,225** edges in **41** bundles, **90,963,834** bytes total, largest **4,493,828** bytes. It is acyclic and has no repeated edge tuple. The revised contract supplies no reason to reject it solely for the edge count. The checker encodes and sizes the input bundles, which does not establish that M1 or M2 can process them on a given host.

The 1,000-item, 65,536-byte individual and 16,777,216-byte array caps are ordered, inclusive and count canonical compact UTF-8 bytes. The array size is two brackets plus item sizes and one comma for every item after the first. The document LF is outside the budget. The checker reached both byte boundaries exactly and tested one byte over. Computing full evaluation before selection preserves outcome and aggregates when blocking diagnostics are omitted. A global report cap would conflict with the choice to preserve the complete graph, waivers and settings. The owner explicitly chose the narrower diagnostics envelope. Runtime peak memory and output size can therefore still exceed the per-diagnostic/array budgets by a large margin.

**Reduction order and rationale (RV-003, Major).** The report says to remove rationale, omit the full witness, then shorten related_locations, member_locations, relationships and members “to largest fitting canonical prefixes.” Consider a dense SCC where both related_locations and relationships individually exceed 64 KiB. No related-location prefix, including empty, can bring the diagnostic under budget while the relationship list remains full. The draft does not state whether to empty that list permanently and continue, reserve byte space across fields, or refill it after later reductions. These choices yield different fully conforming-looking payloads and byte counts. The identity paragraph permits a rationale prefix, while the ordered restitution paragraph directs removal of rationale. Specify one procedure including when clipping begins, no-fit steps, whether earlier arrays are refilled, and whether rationale is full-or-absent. An implementable one-pass interpretation checks the full object first, removes the rationale and witness only while oversized, empties a still-unfittable current list and continues, and stops at the first fitting maximal prefix without refill, enforcing the member-location prefix relation on any later member reduction. Other deterministic procedures could satisfy D20. Document the selected procedure and its visibility tradeoffs, including a test with two oversized lists and a large waiver rationale that remains recoverable through the declaration.

**Oversized core and selection (RV-003, Major).** The draft permits skipping an essential-only oversized item, but says oversized items “may” be skipped before count/array overflow. An admissible authored canonical ID can exceed 64 KiB, and policy identity can repeat that string in the serialized item. With such an oversized blocking error followed by a small warning that fits, the draft should require a single observable result for the subsequent warning and counts. Specify filter-before-prefix behavior or another explicit rule, and identify the first representable item that consumes or exhausts the array/count budget. An individually fitting item that would cross the array cap must terminate normal selection if the approved prefix approach is kept. Test oversized core at the first and later positions and an array-overflow item followed by a smaller one. Preserve unwaived error totals and the graph for the policy-only failure.

**Cycle details (RV-004/008, Minor).** Require non-null closed witness shape and minimum list lengths when `details_complete=true`, and type cycle members, witness entries, relationship endpoints and locations as requirement IDs. Keep equality of counts, paths, primary ID, witness closure, actual internal-edge membership and shortest-lexicographic selection as semantic checks. The clipped shape can have empty detail arrays and null witness, with the exact totals intact. The original case combining unrelated witness nodes and empty member-location and edge arrays still passes schema and fails the fixture oracle. The schema also accepts a purported complete cycle with null witness, which is an expressible shape defect. For a clipped diagnostic a consumer generally lacks the original graph and cannot independently verify every omitted fact. Require a producer-side fixture oracle with the known SCC. No human arbitration is needed for either the typed shape or deterministic priority within the approved budgets.

## D21 · Git-independent policy discovery and waiver semantics

The revised CLI requires only a directory and confined, regular fixed-root configuration file. It requires no Git executable, metadata, worktree status or HEAD. The command can validate an include pattern's syntax without discovering its targets. It shares version-first dispatch, strict UTF-8/YAML, byte and nesting limits, source count/path and declaration validity with validate. It deliberately omits Git provenance and rejects it in a closed schema. On success settings and waivers are present. Invalid and failure modes withhold project, settings and waivers and expose command-appropriate diagnostics. Validate still requires authorized Git provenance. These choices are consistent with UC-013/014 and the transition.

Declaration verification maps all ten artifact policies to exact candidate types and all four relationship policies to supported source/kind/target combinations. Hygiene adds the original waiver key with the relationship only where appropriate. The probes reject wrong source and target types, wrong relationship, whitespace-only rationale, invariant overrides and recursive hygiene. Duplicate keys with differing rationale need semantic validation. A waiver matches only its exact violated candidate, retaining severity and original rationale. The full declaration gives consumers access to rationale when a diagnostic is clipped. Retained waivers can match a recurrence after changes or moves. Both command contracts require declaration validation before collection, irrespective of namespace membership or artifact existence. Authenticated approval remains outside the tool.

For lifecycle settings, visibility only for intrinsically possible source statuses is consistent with D03. For example an override on draft for an approved-source policy is accepted but inert, and its status row is absent from effective settings. ACTIVE_ARTIFACT_REFERENCES_OBSOLETE has three source status rows, all other lifecycle rules have approved only, completeness rules have four and hygiene has one null-status row. Exact population and status order are enforced in the relevant schema arrays. No separate data migration or functional decision is needed for this choice.

## New finding

### M2-RV-016 · Minor · Discovery metadata permits impossible rule capabilities

**Affected** — rules-0.1 catalogue items, policies-0.1 and report-0.2 effective settings, M2 Rules “Catalogue discovery”, M2 Report “Counters and populations”, REQ-044/045/064, TST-020/021/029. **Decisions** — D03, D08, D13.

The exact catalogue keys are enforced, but the schema accepts a 43-entry inventory advertising DECOMPOSITION_CYCLE as configurable and waivable with no defaults. The policies schema also accepts `WAIVER_UNUSED` with its null status and `origin: status`. Neither is a legal setting. A consumer generating configuration controls from the machine API can advertise actions that validate will reject.

**Correction** — Apply code-class constraints or a specified semantic discovery validator for units, capabilities and default status/severity/origin. In particular reserve null-status hygiene for built-in or explicit global origin, require one built-in error default for invariants, and prohibit invariant configurability and waiver support. Assert the exact default rows and metadata alongside exact code sets. **Human arbitration** — No. **Acceptance** — Mutate only DECOMPOSITION_CYCLE capability and only WAIVER_UNUSED origin in otherwise valid JSON. The checker reproduces schema acceptance of both mutations.

## Acceptance review and future execution

All 24 M2 requirements retain `verifies` links. The changed procedures materially improve coverage, particularly on D19–D21. They are draft definitions. Their execution after implementation is an acceptance obligation, not itself a present specification defect. The remaining oracle defects are in RV-009 and the associated contract findings.

| Test | Added coverage and remaining oracle |
|---|---|
| TST-019 | Correct three requirements-only examples and input version parity. Retain the precise code and warning count for each fixture. |
| TST-020 | Verifies the exact 43-code set, no probing, usage and help. Add exact per-code capability/default checks and prohibited metadata mutations from RV-016. |
| TST-021 | Covers non-Git, unborn Git, absent Git, malformed artifacts, unsafe/unreadable config and overrides. Observe metadata opens as well as Git process invocation. Assert an explicit override to an inapplicable status is inert and absent from effective settings. |
| TST-022 | Covers mixed/current/obsolete, indirect and zero-candidate cases. Intrinsic exclusion is meaningful for lifecycle candidates; for completeness assert wrong artifact type is outside the population. Make before/after counts exact when enabling context or adding the first eligible direct edge. |
| TST-023 | Adds lifecycle Cartesian product, source status and unrelated edges. Retain an exact oracle for each selected rule and edge including applicable pass versus intrinsic exclusion. |
| TST-024 | Adds deep and large cases, tie witness and >1,000 SCCs. Its original expected line still requires complete member and edge arrays and one report diagnostic per SCC. Scope that line to untruncated fixtures and assert one *detected* entry per group with exact retained prefixes, closure and omissions in the large cases. |
| TST-025 | Covers severity off and recurrence with precise typed identity. Assert the original severity on the waived issue and resolution to the full declared rationale even when it is absent from the diagnostic. |
| TST-026 | Adds typed wrong IDs, blank rationale, duplicate identity and legal absent/foreign IDs. Replace the unqualified “each is invalid” with separate expected cases for rejected declarations and syntactically valid declarations whose targets are absent. |
| TST-027 | Pins combined reason precedence and nonrecursive hygiene. Explicitly classify a missing target as relationship_missing and compare disabled versus actually matched inputs. |
| TST-028 | Adds exhaustive matrix oracle and graph equality. Use two late recovery runs, one formerly successful and one previously blocking, and distinguish failure before graph integrity, after invalidity and after valid integrity. |
| TST-029 | Checks 15 unique rows, counts and joins. Add semantic invalid/failure severity mutations from RV-006 and effective-settings/waiver parity including order and nullability. |
| TST-030 | Covers validity, offline refs and old/new versions. Pin which negative shapes the schema itself rejects and which it accepts until semantic verification. Include full/clipped cycles and forbidden recovery fields. |
| TST-031 | Covers >1,000 errors, omitted errors and inclusive byte boundaries. Add one byte below/at/above for item and array, multibyte and escaped text, the oversized-essential-only skip case, two oversized detail lists and exact related/member/edge prefixes. Assert that an array overflow stops selection even when a later item would fit. |
| TST-032 | Adds compatible dense DAG and resource/failure injection. Its original “no complete policy counts after interruption” must explicitly apply to evaluation interruption. During recoverable restitution failure after complete evaluation the full policy counts must survive; which diagnostics survive must follow a specified fallback. |
| TST-033 | Covers OSs, canonical maps, ordering, failures and clipping. Use Unicode authored text or paths. The artifact ID grammar is ASCII, so Unicode ID cases belong to rejection fixtures. Keep separate supported-filesystem scenarios when equivalent Git state cannot be constructed. |

### Resource and cross-platform evidence to capture

Measure elapsed and CPU time, peak RSS, total report bytes, maximum diagnostic bytes and array bytes. Record tool/Python/OS versions, Git state and fixture dimensions. Exercise the dense DAG, long chain, a single dense SCC, more than 1,000 disconnected SCCs, many duplicate declarations, near-cap configs with many distinct waivers or long rationales, and syntax errors near the file/depth boundaries. Measure where possible during parsing, indexing, SCC discovery, policy counts, selection and final output, so expensive staging is visible. A deterministic byte budget is compatible with bounded selection, incremental encoding and avoiding eager duplication of group details. The correctness contract does not need to prescribe a graph algorithm, temporary storage design or timing cutoff.

Use fault injection to distinguish controlled input limit failures from unexpected exhaustion before and after engineering evaluation. Verify no partial aggregates or graph are exposed, independently of transport failure and process exit. Exercise no filesystem escape, no Git metadata reads or execution for policies, and inert input for all commands. Preserve Windows/macOS/Linux determinism when inputs and observed Git state are equivalent. Keep execution evidence separate from catalogue definitions and include conditions under which resource measurements were obtained.

## Human arbitration and residual risks

No additional product arbitration is required by these findings. The D18–D21 choices already supply authority for the corrections. The author still needs to choose and state a deterministic restitution rule within the approved budgets and clarify recoverable-failure envelopes. A change to the selected budgets, input compatibility or the Git-free inspection principle would require a new functional decision. Baseline approval remains the owner's later action.

A complete graph, waiver list and effective configuration can be large because no full-envelope limit was chosen. Retaining full declared rationale helps recover omitted detail. When issue diagnostics are omitted, aggregate counts and compliance cannot identify every missing issue. An agent must treat absence in an incomplete or clipped report as unknown. Graph and counter joins on a schema-valid payload still require semantic checks. Cross-platform Git and filesystem behavior, concurrent edits, live transport failures and performance at the input envelope have not been measured. The independent verification confirms the content tree, static obligations and M1 catalogue compatibility under one isolated Linux setup. It provides no M2 runtime execution, M2 acceptance pass, product capacity guarantee, or authenticated waiver approval.

## Final readiness recommendation

**NOT_READY_FOR_APPROVAL.** The first review’s central architectural concerns have been reduced to concrete contract and acceptance defects. Before approval, make selection and recovery single-valued, connect complete status to unwaived policy error counts, and reconcile the acceptance assertions around large SCCs and late failures. The new minor metadata issue and localized transition corrections can be addressed in the same specification revision.
