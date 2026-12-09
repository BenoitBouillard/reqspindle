# M2 first review resolution (draft)

Review: [review/m2 at 1c1119e](https://github.com/BenoitBouillard/reqspindle/blob/1c1119e42c90ad2cd6e1c3a5ba10d3dcb65e775e/docs/reviews/m2-specification-review.md). Owner choices D18–D21 are recorded in [decision register](../planning/m2-decisions.md). No approval or implementation authorization. All dispositions below are proposed corrected, pending independent re-review; no finding is closed.

| Finding | Resolution in this revision | Verification target |
|---|---|---|
| RV-001 | Explicit [transition](../architecture/m2-transition.md), version-specific successor obligations and tests | TST-024,028,030,031 |
| RV-002 | Exhaustive report matrix, full vs partial engineering evaluation, retained facts, recoverable and transport failures; schema conditions | TST-028,030,032 |
| RV-003 | Remove extra input count caps; preserve M1 bounds; count and byte diagnostic budgets, explicit detail omissions, no partial essential data | TST-031,032; empirical RSS/time/output pending implementation |
| RV-004 | Typed declaration and diagnostic identities, code-specific constraints, semantic joins and closed hygiene shape | TST-025–030 |
| RV-005 | Shared declaration semantics, exact endpoints, duplicate identity regardless of rationale, owner review and recurrence | TST-025–027 |
| RV-006 | Exact finite policy populations and status rows, arithmetic and partial count semantics | TST-029,031 |
| RV-007 | Git-independent policies with confined config access, no sources, failure codes | TST-021,030 |
| RV-008 | Detected SCC vs exported diagnostic, deterministic witness and locations, explicit detail budgets | TST-024,031,033 |
| RV-009 | Expanded positive/negative/interactions/boundary acceptance assertions | TST-019–033 |
| RV-010 | Standalone minimal fixture plus requirement-only lifecycle warnings | TST-019 |
| RV-011 | Version-aware graph consumption, incomplete comparison and waiver maintenance | UC-011,013–016; TST-025,028,029 |
| RV-012 | Canonical priority, status/identity/detail ordering | TST-033 |
| RV-013 | Exact 43-code discovery inventory and exclusions | TST-020 |
| RV-014 | Shared catalogue/config and stage handoff responsibilities | CMP-001–004, IFC-001, TST-021,029 |
| RV-015 | Progressive adoption example in policy contract | TST-019,022,025 |

## Remaining verification and review points

This is a specification revision, not executed M2 verification. Independently validate schemas and offline references, positive and negative instances, arithmetic/identity semantic constraints, actual artifact collection, historical preservation, and each acceptance oracle. Inspect the newly specified detail-reduction order, oversized essential-only diagnostic omission, applicable status population and catalogue classification. The owner selected the budgets, not a particular reduction algorithm; these draft clarifications must be reviewed. Stress testing of supported input extremes, memory/time and output size remains an implementation acceptance activity; no measured capacity is asserted. The old review checker intentionally reproduces old defects and needs revised oracles on a separate review branch. Do not mark requirements approved or close findings based solely on this document.
