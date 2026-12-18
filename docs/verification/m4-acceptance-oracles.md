# M4 acceptance fixture oracles

Status **draft**. These fixture extensions are part of the corresponding [acceptance definitions](../../tests/acceptance/m4.yaml). IDs in the descriptions are local fixture aliases; use distinct canonical IDs in a test-owned namespace. Unless stated otherwise, compare the CLI JSON and the portal's equivalent authoritative projection. Use committed isolated fixtures, deterministic order permutations and explicit observation of process exits, streams and artifacts. No case below implies an executed result.

## Shared coverage graph

For TST-214–216, TST-219–224 and TST-227. Use this graph with test lifecycle cases and roles independently varied.

| Requirement | Lifecycle | Direct tests | Parent edges |
| --- | --- | --- | --- |
| A | approved | none | none |
| B | approved | approved manual M | B→A |
| C | in_review | approved automated X | C→A |
| D | approved | approved M and X | D→B and D→C |
| E | approved | draft U and obsolete O | none |
| F | approved | approved X | none |
| G | draft | in_review V | G→A |
| H | obsolete | none | H→A |

The approved total is 5, covered 3, uncovered 2, percentage 60.00. The uncovered reasons split 1 absent (A) and 1 ineligible-only (E); methods split 1 manual-only, 1 automated-only, 1 both, 2 uncovered. Outside counts are 1 each draft, in_review and obsolete. C displays direct coverage but is excluded from assessment. A's descendants cover 2/2; B's 1/1; C's 1/1; D is not applicable. A and E violate the active default. Remove the authored D→B and D→C edges. A still reaches B, C, G and H, and then has approved descendant coverage 1/1. Add a direct test of A and confirm only that explicit link changes its direct result. Independently test no tests, obsolete-only tests, and an unrelated nonobsolete test, using integrity-valid graphs.

Assign B and C namespace N, milestone M4; use another admitted namespace for A/D/E/F/G/H. Use tag `shared` on B and D, direct allocation of B to component K and D to interface I; I connects to K2, and A has no allocation. Filter tag shared AND namespace N to select B only, with 1/1 manual-only. Filter the two allocation IDs K OR I to select B,D and obtain 2/2, with one each manual-only and both. Filtering K2 selects no IDs. Filter an origin use case directly addressed by C only and obtain not applicable with excluded in_review count 1. Show an empty valid scope and a missing artifact ID as different outcomes. Filtering the matrix's visible targets down to obsolete yields one O link for E and leaves all authoritative counts unchanged.

Add structurally valid executions for X and O with distinct IDs, a required configuration, valid full definition commit, date-time and URI, varying outcomes `pass`, `fail`, `skipped`, `error`. Compare coverage with the no-execution fixture, changing one dimension at a time. Include obsolete test O with a passing execution and approved test X with no passing execution. An invalid execution edge still fails graph integrity.

## Artifact scope vectors

For TST-230. Add actor P, use cases U1 and U2, component K, interface I, risk R and ADR J. U1 involves P. B and C address U1; E addresses U2. B allocates to K; D to I; I connects to K; F mitigates R; J documents C, K and I. Keep all other edges from the shared graph.

| Selector | Direct result | With descendants |
| --- | --- | --- |
| P | B,C | B,C,D |
| U1 | B,C | B,C,D |
| A | A | A,B,C,D,G,H |
| K | B | B,D |
| I | D | D |
| X | C,D,F | C,D,F |
| R | F | F |
| J | C | C,D |

Check O selects E even though O is obsolete. A facet on G after expanding A retains G with a not-applicable denominator. J's component and interface references cannot add their allocated requirements. Check expansion does not backtrack to ancestors beyond the chosen seeds and ACT selection does not traverse unrelated use cases. A status that is excluded from coverage remains in the selected result.

## Export and compatibility cases

For TST-218, 225–226, 228, 231–234 and 240.

