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

## Context
M3 adds static generation without changing evaluation semantics.

## Proposal
Use one evaluation execution and a read-only adapter, Python generator, pre-generated HTML and bundled modular TypeScript. Stage and verify output, expose independent eligibility. See M3-D16–D31, D40–D48 and [portal contract](../architecture/m3-portal.md). ADR-003 remains the normalized engineering graph foundation; its machine-readable engineering output is realized by the released M1/M2 report contracts. M3 introduces no independent public engineering graph format. IFC-002 is an internal immutable handoff, and IFC-003 is a versioned presentation contract, not another authoritative engineering graph API. CMP-004 owns restitution and CMP-007 owns rendering. See [normalized input](../architecture/m3-normalized-input.md).

## Alternatives and consequences
Reject duplicate evaluation, full SPA and backend; stronger packaging, safety and reproducibility obligations. Exact libraries and replacement mechanism remain open.
