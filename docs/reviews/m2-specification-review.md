# ReqSpindle M2 independent specification review

## Executive summary

**NOT_READY_FOR_APPROVAL.** The draft captures the separation of mandatory graph integrity from configurable engineering practice. All fifteen policies default to warning or off, and ordinary small projects can begin with requirements alone. The approval blockers are the unresolved supersession of approved M1 runtime contracts, inconsistent machine-readable validation states, and unapproved resource limits without a defensible output budget. The configuration, waiver, discovery and acceptance contracts also need corrections before implementation.

| Blocker | Major | Minor | Suggestion | Fully represented | Partially represented | Incorrectly represented |
|---:|---:|---:|---:|---:|---:|---:|
| 3 | 8 | 3 | 1 | 9 | 7 | 1 |

## Revisions and scope

| Role | Revision |
|---|---|
| Approved M1 specification | `d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7` |
| M2 draft, observed at `spec/m2` | `f4f4859277551051ef384b69ba900554ea72e712` |
| M2 Git tree | `068ae8026cf08140226b8f079e3876cc5b4c2e55` |
| M1 validator used, observed at `work` | `414253e72a55f7d7ba7905ea617222c8b9fe7fa6`, package 0.1.0 |

The GitHub commit record identifies the approved M1 revision as the direct parent of the M2 draft. The review follows [AGENTS.md](../../AGENTS.md). It compares the [functional register](../planning/m2-decisions.md), roadmap and open questions, [requirements](../requirements/requirements.yaml), [use cases](../use-cases/use-cases.yaml), [actors](../actors/actors.yaml), architecture, all eight ADRs, seven schemas, both acceptance catalogues, verification strategy, bootstrap review and resolution, and M1 approval record. Examples and tracked risks serve as cross-checks. The decision matrix assesses fidelity to the recorded decisions. The findings assess whether a faithful decision is also sufficiently specified and verified. Portal implementation, coverage assessment, multiple repositories and historical impact analysis remain outside this review.

## Executable verification and observed results

Git clone from the runner failed at the HTTPS proxy. Disabling the proxy for `git -c http.proxy= ls-remote https://github.com/BenoitBouillard/reqspindle.git` failed DNS resolution. The GitHub connector supplied the pinned Git trees and file contents. Each fetched file reported the expected tree blob SHA. An isolated Git repository seeded with the unchanged M2 tree returned `068ae8026cf08140226b8f079e3876cc5b4c2e55` from `git write-tree`, independently matching the remote tree. Its local synthetic commit provided Git provenance for the test only.

Commands on Linux x86-64, Python 3.12.14 and Git 2.56.1:

```sh
python docs/reviews/m2-specification-check.py /tmp/rsp/0 /tmp/rsp/1
diff -qr /tmp/rsp/1 /tmp/rsp/0
git -C /tmp/rsp/m2-project write-tree
python -m pip install --no-build-isolation --no-deps --target /tmp/rsp/m1-install /tmp/rsp/2
PYTHONPATH=/tmp/rsp/m1-install python -m reqspindle validate --project /tmp/rsp/m2-project --format json >/tmp/rsp/m1-on-m2.json
```

- The independent checker found **141 globally unique IDs** in the configured collection and **349 resolved, correctly typed edges**. All 24 M2 requirements have a use-case link, a component allocation and at least one test link. It found 44 new IDs. Exactly three existing records changed, the draft M2 requirements 013–015. The 15 approved M1 requirement records and the remaining M1 records are preserved. This establishes uniqueness and preservation across the compared trees, with no claim about every historical branch.
- **16 historical files** matched byte-for-byte, including both M1 architecture contracts, three historical schemas, five existing ADRs, M1 acceptance, M1 approval and report examples. **202 relative Markdown file or directory targets** resolved. That link check excludes anchors, external URLs and general Markdown rendering.
- All **seven** schemas parsed and passed Draft 2020-12 meta-schema checks using jsonschema 4.26.0. All **80** encountered references resolved from an offline registry. Positive envelope/shape checks and negative tests covered version rejection, invariant overrides, blank waiver rationale, graph nullability, cycle details and discovery failures. The checker deliberately asserts the observed permissive behavior for adverse instances documented below. Its successful exit reproduces gaps in the current draft. The shape fixtures do not establish generated policy semantics.
- M1 initially returned operational exit 2 while RFC dependencies were missing. The package index supplied neither dependency. For the successful retry, the isolated install used upstream `rfc3339_validator.py` 0.1.4 (blob `4be5e87da6e786b58fc4186d6b951afdbf9a0e59`), `rfc3986_validator.py` 0.1.1 (blob `8e5df5153844c0e38fc71484a4cfaec767aee3bd`) and `six.py` (blob `3de5969b1ad3b973342e5e88ee1770fa7c798152`) obtained through GitHub. ReqSpindle implementation files were used as retrieved. The retry exited **0**, report 0.1 status `success`, with **16 files, 141 artifacts, zero errors, zero warnings and no diagnostics**. Its graph and clean synthetic HEAD `90052fb3e66c52619c32814facc24e344f78395c` establish collection validity with M1, independent of upstream commit provenance.
- No M2 acceptance procedure was executed. The M1 catalogue smoke check verifies collection, parsing, record shape, IDs and typed relationships through the public entry point. M2 policies, cycles, caps and report generation are specification review subjects.

## Functional decision coverage

Requirements and tests use the prefixes `RSP-REQ-` and `RSP-TST-`. Rules, Policies, CLI and Report denote the four corresponding M2 architecture contracts. “Full” means the recorded choice has a coherent normative representation, even where an acceptance expansion or adjacent implementation contract is needed.