- Path negatives include `/tmp/item`, `C:/item`, `tests//item`, `tests/../item`, `tests/.git/item`, `tests/%2fitem`, `tests/%2e%2e/item`, and a literal backslash. A source with a valid missing path `tests/a b#é.py` remains valid. Under a configured source link it navigates with path suffix `tests/a%20b%23%C3%A9.py` at the full observed HEAD. Under dirty provenance the link still denotes HEAD. Include malicious-looking opaque selectors and assert text-only display.
- Compare absence versus all targets hidden, and one target shown from a larger list. Round-trip raw titles beginning `=1+1`, `+12`, `-1`, `@value`, leading tabs plus a formula marker, apostrophe plus text, Unicode whitespace plus a marker, and strings with embedded comma, quote and line break. Confirm JSON contains exact authored text and one parsed CSV field accounts for each title. Compare metadata and projected rows independently. Include a selected scope with zero requirements and reject an export with a missing metadata row or inconsistent target count.
- Use cross-matrix sizes (100,50), (101,50) and (100,51). Compare list and exports at the boundary and verify the list still reaches the final row/target in both over-limit cases.
- Validate installed command regressions against the applicable pinned schemas. Preserve behavior with no approved requirements, policy-only rejection, unavailable Git provenance, and partial transport, with an explicit observation that no partial export is accepted. Use diagnostics at the 65,536-byte item budget and 16,777,216-byte array budget, and one byte over each where constructible. Counting uses canonical UTF-8 bytes with the current clipping rules.
- For the CLI error partition distinguish canonical missing ID (1), malformed spelling, EXE/REL selector or expansion without ID (2), and an existing supported ID with zero matches (0). Apply global and status policy overrides independently and verify exact warning/error/waiver counts without comparing percentages as a proxy for identity.

## Policy precedence and restitution vectors

For TST-216, 219–222 and 229. On the shared graph keep every artifact and edge fixed. Compare the entire direct, descendant, global and filtered coverage projection under each configuration. Compare the new policy independently of unrelated rules, which keep identical settings, candidate outcomes and exact diagnostics before selection. A distinct unrelated policy diagnostic can compete for space without changing its outcome.

| Coverage configuration on the shared graph | Expected outcome for A and E | Settings origin, effective severity |
| --- | --- | --- |
| default | violated | built_in, warning |
| global info | violated | global, info |
| global error | violated | global, error |
| global warning, approved override off | disabled | status, off |
| global off, approved override error | violated | status, error |
| global error, approved override warning | violated | status, warning |
| global off | disabled | global, off |
| global error with exact waiver for A only | A waived, E violated | global, error for both |

B, D and F pass when enabled and are disabled when off. G, C and H remain intrinsically not applicable in every row, including explicit draft/in_review/obsolete overrides. A's complete descendant coverage never passes its uncovered candidate. Add a direct eligible test to A; A becomes passed, E and the exact descendant indicator of A stay unchanged. Independently exercise resolved unrelated sole test lifecycle statuses: no test or only obsolete → context not applicable; sole draft, in_review or approved → context active with warning. Keep the sole test linked only to a nonapproved requirement to hold assessed indicators fixed across these context fixtures. On the no-test and obsolete-only graphs try explicit approved warning/info/error and off, checking permitted context bypass, unchanged coverage and the not_applicable versus disabled distinction. Test an eligible approved case of each supported level and both methods, then remove its edge as a separate variable.

Match waivers only against their exact artifact and rule. Inspect `used` for waived A, `violation_absent` when A becomes passed, `rule_disabled` when off, `rule_not_applicable` for excluded/context-inactive candidates and `artifact_missing` for an absent ID. Check intrinsic applicability before disabled/context outcomes and hygiene precedence per M2. Check blank rationale, duplicate identity, wildcard ID, non-REQ ID and relationship-qualified declarations are rejected with CONFIG_INVALID. Compare the exact non-waived violation identity and unchanged coverage in every waiver-only variant. Interrupt evaluation before any definitive match. Waiver usage is unknown and candidate projections are unavailable. A definitive use retained by the existing evaluator may remain visible.

For a deliberately omitted-violation vector, use 1,002 approved uncovered requirements with canonical increasing IDs and at least one unrelated draft test whose edges do not cover them. Put those requirements in a single logical YAML bundle so IDs govern within the tied location. Arrange no other detected diagnostics in the base, set coverage to error and waive only ID 1,002 with nonblank rationale. Then 1,001 violate, one is waived, and the first 1,000 violating IDs are exported. The last violated ID and the waived ID are absent from selected diagnostics; counts are detected 1,002, exported 1,000 and omitted 2. Assert complete non_compliant validation, exact error and waived counts, identity-specific error/violated and error/waived detail rows and used waiver status in a portal build that permits these diagnostics. An invalid graph produces unavailable outcomes, not silent pass. Apply the separate waiver and publication cases below.

### Absent-candidate and waiver projection cases

For TST-229. Add a declaration for the coverage rule whose artifact is a canonical, admitted but absent REQ ID. The complete graph and coverage-policy projection contain no row for that ID. Match it to its declaration by exact key and assert `usage: unused`, `unused_reason: artifact_missing` in normalized input, the semantic proof and portal data, and the same meaning in the portal waiver view. Exercise these independent conditions:

- With hygiene enabled and diagnostics unclipped, require the matching diagnostic identity `{rule: WAIVER_UNUSED, artifact: <absent ID>, waiver_rule: REQUIREMENT_WITHOUT_TEST_COVERAGE}` and reason `artifact_missing`. With hygiene explicitly off, require no hygiene diagnostic and the same usage and reason.
- Add the absent-ID declaration to the 1,002-candidate clipping fixture with hygiene warning. Require 1,003 detected, 1,000 exported and 3 omitted: one violated coverage error, the used waiver's coverage diagnostic, and the absent-ID hygiene warning. The two usage rows still report used/null and unused/artifact_missing respectively. The omitted diagnostics remain absent from diagnostic views.
- Retain the declaration but reject the graph before a definitive match. Require `usage: unknown` and `unused_reason: null`, with no authoritative candidate ledger and no inferred missing-artifact result. Where definitive use is retained during interrupted evaluation, its row stays used/null. When configuration is not retained require null usage collection; with an established empty declaration set require an empty array.
- Hold the exact artifact ID constant in a waiver for another existing artifact-level rule. Its declaration and usage retain the released shape, without `unused_reason`, even if hygiene is off or clipped. For present coverage-rule candidates verify the other exact reasons in the precedence vectors and null for a used waiver.

### Publication eligibility on a fixed graph

For TST-229 and TST-233. Use the same clean committed graph with the new rule producing a blocking unwaived error and all other publication conditions satisfied. Validate exits 1 with status invalid, valid integrity, complete evaluation, non_compliant and the full graph. Build into a distinct authorized new or empty destination for each policy, with and without `--require-publishable`. Every run below retains that same validation verdict and produces a verified full engineering portal with unchanged coverage facts.

| Publication policy | Eligible | Exact reasons | Build exit without / with requested gate |
| --- | --- | --- | --- |
| validated | false | VALIDATION_NOT_SUCCESS only | 0 / 1 |
| integrity_valid | true | empty | 0 / 0 |
| diagnostic_allowed | true | empty | 0 / 0 |

The gated `validated` case has status gate_rejected and keeps the verified local output. In a separate case induce a validation operational failure after configuration is established and before generation can start. Across all three policies and both gate settings, validation has status failure and exit 2, build fails with exit 2, generation is not_run, and eligibility is false with BUILD_FAILURE and NO_VERIFIED_GENERATION. No result authorizes publication by itself. Retain the existing required-clean behavior and separate publication authorization.

## Exact matrix projection and portal vectors

For TST-214/223–227/230/241–242. In the shared graph, expand A, then select tag shared OR an existing tag on E, intersect milestone M4. Set B and D to M4, leave E with no milestone, and keep the original tag on B and D. The scope contains B and D, indicators 2/2 (one manual-only, one both), and global indicators 3/5. Apply row lifecycle approved AND coverage covered AND catalogue search matching B and D. In test mode combine target status approved OR obsolete with method automated and level matching X. Only D→X is displayed. B remains with target_count=1 and visibility hidden; D has target_count=2 with one visible target. A row outside the scope never appears. Remove only population facets and search, retaining expanded A, approved and covered row facets, and the target filters. The expanded scope is A,B,C,D,G,H, the approved assessment is 2/3 (B,D covered) and the displayed rows are still exactly B,D. A is excluded by the unchanged covered facet. Then clear only that row coverage facet. Displayed rows are exactly A,B,D. A has target_count=0 and visibility absent; B is still hidden-only; D still shows X. The scope indicators and visible target set stay the same between these two presentation states. A test reaching a requirement only by derives_from or executes cannot appear as its direct test.

With an unfiltered target projection, compare every requirement and target field (including titles, lifecycle, assessed flag, direct fact, descendant count/state/percent, target types and keys) against fixture records and their computed expectations. In the allocation matrix, B→K and D→I are explicit, K2 is excluded despite connects, A has no allocation, and obsolete targets remain visible before filtering. The test-specific target cells in allocation rows are null/empty. Test target filters do not apply to allocation and vice versa. A valid unknown CMP/IFC/UC facet ID or namespace contributes an empty match set; wrong type or malformed ID yields invocation/filter rejection. Multiple exact duplicates normalize to one value. A portal-only row/search filter can reduce row count to zero while retaining nonzero scoped indicators.

