---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-008
    type: decision
    title: "Version M2 output and bound diagnostic restitution"
    status: approved
    disposition: accepted
    description: "Version M2 output and bound diagnostic restitution."
    relationships:
      - {type: documents, target: RSP-REQ-059}
      - {type: documents, target: RSP-REQ-060}
      - {type: documents, target: RSP-REQ-062}
---
## Context, proposal and consequences

Accept M1 inputs, emit only M2 reports, expose rules and policies separately. Separate evaluation from bounded diagnostic selection so warnings do not become blocking. Alternatives: mandatory migration, legacy output mode and unbounded diagnostics add cost. M1 historical contracts remain unchanged.

See the [M2 decision register](../planning/m2-decisions.md). Human approval of this specification is recorded in [M2 baseline approval](../reviews/m2-baseline-approval.md). Implementation acceptance remains pending.