| Decision | Req. | Contract | Tests | Assessment |
|---|---|---|---|---|
| M2-D01 adaptable process, mandatory invariants | 013, 015, 046–049 | Rules, Policies, ADR-006 | 019, 021–024 | Full. Fixed integrity and opt-in strictness coexist. |
| M2-D02 nonblocking defaults | 014, 047–049, 052, 056 | Rules defaults, Report outcome | 019, 022–023, 027–028 | Full. No policy defaults to error. |
| M2-D03 global and per-status severity | 014, 045–047, 064 | Policies settings, ADR-007 | 021, 022–023, 029 | Full. Hygiene has no lifecycle unit and only accepts a global setting. |
| M2-D04 context and explicit override | 047–048 | Rules completeness, Policies evaluation | 021–022 | Full. Explicit severity bypasses context after intrinsic and off handling. |
| M2-D05 non-obsolete endpoints | 048–049 | Rules completeness/lifecycle | 022–023, 029 | Full. Incoming and outgoing completeness account for the other endpoint. |
| M2-D06 exact justified Git-versioned waivers | 050–052, 064 | Policies waivers, ADR-007, config 0.2 | 025–027, 029 | Partial. Exact matching is specified, but endpoint validation and output enforcement need closure. RV-004 and RV-005. |
| M2-D07 individual issues and aggregates | 053–054, 059–061, 064 | Report, output schemas | 025, 029–032 | Partial. Missing semantic guarantees allow incomplete and internally inconsistent machine data. RV-002, RV-004, RV-006. |
| M2-D08 rules, policies, validate | 044–045, 056, 059 | CLI, Report discovery | 020–021, 028, 030 | Partial. Three commands exist on paper. Git discovery and failure details extend the choice. RV-007. |
| M2-D09 compliance independent of severity | 055–056 | Report classification, ADR-006 | 028 | Full. Info and warning can be noncompliant on exit 0. |
| M2-D10 graph despite blocking policies | 057, 061 | Report matrix, ADR-006 | 024, 028, 032 | Partial. Prose retains the graph, while the schema admits contradictory states and the historical cutover is incomplete. RV-001, RV-002. |
| M2-D11 backward-compatible inputs only | 058, 059, 063 | CLI versions, Policies, Report resources, ADR-008 | 019, 030, 032 | Incorrectly represented. The new edge ceiling can reject previously admissible input independently of new integrity rules. RV-003. |
| M2-D12 unchanged artifact schema | 058 | Artifact schema 0.1, CLI | 019, 030 | Full. Byte identity verified. |
| M2-D13 one new invariant and fifteen policies | 015, 044, 048–049, 052 | Rules, ADR-006 | 020, 022–024, 027 | Full. Ten completeness, four lifecycle and one hygiene policy. Discovery population still needs an exact oracle. |
| M2-D14 stable waiver identity | 050–052, 054 | Policies, Report identities | 025–027, 029 | Partial. Behavioral identity persists, but serialization permits conflicting rule and unit identifiers. RV-004, RV-005. |
| M2-D15 one diagnostic per cyclic SCC | 015, 057, 060 | Rules decomposition, Report truncation | 024, 031–032 | Partial. Computation is specified. Complete restitution, byte bounds and detection versus export need alignment. RV-003, RV-008. |
| M2-D16 evaluation precedence | 014, 047, 050, 052 | Policies evaluation, Rules | 021–023, 025–027 | Full. The precedence is ordered. Hygiene reason overlaps still need explicit oracles. |
| M2-D17 truncation independent of outcome | 053, 056, 060–061 | Report truncation, ADR-008 | 028, 031–033 | Partial. Outcome-before-selection is sound. Exact omission accounting and phase semantics leave gaps. RV-002, RV-003, RV-006. |

## Requirements, use cases and acceptance coverage

All allocations are to real components. CMP-001 fits argument handling and exits, CMP-002 fits source collection and input authorization, CMP-003 fits integrity and policy evaluation, and CMP-004 fits serialized reporting. The component descriptions and IFC-001 still describe the M1 boundary. The owner of config decode/version dispatch versus policy validation, of catalogue metadata shared by all three commands, and of stage/diagnostic count handoff should be made explicit. REQ-046 and 063 need collection-side coordination, and REQ-052 needs reporting-side coordination. No new module boundary is necessary. Normative spec obligations worth explicit traceability are nonblocking built-in defaults, command-specific authorization/failure boundaries and stable typed output semantics.

UC-012 supports discovery before project creation and reaches all seven actors. UC-013 supports initial defaults and invalid config but leaves its minimum preconditions, pre-authoring inspection and incremental policy adoption implicit. UC-014 reaches all seven actors and explicitly permits invalid artifacts. UC-015 covers engineering review and agent comparison but lacks incomplete/truncated comparison behavior. UC-016 covers waiver proposal through Git review, but omission/recurrence, reasons and explicit maintenance actions need observable outcomes. UC-001/007 cover developer/CI exit handling. UC-011 still treats invalid reports generically as graphless. Architecture and verification roles are present in UC-004, UC-005 and UC-012–016. UC-005's coverage workflow stays deferred. No actor taxonomy change is needed.

The table describes the acceptance definitions as authored. These are draft test artifacts with `verifies` links. Coverage in the middle column means the scenario is described, with execution and precise assertions still required. Suffixes here refer to `RSP-REQ-`, `RSP-UC-`, `RSP-CMP-` and `RSP-TST-` respectively.

