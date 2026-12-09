---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-002
    type: decision
    title: Store typed outgoing relationships and derive incoming links
    status: approved
    disposition: accepted
    description: Use collection-wide stable IDs for edge targets and derive incoming adjacency during collection.
    relationships:
      - type: documents
        target: RSP-CMP-003
---
## Context

Artifacts can move across paths or repositories while continuing to represent the same requirement or design entity.

## Proposal

Author typed edges once, at their source. Validate both endpoint types and use stable IDs for lookup. Derive incoming links and matrices from the resolved graph. Use in-memory indexes for the initial implementation.

## Alternatives and consequences

Path-based links bind identity to layout. Storing both directions helps path-local browsing but introduces redundant data to reconcile. ID-based links depend on namespace ownership and a global duplicate check. Consider a graph library only if later traversal needs justify it.

## M1 refinement

Treat the relationship table for artifact schema 0.1 as the authority for supported types, endpoints and diagnostic precedence. Retain all ten artifact types in the graph and compute reverse references into their canonical authored edges. Report unresolved, ambiguous and invalid targets explicitly. Defer cross-source graph assembly, richer relationship semantics and decomposition cycle detection to their planned milestones.
