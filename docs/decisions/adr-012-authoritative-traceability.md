---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-012
    type: decision
    title: Derive traceability from one authoritative resolved graph
    status: approved
    disposition: accepted
    description: Project planned coverage and explicit relationship matrices from authoritative graph facts shared by the CLI and Engineering Portal.
    relationships:
      - {type: documents, target: RSP-REQ-228}
      - {type: documents, target: RSP-REQ-230}
      - {type: documents, target: RSP-REQ-239}
      - {type: documents, target: RSP-REQ-244}
      - {type: documents, target: RSP-CMP-003}
      - {type: documents, target: RSP-IFC-002}
---
## Context

M4-D01–D03 and D06–D10 require reusable planned coverage, policy independence, typed matrix projections and artifact-centred consultation. The CLI must consult a complete graph even on policy rejection. The static portal has an existing authoritative evaluation boundary and publishes versioned data.

## Proposed decision

Use one resolved graph and an authoritative coverage projection. Policy consumes direct eligibility facts. CLI and portal consume equivalent matrix facts; the browser can filter, sort and aggregate committed facts. Source references are inert data and executions never enter coverage evaluation. Preserve explicit edges; keep descendant coverage informational and separately scoped.

## Scoped transition proposed for M4

Adopt the exact version and compatibility boundaries in the [scoped transition](../architecture/m4-compatibility.md). It proposes superseding the M2 output version/population clauses and the M3 coverage exclusion only for the authorised M4 coverage and traceability behavior. It also replaces incompatible normalized and generation inputs and the build-result diagnostic vocabulary. The authoritative unused reason extends waiver usage only for the new coverage rule and remains bound to its declaration key in the proof and portal. REQ-090 and the reduced M3 publication policies retain their existing scope. Build still requires a new or empty destination, and verification of historical output confers no write authority. Keep historical artifacts and output readers bound to their published formats. No approval or historical ADR disposition change follows from this proposal.

## Alternatives and consequences

Independent CLI and browser evaluation would make eligibility, diagnostic clipping and graph availability prone to drift. Deriving coverage from emitted policy diagnostics would lose facts for disabled, waived or clipped candidates. Inherited coverage would hide the parent's direct verification obligation. A shared projection needs explicit versioning and consistency checks at presentation and export boundaries. It preserves current source and publication authority. Execution applicability remains the subject of draft RSP-ADR-004.

See the [draft contracts](../architecture/m4-traceability.md) and [functional decisions](../planning/m4-decisions.md).