| Req. | UC / CMP | Tests and coverage in the draft | Missing oracle, boundary or interaction |
|---|---|---|---|
| 013 | 002,007 / 003 | 019 self-host plus unrelated minimal project | Assert same generic discovery and rule handling, exact exit/settings for what “both collect” means, and no project-identifying exception. |
| 014 | 013,014 / 003 | 021 precedence | Cross global off with status error and reverse, assert built-in fallback for unmentioned statuses, origin, and obsolete global replacement. |
| 015 | 004,015 / 003 | 024 shared parents, multiple SCCs, historical/self-link, shuffle | Assert exact members/edge/location/witness arrays, equal-length tie and deep or large SCC. Distinguish detected SCCs from exported entries. |
| 044 | 012,011 / 001 | 020 project-independent catalogue and --project rejection | Exact code population and units including integrity class, help, repeat/abbreviation and no Git/filesystem probing of project. |
| 045 | 014,011 / 001 | 021 invalid artifacts and valid config | No-artifact and no-HEAD cases, failure metadata, rationale and override origin, artifact open/discovery versus provenance I/O. |
| 046 | 013 / 003 | 021 malformed settings and invariant override | Duplicate YAML keys, types, nulls, empty maps, hygiene status override, unsafe paths and version precedence. |
| 047 | 001,013,015 / 003 | 022 default context and explicit activation | Parameterized ordered truth table including intrinsic false plus off, setting only on a different status, explicit off with/without context. |
| 048 | 004,015 / 003 | 022 ten completeness policies | Exact directional/type alternatives per rule, mixed live/obsolete links, unrelated and indirect edges, transitions and one violation per artifact. |
| 049 | 002,015 / 003 | 023 lifecycle cross-product | Assert unrelated edge excluded from candidate population, source-based override, all intrinsic exclusions, warning against obsolete plus simultaneous completeness issue. |
| 050 | 016,015 / 003 | 025 exact artifact/edge match and recurrence | Waiver on satisfied/disabled/inapplicable candidate, error-to-off-and-back, distinct kind/target and preservation of original severity. |
| 051 | 016 / 003 | 026 invalid declarations | Whitespace-only rationale, duplicate identity with altered rationale and wrong source/target type, version and byte/quantity boundaries. |
| 052 | 016,015 / 003 | 027 each hygiene reason and off/error | Combined antecedents to pin precedence, intrinsic/context distinction and missing endpoint versus missing edge. |
| 053 | 015,011 / 004 | 029,031 partition and output under cap | All fifteen results including zero population, independent expected counts and severity totals under clipping. |
| 054 | 015,011 / 004 | 025,029 stable identities and location changes | Golden typed identities for all units, hygiene identity includes original rule and edge, negative mismatched/repeated keys and diagnosis of truncation. |
| 055 | 015,007 / 004 | 028 compliance matrix | Explicit mixed waived/info and waived/error rows with exact severity-independent classification and counters. |
| 056 | 001,007 / 001 | 028,031 outcomes and clipping | Input limit, policy-stage interruption, simultaneous already-detected invalidity plus operational failure, no stdout/exit mismatch. |
| 057 | 011,015 / 004 | 024,028 cyclic and policy-error graph behavior | Assert complete graph equals unblocked normalized graph including incoming edges, plus valid integrity with interrupted policy scan. |
| 058 | 001,013 / 002 | 019,030 M1 input and unsupported versions | Version dispatch before other fields, no rewrite, and M1-valid near-boundary inputs that exceed new caps. |
| 059 | 011,012,014 / 004 | 020,030 catalogue and format versions | Golden valid/invalid/failure envelopes and negative semantic fixtures for each command. |
| 060 | 007,015 / 004 | 031 max count, priority, preserved outcome | 999/1000/1001, more than 1000 errors to force omitted errors, category ties, single huge payload, exact omissions per complete/early report. |
| 061 | 001,007,011 / 004 | 032 interruption and resource limits | Stage-by-stage nullability and counters, recovery from operational failure with valid versus invalid established integrity, incomplete but all detected diagnostics exported. |
| 062 | 007,011 / 004 | 033 byte reproduction | Exact settings/status order, null and comparator cases, Unicode, OS matrix, partial failures and normalization boundaries. |
| 063 | 001,007 / 003 | 032 input limits and network/write monitoring | Independently exercise three new overflow paths and inherited scope/classification, measure RSS, output bytes and time, extend inert/confinement checks to policies. |
| 064 | 014,015,011 / 004 | 021,029 command settings agreement | Exact normalized arrays including waiver rationale/order, null versus empty, failure before/after config resolution, effective status population. |

REQ-014 and 047 are complementary resolution and evaluation obligations. REQ-044 and 059 partly overlap at the versioned discovery boundary. REQ-013 is best tested as a cross-cutting genericity demonstration. REQ-015, 060 and 063 combine independently verifiable detection/restitution, selection/counters/outcome, and resource/trust respectively. Separate test assertions can preserve stable requirement identities. The normative witness ordering is an observable guarantee, whereas bounded selection in the report is a resource design constraint and should be justified by measurable bounds. No algorithm selection is required to meet SCC semantics.

## Rule catalogue consistency and policy configuration

The following inspection uses the typed endpoint table, not prose similarity. For the ten completeness rules the population is every artifact of the stated candidate type, including historical records. Intrinsic applicability holds within that population. An active candidate passes if at least one indicated direct edge has a non-obsolete other endpoint. Otherwise it violates. The table gives edge direction from the candidate and context for defaults. `W` means off/warning/warning/off in draft/in_review/approved/obsolete order. `O` means off throughout. Artifact identity is (code, candidate ID), and each of these rules permits a waiver.

| Code | Candidate | Eligible direct edge | Context | Default |
|---|---|---|---|---|
| ACTOR_UNUSED | actor | incoming involves from use case | use case | W |
| USE_CASE_WITHOUT_ACTOR | use case | outgoing involves to actor | actor | W |
| USE_CASE_WITHOUT_REQUIREMENT | use case | incoming addresses from requirement | requirement | W |
| REQUIREMENT_WITHOUT_ORIGIN | requirement | outgoing addresses to use case or derives_from to requirement | use case only | W |
| REQUIREMENT_WITHOUT_ALLOCATION | requirement | outgoing allocated_to to component/interface | component or interface | W |
| COMPONENT_UNUSED | component | incoming allocated_to from requirement or connects from interface | requirement or interface | O |
| INTERFACE_WITHOUT_COMPONENT | interface | outgoing connects to component | component | W |
| INTERFACE_WITHOUT_REQUIREMENT | interface | incoming allocated_to from requirement | requirement | O |
| RISK_WITHOUT_MITIGATION | risk | incoming mitigates from requirement | requirement | O |
| DECISION_WITHOUT_SUBJECT | decision | outgoing documents to requirement/component/interface | requirement, component or interface | O |

Each lifecycle policy counts each resolved edge of its listed kind once, even if intrinsically excluded. All have no context gate and use source status for overrides. For an applicable, enabled edge the inverse of the violation predicate passes. Identity is (code, source ID, type, target ID), waivable in all four cases.

| Code | Candidate population | Intrinsic applicability | Violates when | Default |
|---|---|---|---|---|
| ACTIVE_ARTIFACT_REFERENCES_OBSOLETE | all resolved edges | non-obsolete source | obsolete target | warning |
| APPROVED_REQUIREMENT_FROM_UNAPPROVED | derives_from | approved source, non-obsolete target | target draft or in_review | warning |
| APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION | allocated_to | approved source, non-obsolete target | target draft or in_review | off |
| APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE | addresses | approved source, non-obsolete target | target draft or in_review | warning |
| WAIVER_UNUSED | every declared waiver | unconditional, global setting only | no matching violation in the prior policy pass | warning |

