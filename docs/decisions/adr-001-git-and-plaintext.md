---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-001
    type: decision
    title: Use Git and structured plaintext as the source of truth
    status: approved
    disposition: accepted
    description: Store versioned artifact metadata in YAML and allow Markdown for long-form records.
    relationships:
      - type: documents
        target: RSP-CMP-002
---
## Context

The same artifacts must support code review, local authoring, automation and reproduction from source revisions.

## Proposal

Use Git checkouts, YAML bundles and Markdown with structured YAML front matter. Give each format contract an explicit version. Use JSON Schema for structural validation and Python rules for project-level semantics.

## Alternatives and consequences

A database or hosted authoring service offers richer concurrent editing but adds a second source of truth. JSON alone is suitable for interchange but less convenient for long narrative artifacts. Structured text supports diff review and offline use. The tool must handle malformed files, identify locations and preserve earlier supported contracts through schema changes.

## M1 refinement

Target one installable Python package for Python 3.11 or later across macOS and Linux. Windows was in the historical target scope before the [M4 platform amendment](../reviews/m4-windows-platform-scope-approval.md). Use a strict UTF-8 input profile and bundled offline schemas for exact version 0.1. Authorize a single local Git root at invocation and enforce the path and resource rules in the local input contract. Treat artifact contents as data throughout validation. Reuse established libraries where they satisfy the contract. Artifact, report and product versioning are independent.
