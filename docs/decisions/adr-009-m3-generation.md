---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-009
    type: decision
    title: "Single-run static portal generation"
    status: draft
    disposition: proposed
    description: "Separate normalized input and deterministic hybrid rendering."
    relationships:
      - {type: documents, target: RSP-CMP-007}
      - {type: documents, target: RSP-CMP-008}
      - {type: documents, target: RSP-IFC-002}
      - {type: documents, target: RSP-IFC-003}
---

## Context
M3 adds static generation without changing evaluation semantics.

## Proposal
Use one evaluation execution and a read-only adapter, Python generator, pre-generated HTML and bundled modular TypeScript. Stage and verify output, expose independent eligibility. See M3-D16–D31 and [portal contract](../architecture/m3-portal.md).

## Alternatives and consequences
Reject duplicate evaluation, full SPA and backend; stronger packaging, safety and reproducibility obligations. Exact libraries and replacement mechanism remain open.