Hygiene is not a lifecycle rule. Its identity nests the original waiver key with the hygiene code. A matched waiver passes hygiene. An unused declaration violates when hygiene is enabled. Hygiene is never waivable. The five outcomes partition each population. Only unwaived violations go into severity subtotals. Relationship tuples and rule codes keep reciprocal or overlapping findings distinct. An obsolete-only allocation can legitimately yield both an artifact-level missing-current-allocation issue and an edge-level obsolete-reference issue. An additional current allocation clears only the former. An approved source's obsolete edge is excluded from the three approved-to-unapproved checks.

Context is collection-wide. A requirements-only project has no default completeness warning. An approved child deriving from a draft parent can still trigger a lifecycle warning within that project. Introducing the first current use case may activate origin checks across approved and in-review requirements. Removing or retiring the last contextual record deactivates defaults, while a non-obsolete parent can satisfy origin once active. Explicit activation with absent context can flag applicable candidates but cannot invent candidates of an absent type. Historical sources can be explicitly checked for completeness while intrinsically excluded from the obsolete-reference policy. A typed link may preserve legitimate history without satisfying completeness. Actor, origin and allocation reciprocity can pressure authors to add artificial relationships, particularly on the first artifact of a new type. Progressive defaults, explicit scope and waiver rationale should support leaving such links absent.

### Severity resolution truth table

Use the first applicable row at each phase. This compact form covers each severity and context combination without assuming that setting an override for one status activates other statuses.

| Intrinsic | Setting source | Resolved severity | Context | Result |
|---|---|---|---|---|
| false | any | any | any | not_applicable |
| true | matching status, else global, else built-in | off | any | disabled |
| true | matching status or global | info/warning/error | any | evaluate regardless of context |
| true | built-in | info/warning/error | absent on a context-gated rule | not_applicable |
| true | built-in | info/warning/error | present or no gate | evaluate |

The evaluated condition gives passed on satisfaction, then waived for exact matches on violations, otherwise violated. Config 0.1 is equivalent to absent 0.2 settings and waivers for these purposes. Nulls, unknown keys/values, prohibited invariant settings and malformed override maps are errors. Strict YAML remains essential before JSON Schema. In particular unquoted lowercase `off` is a string under the inherited scalar profile. A generic YAML 1.1 loader can decode it as Boolean. Waiver definitions also need semantic checking after shape validation, as below.

### Decomposition

The invariant is nonconfigurable and unwaivable. Multiple parents and shared ancestors remain legal. A maximal SCC of size greater than one identifies exactly the cyclic members, including obsolete records. Disconnected cycles produce separate groups, and overlapping cycles with mutual reachability produce one group. An outside dependent is excluded unless it can also be reached back. Direct self-links remain M1 errors and suppress the later SCC phase. This deliberately does not promise reporting a valid cycle elsewhere in an already structurally invalid input.

Linear-time SCC detection is feasible in vertices and edges. A shortest deterministic witness from the least ID can be obtained from distances back to that member and lexicographic choices among edges that decrease distance, without enumerating cycles. Canonical sorts add cost, and iterative traversal avoids call-stack limits on deep inputs. A witness can omit members on other cycles within the SCC. The member list, internal edges and logical locations supply completeness for a restituted group. Aggregate object and serialization costs still scale with input, and one dense SCC can dominate the report.

## Schema and output contract assessment

The schema files validate syntax and references. The following table captures the intended outcome classes from ADR-006/008 and the report table. “Complete” in invalid early rows follows the draft's stage-oriented reading and requires explicit wording in RV-002. In completed rows the policy arrays are present and counts are exact. Early rows have null policy results and partial discovered counters. No partial graph is allowed.

| Scenario | Exit / status | Integrity | Compliance | Evaluation complete | Graph / results |
|---|---|---|---|---|---|
| No unwaived or waived violation, including no active policy | 0 / success | valid | compliant | yes | full / 15 |
| Unwaived info only | 0 / success | valid | non_compliant | yes | full / 15 |
| Unwaived warning, with or without info | 0 / success | valid | non_compliant | yes | full / 15 |
| Any unwaived error, with or without lower severities | 1 / invalid | valid | non_compliant | yes | full / 15 |
| Waived violations only, including waived error | 0 / success | valid | compliant_with_waivers | yes | full / 15 |
| Mixed waived and unwaived info/warning | 0 / success | valid | non_compliant | yes | full / 15 |
| Mixed waived and unwaived error | 1 / invalid | valid | non_compliant | yes | full / 15 |
| Structural break, including self-link | 1 / invalid | invalid | not_evaluated | no | null / null |
| Decomposition SCC | 1 / invalid | invalid | not_evaluated | no | null / null |
| Invalid/missing/unsupported config | 1 / invalid | not_evaluated | not_evaluated | no | null / null |
| Input limit preventing collection | 1 / invalid | not_evaluated | not_evaluated | no | null / null |
| Detected operational failure before integrity completes | 2 / failure | not_evaluated or already established invalid | not_evaluated | no | null / null |
| Recoverable interruption during policy evaluation | 2 / failure | valid | not_evaluated | no | null / null |
| Interruption where process cannot serialize | external termination or I/O dependent | no reliable envelope | unavailable | unavailable | unavailable |
| Diagnostics truncated on any representable row | same as base row | same | same | same | same |

For every representable row, `detected = exported + omitted` and `exported = len(diagnostics)`. Diagnostics completeness refers to already detected issues only. Zero omissions can coexist with incomplete evaluation. In completed policy evaluation, error/warning/info summary counts include all corresponding unwaived diagnostics and waived violations have a separate count. With more than 1,000 blocking issues, the summary must still reveal blocking issues beyond the selected entries. The draft specifies key arithmetic in prose but fails to bind it to an exhaustive semantic validation oracle.