Repeat scope in CLI and portal with shared population filters only, compare CSV and JSON bytes within each format, and compare the normalized rows and metadata across formats. Then add portal-only filters and check their separately recorded projection. Toggle descending title sort and reverse source enumeration; neither changes export bytes. From 101×51 filter one row and one visible target column to reach exactly 100×50; the cross-matrix becomes available with precisely those axes. Also check 101×50 and 100×51 are over-limit even when a row is unlinked or hidden-only. Cross-matrix navigation and complete list/export counts remain independent. Check the last list page after either overflow.

For the dashboard follow covered/uncovered navigation by keyboard, count exact approved IDs in each result and observe covered/uncovered/no-links/ineligible-only catalogue filters. Show/hide and sort direct coverage, eligible count and missing reason columns, with canonical ID ties, and confirm catalogue changes do not change dashboard counts. Compare requirement detail to known A/E facts and test detail to definitions M/X (objective, procedure, expected outcomes, direct targets and any authored refs). Confirm usable focus order, visible focus, meaningful table header associations and labelled controls, text states independent of color, legibility in both themes and narrow responsive width, and no outbound fetches while consulting a nested static path. Diagnostic-only content explicitly exposes unavailable states instead of a zero catalogue. Each supported detail entry is exercised against the scope vectors.

## Export and compatibility outcomes

For TST-225, 231, 233–234. Validate successful JSON with every required field; reject missing fields, wrong nullability, duplicate/order violations, contradictory aggregate counts and an incomplete projection labelled complete. Parse CSV as comma-separated quote-delimited UTF-8, check exact header, metadata-only zero-row result and canonical keys, then recover original title values from the guarded cells. For raw `=1+1`, `@value`, leading tabs/control plus formula marker and leading Unicode whitespace plus a marker, expect exactly one added apostrophe before the original cell; for an authored apostrophe expect exactly two initial apostrophes, recovering one. Ordinary titles remain byte-exact after parsing. In LibreOffice Calc's explicit text-column import with formula evaluation off, verify every sample cell has no formula or computed result, and neither separator nor multiline payload creates an extra cell/row. Include a title with a control after leading whitespace and before a formula marker. With network blocked no cell may trigger a fetch. Compare JSON title bytes with recovered CSV values.

Bare invocation defaults to requirement-to-test and text. Assert matrix/scope heading, distinct no-row marker on complete empty, direct and descendant values, and no summary until `--coverage` is set. Both aggregate summaries appear with it and machine format bytes stay identical with/without the switch. Assert exit/streams for malformed CLI (2, stderr, no stdout), rejected input/invalid graph/unknown root (1, stderr, no stdout), complete policy error with consultation (0, one complete output, empty stderr), and operational failure (2, sanitized stderr, no complete output). Inject failure before first byte and after a known output prefix, and separate collection failure from post-collection resource exhaustion. Before first byte stdout is empty; after a prefix no second payload or success marker is sent and the consumer rejects the prefix. Operational failure wins when also observing invalidity. Check escaped terminal control text, no host path or credentials, no reads outside observed authority. Compare both formats for a dense legal DAG, a deep legal chain, and a sufficiently large complete projection with repeated long titles. Require all identities and values on supported workloads and no engineering validity cap derived from presentation. Under injected memory/output exhaustion require clean operational disposition. For portal export failure exercise a controlled failure before delivery and observe no download marked complete. The verification design determines workload sizes and fault-injection seams.

Replay supported config versions 0.1/0.2/0.3 without migration and reject new policy settings in 0.1, then exercise the new exact error setting and REQ waiver in each policy-bearing config version. Validate rules 0.2/44, policies 0.2/16, validate 0.3, normalized input 2, portal 0.2 and build 0.2 with matching consumers; old incompatible validators reject these payloads. Validate retained historical examples against pinned old validators. Ensure wrong versions and mixed-generation shards or proof are rejected; verify manifest 0.1 with both the historical and current proof and corresponding consumer contracts in independent read-only checks. For TST-233, exercise the M3.8 successor to the original occupied-destination restriction: supported, complete managed portals that pass the applicable destination and exact inventory checks can be replaced; incompatible historical output, occupied destinations with unrelated files, modified inventories or incomplete failed output are rejected. Each refusal exits 2 with `OUTPUT_DESTINATION_REJECTED`, no verified new generation and false publication eligibility. Compare complete directory inventories and file bytes before and after each refusal, including the manifest and proof; no file is created, replaced or deleted. Accepted builds into authorized new and empty destinations still succeed. A valid proof alone is not authorization to write into an occupied destination or permission to publish. Check next-id report 0.1 with old and mixed artifacts and confirm its original candidate/report semantics. Check rules retains `NO_ARTIFACTS` while validate never emits it for successful zero-file discovery. Old versions of commands remain usable with their pinned output contracts, and M4 existing invocation and publication behavior changes only where documented.

