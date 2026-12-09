---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-005
    type: decision
    title: Validate one authorized local Git project
    status: approved
    disposition: accepted
    description: Define the default local command, versioned report interface and trusted input boundary.
    relationships:
      - {type: documents, target: RSP-CMP-001}
      - {type: documents, target: RSP-CMP-002}
      - {type: documents, target: RSP-IFC-001}
---
## Context

The bootstrap review identified three blockers in the M1 vocabulary, CLI contract and filesystem trust boundary.

## Proposal

Provide one installed validation command with text and versioned JSON formats. Accept a single explicitly authorized project directory or the invocation directory. Apply the bundled 0.1 structural and relationship contracts across all ten artifact types. Publish a normalized graph only on success, with incoming references that point to authored edges. Bound filesystem access, parsing and diagnostics. Inspect Git noninteractively, offline and without repository-supplied executable behavior.

## Alternatives and consequences

A CLI that accepts arbitrary source roots from repository configuration is convenient for system projects but expands the trust boundary before authorization is designed. Reconstructing released checkouts or providing a partial graph adds semantics clients would have to depend on. A single-root validator limits that commitment and leaves multi-source authorization and release provenance to their milestones. Platforms need separate filesystem and installed-package acceptance cases.
