---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-013
    type: decision
    title: Collect declared local sources into one scoped engineering evaluation
    status: approved
    disposition: accepted
    description: Use an explicit federation of source-owned configurations and propagate collection scope and fact availability through one evaluator.
    relationships:
      - {type: documents, target: RSP-REQ-028}
      - {type: documents, target: RSP-REQ-029}
      - {type: documents, target: RSP-REQ-030}
      - {type: documents, target: RSP-CMP-002}
      - {type: documents, target: RSP-CMP-003}
      - {type: documents, target: RSP-IFC-001}
      - {type: documents, target: RSP-IFC-002}
---

## Context and proposal

Use the [federation contracts](../architecture/m5-federation.md) to implement the approved M5 decision scope. The integrator selects roots explicitly. Each checkout owns its namespace and engineering configuration. The evaluator distinguishes declared source selection, observed data, closed authoritative facts and unavailable facts. The CLI and portal project those same outcomes and source attributions. The [compatibility proposal](../architecture/m5-compatibility.md) scopes departures from released contracts.

## Alternatives and consequences

Centralizing artifact selectors and policies in the federation would duplicate source configuration and impair independent CI. Importing source graphs as already validated would hide cross-source integrity and policy obligations. Implicit discovery would broaden filesystem authority and allow dependency paths to change what an explicit integration run selects. Per-source portals would fragment identity and coverage. Explicit roots and a shared evaluator preserve source autonomy and unified facts at the cost of availability-aware reporting and combined input bounds.
