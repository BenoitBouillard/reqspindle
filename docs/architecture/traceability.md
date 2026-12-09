# Traceability conventions and relationship contract 0.1

This table is the authoritative endpoint vocabulary for artifact schema `0.1`. M1 validates all ten artifact types and applies these rules, including when a record represents verification or a baseline. Project-specific types and edges are outside the 0.1 format.

| Edge type | Allowed source type | Allowed target type | Meaning |
| --- | --- | --- | --- |
| `involves` | `use_case` | `actor` | The actor participates in the use case. |
| `addresses` | `requirement` | `use_case` | The requirement specifies behavior or a constraint needed by the use case. |
| `derives_from` | `requirement` | `requirement` | The source refines or decomposes the target parent requirement. |
| `allocated_to` | `requirement` | `component`, `interface` | The target owns a part of satisfying the requirement. |
| `connects` | `interface` | `component` | The component implements or consumes the interface as described by its contract. |
| `verifies` | `test_case` | `requirement` | The test case has acceptance criteria for the target requirement. |
| `executes` | `test_execution` | `test_case` | The execution records one observed run of the target test definition. |
| `documents` | `decision` | `requirement`, `component`, `interface` | The decision records rationale relevant to the target. |
| `mitigates` | `requirement` | `risk` | Satisfying the requirement reduces the risk as described by the artifacts. |

Author each edge once using a type and the exact target ID. No inferred transitive, reverse or roll-up edge is authored. The [report contract](m1-report.md) defines how reverse references point to canonical authored edges.

## M1 precedence

Identify declarations with a canonical ID even if the remaining metadata is invalid. A duplicate group produces one `DUPLICATE_ID`, spanning valid and invalid declarations. For record-level classification check, in order, recognized string type, applicable ID grammar, admitted namespace, then the remaining schema. Use the dedicated type, ID and namespace codes before the general structure code. Missing or non-string type is a structural error. A record with a recoverable but type-mismatched ID is an invalid declaration. A rejected envelope provides no declarations. Run edge validation for structurally valid, uniquely identified sources whose namespaces are admitted.

For each distinct, structurally shaped authored edge, report its first applicable issue in this order:

1. Unknown type → `RELATION_TYPE_UNKNOWN`.
2. Source type disallowed for that relationship → `RELATION_ENDPOINT_INVALID`.
3. Target ID equals the source ID → `RELATION_SELF_LINK`.
4. No declaration → `RELATION_TARGET_MISSING`. Multiple declarations → `RELATION_TARGET_AMBIGUOUS`. One invalid declaration → `RELATION_TARGET_INVALID`.
5. Target type disallowed → `RELATION_ENDPOINT_INVALID`.

Also report one `RELATION_DUPLICATE` per repeated (type, target) pair per source record, irrespective of individual edge validity. Test cases must author at least one distinct `verifies` pair and executions exactly one distinct `executes` pair. Check these counts by edge type and target ID after structural validation, before interpreting whether any edge resolves. Report `RELATION_CARDINALITY_INVALID` once per offending record. A malformed edge shape is an artifact schema error. These rules allow an explicit unknown-edge diagnostic for a test record that also lacks its required typed edge.

M1 accepts local links to complete obsolete artifacts. Policy diagnostics for such links, decomposition cycles and richer ownership semantics follow in later milestones. Allocation records responsibility, not inheritance of coverage or verification. Interface direction belongs in its prose unless a later structured query needs it.

## Later traceability behavior

Use explicit edges for matrices and approved-case coverage. Impact analysis selects types, directions and traversal depth, shows the path and avoids revisiting cycles. Suspect-link review compares endpoint content with a reviewed baseline and retains its reason and disposition. A file move alone does not make the edge suspect. Fingerprint fields and disposition storage remain decisions for M8.
