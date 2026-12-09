---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-007
    type: decision
    title: "Resolve versioned policies and stable waivers"
    status: approved
    disposition: accepted
    description: "Resolve versioned policies and stable waivers."
    relationships:
      - {type: documents, target: RSP-REQ-014}
      - {type: documents, target: RSP-REQ-046}
      - {type: documents, target: RSP-REQ-050}
      - {type: documents, target: RSP-REQ-052}
---
## Context, proposal and consequences

Use built-in rules and explicit YAML overrides, with context-aware defaults and exact justified waivers. Git owns review; no executable rules or approval engine. Alternatives: unconditional checks, expression language and revision-bound waivers add friction or complexity.

See the [M2 decision register](../planning/m2-decisions.md). Human approval of this specification is recorded in [M2 baseline approval](../reviews/m2-baseline-approval.md). Implementation acceptance remains pending.
