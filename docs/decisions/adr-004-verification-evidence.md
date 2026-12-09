---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-004
    type: decision
    title: Keep planned verification separate from test executions
    status: draft
    disposition: proposed
    description: Derive requirement coverage from test definitions and evaluate verification from applicable execution evidence.
    relationships:
      - type: documents
        target: RSP-CMP-005
---
## Context

A linked test definition gives planned coverage. An observed outcome applies only to the configurations and revisions supported by the evidence.

## Proposal

Give test definitions and executions distinct IDs. Link executions to their test definitions and record outcomes, versioned configurations and evidence references. Use the same evidence assessment for automated and manual outcomes.

## Alternatives and consequences

A pass flag on a requirement or test case would obscure historical and configuration-specific results. Separate executions support auditability and expose missing or stale evidence. The team must agree on applicability, trust and retention before introducing result import.

## M1 refinement

Collect and structurally validate test definitions and executions, including date-time and URI syntax. Keep execution outcomes and evidence references as inert data. Coverage policy, evidence applicability, hardware context, result import and source-annotation adapters remain later work. Future adapters should emit normalized records and preserve one authoritative location for each verification edge.
