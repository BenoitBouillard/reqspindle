# M2 rule catalogue (draft normative contract)

Applies after M1 parsing, schema, identity and edge checks succeed. M1 structural invariants remain mandatory; operational diagnostics are not policies. Rule codes are case-sensitive. Built-in policies are data-independent definitions, not executable repository extensions.

## Decomposition invariant

DECOMPOSITION_CYCLE is an error, never configurable or waivable. Consider all requirements and resolved derives_from edges, including obsolete records. Multiple parents and shared ancestors are legal. Detect one diagnostic for each maximal strongly connected component of size greater than one. Direct self-links remain M1 RELATION_SELF_LINK; skip cycle analysis on structurally invalid input. Before restitution limits, list all members in ID order, all internal edges in source/type/target order, and member logical locations in member-ID order. Primary artifact/location are those of the least member ID; related locations follow remaining member IDs (not path order). See report contract for counted omission. Witness: start at the least member ID and choose a shortest nonempty directed return path, breaking ties by lexicographic ID sequence. No enumeration of elementary cycles. Outside dependents are excluded. A cycle prevents policy evaluation and graph export.

## Completeness

One candidate per artifact of the indicated type, all statuses. A pass requires at least one resolved direct edge of the indicated kind whose other endpoint is non-obsolete. No inferred transitive satisfaction. Context is collection-wide presence of at least one non-obsolete artifact of any listed contextual type. For REQUIREMENT_WITHOUT_ORIGIN, a non-obsolete parent is sufficient for satisfaction but does not activate the default; the context is use cases only.

| Code | Candidate type | Edge direction | Edge kind | Context types | Defaults draft / in_review / approved / obsolete |
|---|---|---|---|---|---|
| ACTOR_UNUSED | actor | incoming | involves | use_case | off / warning / warning / off |
| USE_CASE_WITHOUT_ACTOR | use_case | outgoing | involves | actor | off / warning / warning / off |
| USE_CASE_WITHOUT_REQUIREMENT | use_case | incoming | addresses | requirement | off / warning / warning / off |
| REQUIREMENT_WITHOUT_ORIGIN | requirement | outgoing | addresses OR derives_from | use_case | off / warning / warning / off |
| REQUIREMENT_WITHOUT_ALLOCATION | requirement | outgoing | allocated_to | component OR interface | off / warning / warning / off |
| COMPONENT_UNUSED | component | incoming | allocated_to OR connects | requirement OR interface | off / off / off / off |
| INTERFACE_WITHOUT_COMPONENT | interface | outgoing | connects | component | off / warning / warning / off |
| INTERFACE_WITHOUT_REQUIREMENT | interface | incoming | allocated_to | requirement | off / off / off / off |
| RISK_WITHOUT_MITIGATION | risk | incoming | mitigates | requirement | off / off / off / off |
| DECISION_WITHOUT_SUBJECT | decision | outgoing | documents | requirement OR component OR interface | off / off / off / off |

## Lifecycle

One candidate per resolved edge of the specified kind. The controlled status is the source status. The intrinsic domain cannot be overridden. No contextual activation gate.

| Code | Candidate edges | Intrinsic applicability | Violation condition | Default severity |
|---|---|---|---|---|
| ACTIVE_ARTIFACT_REFERENCES_OBSOLETE | all | source non-obsolete | target obsolete | warning |
| APPROVED_REQUIREMENT_FROM_UNAPPROVED | derives_from | source approved, target non-obsolete | target draft or in_review | warning |
| APPROVED_REQUIREMENT_UNAPPROVED_ALLOCATION | allocated_to | source approved, target non-obsolete | target draft or in_review | off |
| APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE | addresses | source approved, target non-obsolete | target draft or in_review | warning |

## Waiver hygiene

WAIVER_UNUSED has one candidate per declared waiver, no lifecycle or context gate, global severity only, default warning, not waivable. Evaluate after all other policies. Pass if the waiver matched a violation; otherwise violate unless disabled. Report the exact unused reason using the precedence in [m2-policies.md](m2-policies.md).

## Catalogue discovery

Each rule entry identifies code, title, explanation, category, candidate unit, intrinsic applicability, contextual activation, default settings, allowed configuration and waiver capabilities. The exact catalogue consists of the sixteen new rules and the following 27 inherited mandatory checks (configuration/input checks are classified as integrity for discovery, not necessarily as evaluated graph integrity):

- Project/configuration: CONFIG_MISSING, CONFIG_INVALID, CONFIG_VERSION_UNSUPPORTED, SOURCE_COUNT_UNSUPPORTED, PATH_UNSAFE, NO_ARTIFACTS.
- File/document: INPUT_ENCODING_INVALID, YAML_INVALID, MARKDOWN_INVALID, ARTIFACT_VERSION_UNSUPPORTED.
- Artifact: ARTIFACT_SCHEMA_INVALID, ARTIFACT_TYPE_UNKNOWN, ARTIFACT_ID_INVALID, NAMESPACE_NOT_ALLOWED, DUPLICATE_ID.
- Relationship: RELATION_TYPE_UNKNOWN, RELATION_ENDPOINT_INVALID, RELATION_TARGET_MISSING, RELATION_TARGET_AMBIGUOUS, RELATION_TARGET_INVALID, RELATION_SELF_LINK, RELATION_DUPLICATE, RELATION_CARDINALITY_INVALID.
- Input bounds: INPUT_FILE_LIMIT, INPUT_COUNT_LIMIT, INPUT_TOTAL_LIMIT, INPUT_DEPTH_LIMIT.

This explicit list contains 27 inherited codes (total catalogue size is 43). Project/file/artifact/relationship units follow the groups above; input bounds use file for file/depth and project for count/total. DUPLICATE_ID uses artifact, DECOMPOSITION_CYCLE group. All integrity entries have global error default, no context, no overrides or waivers. Operational codes and retired DIAGNOSTIC_LIMIT are excluded. Rules are built into the installed tool. Documentation and CLI must agree. No qualitative language checks, custom rules, coverage assessment, evidence applicability or historical approval enforcement in M2.

Machine-readable catalogue metadata is exact: integrity category uses units listed above, configurable=false, by_status=false, waivable=false, defaults exactly one null-status built_in error with bypass_context=false. Completeness category/unit artifact, all three capabilities true; defaults four rows in lifecycle order with severity from completeness table. Lifecycle category/unit relationship, all three capabilities true; default rows only intrinsically possible source statuses (three for obsolete-reference, approved for others), severity from lifecycle table. Hygiene category waiver/unit waiver, configurable=true, by_status=false, waivable=false, defaults exactly one null-status built_in warning. All default rows have origin built_in and bypass_context=false. Effective rows obey report contract; textual applicability and context predicates must agree with rule tables. Exact metadata and defaults are acceptance oracles.