The instance checks show that JSON Schema directly rejects some errors such as a successful null graph or missing cycle details. Representable structural conditions such as non-null results on completion, exact distinct code populations, category-specific properties and nonempty cycle edge arrays should be encoded where practical. The checker also observes acceptance of a recursive waived hygiene diagnostic, incompatible config waiver edge, duplicated result key, and an unrelated cycle witness. Equality between dynamic keys, sums, graph referential integrity, actual SCC closure and shortest witness, cross-document alignment and waiver matching require semantic checks. The contracts partly define these relations but lack complete field/null, identity and count mappings. A successful discovery output currently accepts an empty catalogue. Discovery failure diagnostic enums include graph and policy codes irrelevant to those commands.

### CLI and provenance

The documented default is text; project commands default to the current directory and accept an explicit root. M1 help/usage inheritance defines strict options, stderr and exit 2 for usage errors. A parsed JSON invocation is expected to emit one document without progress. `rules` has no project or Git inputs, rejects `--project`, and maps normal completion to 0 and operational failure to 2. `policies` authorizes a root, parses config, and uses M1 Git provenance without collecting artifacts. It returns 0/1/2 for success/invalid config/operational failure. `validate` authorizes, resolves config, inspects Git, collects inputs, checks structural/decomposition integrity, evaluates policies and hygiene, and renders the report. Version strings and unsupported-option behavior need explicit process tests across commands. Text can present equivalent key outcomes without freezing prose, but exact mandatory information and stdout/stderr boundaries for parsed failures need examples.

Git provenance serves validation and CI traceability. Settings inspection only needs the authorized root and valid configuration to resolve settings, so Git inspection there is a separate product choice. The current rule blocks inspection before an initial commit and can require inspecting working-tree paths to determine cleanliness, even though no artifact is discovered or parsed by the collector. Keep the inherited safe Git boundary for any Git operation and state explicitly whether artifact bytes may be read for provenance.

### Reproducibility and consumers

Code order, stable identity, compact UTF-8, recursive object-key sorting, one LF and logical paths are sound foundations. M1 null handling, normalized edges and incoming references carry forward. Equal Git HEAD and cleanliness are part of the promised equivalence, alongside the tool version, logical paths, policy settings, waiver rationale and observed size-limit inputs. A dirty HEAD identifies a base, and distinct dirty states may still have the same provenance. A move changes locations and possibly Git metadata while leaving the violation key stable. Explicit precedence/source origin can differ even when numeric severities match. For example, an explicit warning bypasses context while a built-in warning does not. Reproduction requires equivalent normalized inputs, including these distinctions.

M3 could present compliance, validated graph navigation on policy failure, disabled/non-applicable aggregate counts, declarations, exported waivers and truncation warnings from the intended data. It cannot infer per-artifact passes, disabled controls or unexported issues from aggregate counts. An AI agent can compare exported typed identities. Equality of exported lists under truncation cannot prove equality of violation sets. Disappearance from a clipped or incomplete output is inconclusive. Require consumers to surface those limits and use stable typed keys and reasons. Any actual portal publication gate remains an independent M3 decision.

## M1 compatibility and acceptance disposition

Artifact schema 0.1, config schema 0.1 and report schema 0.1 are byte-identical to M1. Existing ordinary projects can retain their input version. M2 intents are explicit version rejection, config 0.1/0.2 support and report 0.2 only. M2 changes runtime semantics through policy errors, info, persistent waivers, SCC rejection and output selection. The historical M1 contracts remain usable with M1. The roadmap's broad carve-out does not provide sufficient requirement/ADR-level cutover authority.

| M1 cases | Disposition for a later M2 acceptance plan |
|---|---|
| 002–008, 011–012, 014, 017–018 | Carry forward discovery, parser, ID, relationship, graph navigation, provenance, confinement and inert-input assertions. Use a version-aware report reader and isolate fixtures from policy settings that would confound the intended check. Add policies-specific trust checks. |
| 001 | Keep M1 packaging assertions with M1. Add M2 installed command/help/version smoke coverage, including rules with no project. |
| 009–010 | Retain report 0.1 oracles and byte fixtures on M1. Add explicit 0.2 outcome, warning/info, graph-on-policy-error, exact-order and corruption negatives. |
| 013 | Keep the cyclic-success branch as historical M1. Run the all-types acyclic portion with M2 and assert the M2 successor rejects the deliberate cycle while preserving all resolved history in acyclic cases. |
| 015 | Keep legacy marker and emitted summary assertions on M1. Carry forward raw input boundaries and add M2 selection/exact aggregate tests, namespace for resource codes and precedence. |
| 016 | Retain M1 config regression including unsupported version under M1. Re-run applicable invalid cases against M2, and add explicit dispatch for 0.2, unknown versions and config-only inspection. |

## Detailed findings

### M2-RV-001 · Blocker · Approved M1 runtime supersession is only implicit at the contract level

**Affected** — REQ-008, REQ-009, REQ-010, REQ-042, IFC-001, ADR-005, ADR-008, roadmap M2 note, M1 report and input contracts, TST-009/013/015. **Decisions** — D10, D11, D17.

The roadmap says M2 will supersede applicable runtime output and diagnostics after approval. ADR-008 says to emit only M2 reports but leaves the approved M1 obligations and exceptions unmapped. REQ-008 requires report 0.1, ADR-005 exports a graph only on success, M1 accepts the TST-013 cycle, and REQ-042 incorporates the old diagnostic-limit outcome. For example, 1,001 distinct warning diagnostics would be trimmed under M2 without a limit error, whereas the old cap emits an error marker and changes the emitted counts. A product acceptance gate cannot apply both promises literally to the same executable.

**Resolution** — Record a human-authorized milestone-specific supersession table for output version, graph gating, cycles, severities, counters and cap behavior. Preserve historical specs and fixtures. State the affected consumers' upgrade path and the continuity of stage ordering and usage behavior. **Human arbitration** — Yes, approval and scope of supersession. **Acceptance** — Run version-specific old/new fixtures together, including one policy-error graph, the M1-accepted/M2-rejected cycle and preserved outcome under M2 clipping.

### M2-RV-002 · Blocker · Complete validation has no exhaustive state contract

**Affected** — M2 report outcome and early termination, report 0.2 root conditions, REQ-055–057/061, TST-028/032. **Decisions** — D07, D09, D10, D17.

