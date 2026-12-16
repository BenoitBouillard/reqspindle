---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-014
    type: decision
    title: Treat declared engineering documents as evaluated facts with document-aware output versions
    status: approved
    disposition: accepted
    description: Resolve item-declared Markdown documents once in the evaluator, project them into the portal, and version only the outputs of runs that use document declarations.
    relationships:
      - {type: documents, target: RSP-REQ-345}
      - {type: documents, target: RSP-REQ-347}
      - {type: documents, target: RSP-REQ-352}
      - {type: documents, target: RSP-REQ-354}
      - {type: documents, target: RSP-REQ-297}
      - {type: documents, target: RSP-CMP-002}
      - {type: documents, target: RSP-CMP-007}
---

## Context and proposal

M3.4 adds an optional `documents` field (artifact schema 0.3) whose references must be checked by both `validate` and `build`, rendered in the portal and bound into publication provenance. Every released machine-readable contract that carries artifact records, diagnostics or the rule catalogue uses closed vocabularies. See the [M3.4 design contracts](../architecture/m3-4-documents.md).

Proposal: the evaluator resolves and reads declared documents once, after a valid graph, inside each declaring source's confined root, and records reference states, fixed-severity warnings and document bytes as evaluation facts. The generator renders only those facts (RSP-REQ-083). Runs whose graph contains a record with `documents` emit successor versions of the report, build result, normalized input, generation proof, portal data and manifest; all other runs keep the released versions unchanged. Two non-configurable document warning rules join the rule catalogue of document-aware generator input; the context-free `rules` command keeps rules 0.3 unchanged.

## Alternatives and consequences

Unconditionally versioning every output would break consumers of projects that never use documents and contradict the released-format retention established by M5. Stripping `documents` from machine-readable outputs would silently lose authored facts and could not represent the new warnings. Configurable document policies were excluded by the approved fixed-severity decision. A second document read during rendering would break the single-evaluation contract and introduce a time-of-check gap. The chosen approach adds successor schemas composed from released definitions and a version-selection rule in each emitter; consumers of document-aware projects must accept the successor versions.