## Reference envelopes and source provenance

For TST-218/228/232. In both YAML and Markdown 0.2, compare omitted versus empty versus repeated and ordered refs (A, B, A) with different opaque selectors, and assert exact normalized and detail values. 0.1 accepts omissions but rejects the field even when empty. Reject null/sequence instead of each ref object, missing or numeric path, null/bool/blank selector, selector containing TAB, LF, NUL or Unicode line separator, extra keys including framework, and field on another artifact type. Accept nonblank selectors with punctuation and markup-like strings. Reject paths with CON, NUL.txt, COM1, backslash, trailing dot or space, .GiT, https URL, query syntax, percent-encoded backslash, encoded C0/DEL, encoded parent and encoded percent; accept literal spaces inside segments and safe literal percent sequences with percent re-encoded in navigation.

Mix 0.1 tests with 0.2 requirements and 0.2 tests with 0.1 requirements, in both envelope kinds. Catch a duplicate canonical ID across versions as one DUPLICATE_ID; verify incoming and outgoing relationship directions across schemas. For TST-232/233, use one selected file per precedence case. Each rejected input yields exactly the listed code at its logical file location with null artifact ID, exit 1 and no graph or policy results. In the 0.1 cases and unsupported string-version cases, replay with released v0.3.2 and check the same identity.

| Safely parsed YAML or Markdown case | Diagnostic |
| --- | --- |
| YAML: `schema_version: "9.9"` with an extra key and `artifacts: []` | ARTIFACT_VERSION_UNSUPPORTED |
| YAML: `schema_version: "9.9"` with `artifacts: bad` | ARTIFACT_VERSION_UNSUPPORTED |
| YAML: `schema_version: "9.9"` with no artifacts key, or with a list containing a malformed record | ARTIFACT_VERSION_UNSUPPORTED |
| YAML: same extra, missing or scalar artifacts envelope cases with supported string version 0.1 or 0.2 | ARTIFACT_SCHEMA_INVALID |
| YAML: mapping with numeric version `9.9`, or a non-mapping document | ARTIFACT_SCHEMA_INVALID |
| YAML: duplicate version keys including an unsupported string, or extra YAML document | YAML_INVALID |
| Markdown: unknown string version with one valid front-matter mapping record and an unexpected envelope key | ARTIFACT_VERSION_UNSUPPORTED |
| Markdown: unknown string version with missing or scalar artifacts, zero or two records, non-mapping record, or missing closing delimiter | MARKDOWN_INVALID |

YAML decoding, safe parsing and Markdown document-boundary checks remain ahead of dispatch. No unsupported or malformed envelope contributes declarations.
 Prove schema dispatch is local and network-free; missing trusted installed schema is operational failure, not acceptance by fallback. Monitor file or Git-object probing for the declared references, process launches attributable to references, and outbound requests. No path or selector existence check, executable launch, repository fetch or source-link prefetch is allowed. Existing collection and safe Git provenance reads still apply. In the portal validate configured href against full HEAD, exact escaped path and fixed authority; verify a dirty-state caveat that the link denotes committed HEAD rather than collected dirty bytes. Missing link authorization or template prerequisites produces inert text with reason. Unsafe template configuration follows existing rejection behavior without generating a navigable link.

## Indicator boundary vectors

For TST-215/216/221/222. Test 1/32 → `"3.13"`, 0/1 → `"0.00"`, 20,000/20,001 → `"100.00"` with one uncovered identity, and 0/0 → null with state not_applicable. Run each with a separate descendant population by reversing only authored derives_from edges; include an independently covered root and nonapproved intermediate/leaf nodes. Assert that the root is excluded from descendants and that scoped requirement filters leave the descendant count unchanged. Compare exact count and display string across report, CLI exports and portal (including % suffix on human-readable surfaces), and compare all global/scoped/descendant values against the no-execution fixture baseline. Distinguish legitimate zero-file discovery (files=0) from successful selection of two empty bundles (files=2); each graph is complete with zero requirements, no NO_ARTIFACTS and not-applicable indicators. Rejected/failed discovery, invalid graph and interrupted evaluation provide unavailable facts instead.

Give one requirement milestone M3 and another no milestone with tag M3.2. M3 matches only the first, M03/m3/M3.2 are invalid milestone arguments (exit 2), and `--tag M3.2` matches only the second; combined M3 and M3.2 tag selects neither in this fixture. A valid unknown M99 matches none. Check input values are exact including case and whitespace. The supported method and excluded lifecycle partitions sum exactly to their denominators at every boundary.