The prose says “unless all required stages completed” without defining whether a rejection that skips dependent phases counts as complete. The checker verifies that the schema admits success with `not_evaluated` compliance, a complete invalid envelope with null graph/settings/results, and invalid status on a valid graph with zero errors. An agent could accept an impossible state or lose a valid graph. After the last policy check, an unexpected failure while building/serializing the envelope also needs a specified recovery boundary.

**Resolution** — Specify the full state/phase matrix including expected early rejection, mid-SCC or policy interruption, established invalid integrity plus a later failure, safe retention of config metadata, and the difference between recoverable failure and loss of output transport. Encode feasible conditional constraints and a semantic oracle for the rest. **Human arbitration** — Yes for the meaning of completion and the failure/retention guarantees. **Acceptance** — Exercise all matrix rows including a clipped early report, valid graph after only policy error, and negative condition mutations from the checker.

### M2-RV-003 · Blocker · Proposed input and diagnostic limits lack a coherent resource envelope

**Affected** — M2 report “Truncation and resources”, M1 input “Trusted limits”, config 0.2 waiver array, REQ-058/060/063, TST-031/032. **Decisions** — D11, D15, D17.

A count cap does not bound practical serialized size or peak memory. A single SCC includes every member, internal edge and member location. Normalized graphs repeat edges as incoming references. Large authored rationales may be repeated in diagnostics, and duplicate-ID location arrays may be large despite counting as one diagnostic. Before selection, naive materialization can amplify these costs. Up to four edge policy scans, adjacency, sorting, validation and serialization cost more than raw input bytes. A process killed for memory cannot reliably emit the promised failure report.

The edge cap also changes accepted inputs independently of M2 consistency rules. A constructed bipartite DAG with 1,415 requirements per side, every source deriving from every target, has **2,002,225** edges, no cycles and no repeated tuples. Serialization-only measurement of 2,830 compact draft requirement records in batches of 70 produced **41** bundles, **90,963,834** bytes total, largest **4,493,828** bytes. These fit M1 count, byte and depth bounds with room for a config. This is a size and shape counterexample from construction, not a successful large M1 execution. One million ordinary records can plausibly approach or exceed the 100 MiB budget depending on shape. A waiver entry with a short ID and single-letter rationale costs about 63 bytes in compact JSON, requiring over 6 MiB for 100,000 before the root. The 5 MiB cap will preempt that common encoding. The exact universal reachability of the waiver ceiling was not established. The schema's `maxItems` may also yield generic `CONFIG_INVALID` before the report's promised `RESOURCE_LIMIT`.

**Resolution** — Select trusted limits and precedence with realistic boundary and stress results. Decide whether M1-valid dense DAGs remain accepted. Define an output budget for single payloads and for whole envelopes, and the deterministic relationship between group detail omission and diagnostic count omission. Preserve integrity and outcome even when details are reduced. Validate limits before avoidable large allocations and separate controlled rejection from uncontrolled exhaustion. **Human arbitration** — Yes, input compatibility, budgets and permissible details omitted. **Acceptance** — Measure peak RSS, execution time and output bytes on dense DAG/SCC, deep chains, many SCCs, very long paths and rationale, distinct/duplicate waivers, and oversized diagnostics. Assert count/byte threshold precedence at the boundary and that omitted errors remain counted.

### M2-RV-004 · Major · Output identity shapes permit impossible violations and waivers

**Affected** — report 0.2 diagnostic definitions; report/policies waiver arrays; M2 report identity paragraph; REQ-050/053/054/064, TST-025–029. **Decisions** — D06, D07, D14.

A checker instance emits `WAIVER_UNUSED` with outcome `waived`, rationale, mismatched rule identity and no `waiver_rule`. It validates. Edge diagnostics can lack an edge, artifact issues can carry one, and reasons or cycle details can appear on unrelated codes. The schema also accepts syntactically valid but unrelated witness nodes. The consumer may collapse two different violations or read a prohibited hygiene waiver as an approved exception.

**Resolution** — Specify closed code-specific shape variants, required/prohibited fields, machine key and locator relationships, and structural versus semantic checks. Require agreement of diagnostic code and rule key, source and artifact ID as appropriate, hygiene's full original waiver identity, applicable edge types, and member/edge/location/witness consistency. Preserve null locations where a declared artifact is absent. **Human arbitration** — No. **Acceptance** — Positive and negative fixtures across artifact, edge, hygiene, invariant, missing source and cycle diagnostics with exact IDs plus waived/error preservation.

### M2-RV-005 · Major · Waiver validation and persistence need an explicit semantic boundary

**Affected** — Policies “Waivers”, CLI config inspection, config 0.2 waiver items, ADR-007, risks catalogue, REQ-050–052, TST-025–027. **Decisions** — D06, D14, D16.

The schema accepts `APPROVED_REQUIREMENT_FROM_UNAPPROVED` with an `addresses` edge and duplicates with different rationales. The prose requires rejecting them. It also calls a present artifact of the wrong candidate type `rule_not_applicable`, alongside rejection of syntactically incompatible endpoint IDs. Under M1 canonical IDs encode the artifact type, so the two checks can overlap. A syntactically incompatible declaration must not become an inert unused waiver accepted by one command and rejected by another. Persistence also means a rationale such as “temporary draft parent” can suppress a recurrent violation after the artifact changes significantly. Stable matching is intentional. The existing risk records do not name that waiver-specific maintenance burden.

**Resolution** — Share a single declaration-validation contract across discovery and validation. Publish exact code-to-kind/endpoint tables, distinguish candidate-type syntax from resolvable membership, and define duplicate detection on the key independent of rationale. Preserve the existing semantic separation of waived versus passed. Document owner responsibility to review stale rationale and reappearance through Git. A declaration carries no authenticated approval. **Human arbitration** — No for the clarification and risk description. **Acceptance** — Assert identical invalid config outcomes for both commands, wrong **typed** IDs without available artifacts, whitespace-only rationale, precedence overlaps and a waivable recurrence whose substantive content and severity changed.

### M2-RV-006 · Major · Aggregate arrays and counters lack exact consumer invariants

