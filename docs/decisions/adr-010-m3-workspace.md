---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-010
    type: decision
    title: "Independent local personal workspace"
    status: approved
    disposition: accepted
    description: "Keep personal review and exchange outside engineering authority."
    relationships:
      - {type: documents, target: RSP-CMP-009}
      - {type: documents, target: RSP-IFC-004}
---

## Context
Stakeholders without Git access need to contribute.

## Proposal
Versioned local personal model, transactional browser storage, explicit JSON exchange and Markdown handoffs, stable target references and bounded context. See M3-D02 and D35–D39, D41, D48–D51 and [workspace contract](../architecture/m3-workspace.md).

## Alternatives and consequences
Reject comment-only and centralized change management. Local storage can be lost; backup and conflict handling required. No authenticated authorship or automatic Git changes. IndexedDB is a candidate, not an accepted implementation choice.

The detailed workspace, context and feedback contracts define the origin trust boundary, immutable exchanged revisions and transaction behavior; no authenticated identity or automatic synchronization is implied.
