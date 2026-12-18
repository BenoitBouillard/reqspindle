---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-009
    type: decision
    title: "Single-run static portal generation"
    status: approved
    disposition: accepted
    description: "Separate normalized input and deterministic self-contained interactive rendering."
    relationships:
      - {type: documents, target: RSP-CMP-007}
      - {type: documents, target: RSP-CMP-008}
      - {type: documents, target: RSP-IFC-002}
      - {type: documents, target: RSP-IFC-003}
---

Original approved decision preserved at `f923f8579c185fb8707a454774b288882520c8c9`. Revised under the [scope reduction](../planning/m3-scope-reduction.md), approved after combined review; see [renewed approval](../reviews/m3-reduced-approval.md).

## Revised proposal
Retain one evaluation and immutable handoff, Python generation, pre-generated HTML and local TypeScript, as defined in the [reduced portal contract](../architecture/m3-portal.md). Generate only into a new or empty safe destination; no managed replacement or resource collection. Existing M1/M2 engineering semantics remain unchanged.

## Owner-approved revision — 2026-12-11
JavaScript is required for portal consultation. Static hosting, local assets, stable routes, deterministic generation and offline use via local HTTP remain required. No no-script mode or progressive enhancement obligation. Existing fallback code may be removed incrementally; no SPA migration is mandated.

## M3.8 amendment — managed replacement and local preview
The M3.8 amendment supersedes the new-or-empty-only destination restriction in the revised proposal. Reuse the existing manifest/inventory verifier, confined destination primitives and staged full generation; allow replacement only for complete supported verified managed output. The rejected alternatives are unconditional deletion of output directories (unsafe), keeping new-directory-only output (unnecessary manual work), and a persistent transaction journal or incremental generator (disproportionate). An optional loopback-only preview command serves the same static pages and triggers full rebuilds when relevant local inputs change. The published portal remains independent of the preview runtime. See the [M3.8 decisions](../planning/m3-8-decisions.md) for precise scope and failure handling.

## Consequences
No required backend, duplicate evaluation or workspace runtime. Stable routes and fixed-environment repeatability remain required. Verified managed replacement is supported without restoring the former native recovery protocol.