**Affected** — Report policy results and truncation, report 0.2 and policies 0.1 schemas, REQ-053/060/064, TST-029/031. **Decisions** — D07, D17.

Fifteen copies of one result satisfy the current schema. Settings can be empty, absent for an applicable status or repeated. An arbitrary exported counter need not match array length. The prose does not fully specify when early counts for policy diagnostics count already evaluated work, nor the relationships between per-rule severity subtotals, waived totals and report-level counts when operations stop. A dashboard can undercount or double count while using only valid schema data.

**Resolution** — Require one result and one setting entry per policy when complete, actual status population based on intrinsic source status, one null-status setting for hygiene, and no duplicates. Define cross-field sums, count mapping, exact early-state scope and both commands' nullability. Use shape constraints for finite populations and semantic verification for arithmetic and cross-field joins. **Human arbitration** — No once RV-002's completion semantics are settled. **Acceptance** — Exact 15-rule golden counts, zero-population rows, deliberately corrupted duplicates and counter edits, and 1,001 errors plus waived/warning cases in shuffled input order.

### M2-RV-007 · Major · Policy inspection has an unresolved Git dependency and failure contract

**Affected** — CLI second and third paragraphs, Discovery reports, discovery schemas, UC-013/014, REQ-044/045/059, TST-020/021/030. **Decisions** — D08, D11.

Strict M1 Git provenance forces a resolved HEAD and worktree inspection for `policies`. A developer with valid config before the first commit cannot inspect settings. A stale or unsafe Git index can prevent a config-only workflow that otherwise needs no provenance. The schema allows null waivers on success, allows declared waivers on failure, and includes artifact-cycle diagnostics for `rules`. It is unclear what successful settings inspection guarantees about artifact-file reads performed by Git, or exactly which metadata survives failure.

**Resolution** — Choose whether policy discovery needs full Git provenance, and specify allowed reads and failure classes. A confined configuration-only command with explicitly absent provenance where unavailable meets early authoring needs. If Git remains mandatory, make the resolved-HEAD precondition visible and constrain provenance collection and metadata rules. Define exact code sets and shape for each command's failure. **Human arbitration** — Yes for Git dependency and the pre-first-commit workflow. **Acceptance** — Run outside Git, unborn Git, ordinary committed Git with malformed artifacts and unsupported checkout layout. Verify exit, stdout/stderr, nullability, allowed Git interactions and settings equivalence with validate.

### M2-RV-008 · Major · SCC restitution and canonical detail ordering are incomplete

**Affected** — Rules “Decomposition invariant”, Report “Truncation and resources”, report 0.2 diagnostic schema, REQ-015/060/062, TST-024/031/033. **Decisions** — D15, D17.

The witness tie-break is implementable, but member locations have no explicit array comparator or mapping to the base diagnostic's primary and related locations. With members A and B authored in files z and a respectively, ID order and M1 location order disagree. Either encoding could satisfy “locations correspond to members,” and diagnostic selection priority can depend on that choice. “One diagnostic per component” also needs to distinguish detection from restitution when there are more than 1,000 cyclic groups.

**Resolution** — Specify member-location order, primary location/artifact conventions, the closed witness sequence, and where group detail counts or truncation indicators live. State one detected diagnostic per SCC and cap behavior for exported diagnostics. Keep the witness tie-break if the owner accepts the visible shortest-then-lexicographic order. **Human arbitration** — No for deterministic mappings given the adopted restitution budget. **Acceptance** — Invert logical-path and ID order, create equal-length witnesses and overlapping/disjoint SCCs, then compare exactly ordered exports including >1,000 groups.

### M2-RV-009 · Major · Acceptance links leave interaction and boundary promises unverified

**Affected** — RSP-TST-019–033, verification strategy, REQ-013–015/044–064. **Decisions** — D01, D03, D05–D11, D14–D17.

Every M2 requirement has a test link, but major coverage remains at the level of general scenarios. For example, TST-031 mixes errors and waivers without forcing omission of a blocking diagnostic. With a single error, priority guarantees it is selected, so an implementation that computes outcome from retained entries can pass that setup. TST-032 assumes every proposed numeric limit can be reached without crossing another input limit first. Missing explicit assertions also affect negative machine payloads and recoverable failures.

**Resolution** — Adopt the per-requirement coverage increments above, especially fixture construction, expected typed fields/counts, process exits and resource prerequisites. Give M2 its own versioned acceptance strategy and capture evidence only from actual executions. **Human arbitration** — No after the contract decisions. **Acceptance** — Require distinct negative fixtures and mutations that detect aggregate-from-export bugs, phase confusion, wrong default activation and regressions at old version boundaries.

### M2-RV-010 · Major · The minimal-project acceptance oracle contradicts the lifecycle catalogue

**Affected** — TST-019, Rules “Lifecycle”, REQ-013/014/049/058, roadmap M2 acceptance. **Decisions** — D01, D02, D04.

TST-019 says a requirement-only project has no default policy warning. An approved child deriving from a draft parent has a default `APPROVED_REQUIREMENT_FROM_UNAPPROVED` warning even when requirements are the only type. An active requirement deriving from an obsolete requirement has an obsolete-reference warning. Neither configuration implies a completeness warning. Implementers could incorrectly add a global project-type gate to suppress intended guidance.

**Resolution** — Delimit the minimal fixture and claim to absent completeness context. Add the requirement-only lifecycle cases with explicit warnings and exit 0. If the owner intended no warnings under any requirements-only project composition, re-open the functional choice rather than adding a hidden gate. **Human arbitration** — No for aligning the acceptance fixture to the recorded nonblocking choice. **Acceptance** — Compare a standalone requirement, approved-to-draft child and a current-to-obsolete child under 0.1 and equivalent 0.2.

### M2-RV-011 · Major · Machine comparison and review workflows leave completeness implicit

**Affected** — UC-011/015/016, REQ-054/057/061/064, M2 report, ADR-006/007. **Decisions** — D06, D07, D10, D14, D17.

UC-011 describes invalid reports as graphless. UC-015 says a policy error blocks integration and still exports a graph, but comparison has no incomplete-data alternative. For example, a formerly visible violation can drop below the export threshold after unrelated warnings appear. An AI agent might mark it fixed. UC-016 describes proposal and detection, yet leaves the review response to stale justification or recurrence implicit.

