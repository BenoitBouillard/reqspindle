---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-003
    type: decision
    title: Generate a portable static engineering portal
    status: draft
    disposition: proposed
    description: Render normalized collection data to static HTML and locally served assets.
    relationships:
      - type: documents
        target: RSP-CMP-004
---
## Context

Projects need local and CI generation with deployment to standard static hosts.

## Proposal

Generate the portal with Python templates, CSS and browser JavaScript. Keep the validation report and collection graph available as versioned machine-readable outputs. Use relative content and asset paths.

## Alternatives and consequences

A persistent backend or a JavaScript build framework could enable additional interactive workflows but adds operational and build requirements. Static delivery simplifies hosting and reproducibility. Client payload size, accessible navigation and safe Markdown rendering need evaluation before M3.

## M1 refinement

The M1 delivery interface is the versioned text/JSON validator. Static rendering, sanitization and publication are later milestones. Keep the normalized records and graph independent of any renderer or JavaScript framework. Define release build provenance before pinning output to released baselines.
