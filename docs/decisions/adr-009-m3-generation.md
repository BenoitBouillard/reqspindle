---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-009
    type: decision
    title: "Single-run static portal generation"
    status: approved
    disposition: accepted
    description: "Separate normalized input and deterministic hybrid rendering."
    relationships:
      - {type: documents, target: RSP-CMP-007}
      - {type: documents, target: RSP-CMP-008}
      - {type: documents, target: RSP-IFC-002}
      - {type: documents, target: RSP-IFC-003}
---

Original approved decision preserved at `f923f8579c185fb8707a454774b288882520c8c9`. Revised under the [scope reduction](../planning/m3-scope-reduction.md), approved after combined review; see [renewed approval](../reviews/m3-reduced-approval.md).

## Revised proposal
Retain one evaluation and immutable handoff, Python generation, pre-generated HTML and local TypeScript, as defined in the [reduced portal contract](../architecture/m3-portal.md). Generate only into a new or empty safe destination; no managed replacement or resource collection. Existing M1/M2 engineering semantics remain unchanged.

## Consequences
No backend, duplicate evaluation or workspace runtime. Stable routes and fixed-environment repeatability remain required. Ordinary non-destructive output handling replaces the former native recovery protocol.