**Resolution** — Specify consumer outcomes for invalid graphs versus complete policy failures, clipped/incomplete comparison, and waiver cleanup through Git. Preserve issue-level navigation for exported items and aggregate counts elsewhere. Make CI policy enforcement and M3 publication decisions explicit in their own workflow. **Human arbitration** — No. **Acceptance** — Demonstrate a policy-error graph and comparison across a move, true fix, reappearance and selection-boundary displacement. Verify reviewer can identify declared unused waivers and reasons where exported without parsing message text.

### M2-RV-012 · Minor · Discovery and validation arrays lack a total canonical ordering

**Affected** — Report final serialization paragraph, M1 Report canonical ordering, REQ-062/064, TST-033. **Decisions** — D07, D08, D14, D17.

M2 sorts settings by code, but does not order status rows within each setting, define all absent/nullable tuple comparisons, or specify the serialization used for “canonical details” in the diagnostic comparator. Two producers can order draft and approved differently while both sorting rule codes. This matters for byte-for-byte reproduction and clipping ties.

**Resolution** — Define inner status ordering, null/missing tuple ordering and canonical structured details, diagnostic category precedence, and config equality including override source. Reuse M1 canonical string/number encoding. **Human arbitration** — No. **Acceptance** — Exact golden bytes with reordered YAML maps, Unicode strings and ties under Linux/macOS/Windows with equal supported Git observations.

### M2-RV-013 · Minor · Rule discovery lacks an exact inventory of inherited check codes

**Affected** — Rules “Catalogue discovery”, M1 report diagnostic registry, rules 0.1 schema, REQ-044/059, TST-020. **Decisions** — D08, D13.

“All existing integrity check codes” does not classify `CONFIG_MISSING`, `PATH_UNSAFE` or `INPUT_DEPTH_LIMIT`, and the schema accepts an empty success catalogue. A tool can expose different inventories while plausibly interpreting project authorization and invalid configuration as integrity or input handling.

**Resolution** — Publish the intended category mapping, exact required population for this specification and allowed diagnostic codes for discovery failures. Distinguish tool-version catalogue evolution from output-schema version. **Human arbitration** — No for classifying the already-defined boundary. **Acceptance** — Compare exact codes and per-code metadata and reject duplicates, missing rows and operational failure codes masquerading as checks.

### M2-RV-014 · Minor · Responsibility for M2 boundary contracts is underspecified

**Affected** — components.yaml CMP-001–004 and IFC-001, architecture pipeline, REQ-045/046/053/056/063/064. **Decisions** — D03, D07, D08, D10.

The allocations are all resolvable but the component catalogue omits ownership of shared policy resolution and evaluation handoff. For example the CLI owns inspection, yet CMP-003 owns strict settings validation and CMP-004 consumes resolved data. Independently implemented defaults can diverge even with correct individual allocations.

**Resolution** — Document input dispatch and authority, common catalogue and settings definitions, and the state/count contract across evaluation and rendering. Include a distinct conformance assertion for each action in the compound resource and detection requirements. **Human arbitration** — No. **Acceptance** — Exercise validate and policies with identical normalized config and compare exact settings, waivers and error classification where the same stages ran.

### M2-RV-015 · Suggestion · Provide a short progressive-adoption example

**Affected** — Policies example, UC-013/016, examples/minimal, bootstrap BR-015. **Decisions** — D01, D02, D04, D06.

A small authoring example would help people understand why initial absence of an artifact family is allowed and why the first active use case can surface existing gaps. For example, a requirements-only repository may adopt origin guidance alongside its first use case and leave allocation off until there are real allocation targets.

**Resolution** — Consider one reviewable example showing default behavior, a lifecycle override and Git review of an exact exception. Keep configuration and links justified by the project. **Human arbitration** — No. **Acceptance** — Walk the example and compare the documented guidance with the expected report outcomes.

## Human decisions required

1. **M1 cutover authority.** Approve the exact approved M1 runtime obligations superseded in M2 and the version-specific acceptance boundary. RV-001.
2. **Completion and failure semantics.** Decide whether completion means full integrity and policy evaluation or completion of any terminal path, and when best-effort metadata and diagnostic counts are retained. RV-002.
3. **Resource envelope and input compatibility.** Decide the supported size envelope and whether existing large M1 projects may be rejected by new count caps. Choose how much SCC/detail data can be omitted and how to report such omissions. Confirm the deterministic witness convention as part of observable output. RV-003, RV-008.
4. **Inspection prerequisites.** Decide whether policy inspection requires Git and a resolved HEAD, including how the early authoring workflow should behave. RV-007.

## Recommendations in priority order

1. Resolve the four human decisions and record the precise M1 cutover, outcome matrix and resource/restitution contract.
2. Align input semantics, machine schemas, canonical identities, population/counter invariants and discovery command prerequisites with that contract.
3. Specify executable acceptance oracles for the old and new interfaces, including failure stages, clipping, typed identity and cross-platform trust/determinism.
4. Validate the resource budget empirically and re-run the independent checker with updated oracles before requesting approval.
5. Clarify responsibility and workflow descriptions and consider the progressive-adoption example.

## Residual risks and verification limits

The review covers the recorded functional decisions. The original collaboration transcript was outside the repository evidence. No M2 implementation was available to exercise any behavior. The M1-installed-package run verifies the exact M2 content tree with synthetic Git provenance and upstream modules supplied directly in isolation. It is not a full M1 acceptance or packaging run. Schema experiments are structural, and link checking covered relative file targets. Resource figures are serialization measurements and analytical bounds, without peak RSS, CPU time, portability, platform-specific confinement tests or M2-scale execution evidence. Normalized data, including rationale, remains untrusted text for future rendering. The present compatibility review does not certify later portal rendering, live Git races or concurrent project mutation.

## Final readiness recommendation

**NOT_READY_FOR_APPROVAL.** Human arbitration is needed on the M1 cutover, completion semantics, resource limits and policy discovery prerequisites. Correct the specification-level contradictions and tighten the machine semantics and acceptance oracles before establishing the implementation baseline.
