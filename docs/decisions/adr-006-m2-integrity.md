---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-006
    type: decision
    title: "Separate integrity from policy compliance"
    status: approved
    disposition: accepted
    description: "Separate integrity from policy compliance."
    relationships:
      - {type: documents, target: RSP-REQ-015}
      - {type: documents, target: RSP-REQ-047}
      - {type: documents, target: RSP-REQ-055}
      - {type: documents, target: RSP-REQ-057}
---
## Context, proposal and consequences

Mandatory integrity checks protect graph consumers; configurable policies enforce project-specific engineering practice. Export a full graph after complete integrity-valid validation even when policy errors block CI. Reject partial graphs. Alternatives: gate graph on all errors or export partial data; both impede safe consumption.

See the [M2 decision register](../planning/m2-decisions.md). Human approval of this specification is recorded in [M2 baseline approval](../reviews/m2-baseline-approval.md). Implementation acceptance remains pending.
