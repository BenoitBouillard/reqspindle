# M3.5 — Project documents: architecture and design contracts

Status: design proposal prepared under the [M3.5 integrated delivery authorization](../reviews/m3-5-implementation-authorization.md) at starting revision `46c5e5364bcae5665c9d3d6d890cf946e5d3ddf9`. It is not an owner approval; a consolidated independent review of design, implementation and evidence precedes owner acceptance. The governing contract is the approved specification: amended RSP-REQ-345/346/347/348/350, unchanged RSP-REQ-349/351–354, extended RSP-TST-325/326/327/329/330/331/332 and unchanged RSP-TST-328, with the [functional decisions](../planning/m3-5-decisions.md) M3.5-D01–D10 and retained obligations D1–D4 of the [specification approval](../reviews/m3-5-specification-approval.md).

M3.5 extends the released M3.4 pipeline described in the [M3.4 design contracts](m3-4-documents.md) and [RSP-ADR-014](../decisions/adr-014-engineering-documents.md). Everything stated there remains applicable unless amended below. No new engineering artifact (requirement, test, component or ADR) is created: the owner excluded new IDs, and the decisions below are recorded here with their rationale and alternatives as an extension of ADR-014's accepted decision (D09: no new kind, lifecycle, relationship, graph, coverage or policy impact).

## 1. Solution outline

A configuration declaration is a second producer of the same document-selection facts. The evaluator reads the root configuration's `documents` list, resolves it with the existing grammar from the repository root, and feeds it into the single M3.4 document stage ahead of artifact declarations. Files, budgets, warnings, provenance, rendering, catalogue and search are shared. The portal adds two projections of facts it already receives: a Project Documents overview section and a project identification on document pages.

| Concern | Reused | M3.5 addition |
| --- | --- | --- |
| Configuration dispatch | `configuration.decode_common`, closed per-version vocabularies, `CONFIG_INVALID` | Configuration 0.5 (C1) |
| Resolution, confinement, limits | `documents.parse_reference`, `_read`, `FILE_LIMIT/TOTAL_LIMIT/COUNT_LIMIT` | Root-relative declaring path; fragment prohibition (C2, C3) |
| Diagnostics | `DOCUMENT_REFERENCE_INVALID`, fixed rule catalogue | Attribution to the configuration location without artifact ID (C4) |
| Version selection | M3.4 document-aware successors | Project-document tier (C5, C6) |
| Generator handoff and proof | `documents` member, `validate_documents`, `proof_documents` | `project` declarations and configuration reference rows (C7) |
| Portal | Catalogue, document pages, search, media, publication | Overview section, page identification (C8) |

Affected components: RSP-CMP-002 (collection and validation), RSP-CMP-003 (configuration), RSP-CMP-007 (generation), RSP-CMP-008 (consultation), RSP-CMP-001 (guide delivery).

## 2. Design decisions

### C1 — Configuration 0.5 and dispatch (obligation D1; REQ-345, REQ-255/256)

`schemas/config-0.5.schema.json` is configuration 0.4 with `config_version: "0.5"` and one optional root property in the `standalone` and `federated-source` contexts:

```yaml
config_version: "0.5"
context: standalone          # or federated-source
documents:
  - docs/engineering-process.md
  - docs/system-scope.md
```

- **Structure.** `documents` is an array of unique strings, each 1–1024 characters with a non-whitespace character (the artifact `documentReference` item contract). Any other shape, a repeated exact string or the key in a `federated-project` configuration is a malformed configuration: existing `CONFIG_INVALID` with its unchanged failure semantics (no evaluation; `validate` and `policies` exit 1, `build` exit 2; source `invalid_input` in a federation). The key remains unknown, hence `CONFIG_INVALID`, in configurations 0.1–0.4, whose schemas and contracts are unchanged (no reinterpretation or silent migration).
- **Dispatch.** `decode_common` validates 0.5 with the 0.5 `common` definition exactly as 0.4. `resolve_engineering` removes `portal`, `context` and `documents` before the unchanged 0.2 engineering validation and carries `documents` (a tuple, or `None` when absent) in `ResolvedConfiguration.documents`. Policy, waiver, source and portal-option handling is identical to 0.4.
- **Federation.** Admission is unchanged: a member must have context `federated-source`, which only 0.4 and 0.5 express, so legacy 0.1–0.3 standalone configurations never become members. A `federated-project` integration configuration may be 0.4 or 0.5 and its sources may mix 0.4 and 0.5 freely; only each source's own configuration may declare documents. Declarations do not cross repositories.
- **Other commands.** `policies` and `next-id` accept 0.5 through the same dispatch; `init` keeps writing 0.1; `reqspindle rules` is context-free and unchanged.

*Alternatives rejected:* extending 0.4 in place (violates the closed released vocabulary and REQ-297); a separate declaration file (excluded by D01); permitting the key in the integration configuration (excluded by D03).

### C2 — Grammar and resolution (REQ-346, REQ-347)

A configuration reference uses the M3.4 grammar unchanged, evaluated with the declaring path `reqspindle.yaml`, so paths are resolved from the repository root; `..` segments are permitted while the normalized result stays inside the source. Any `#` makes the reference an invalid target (reason `invalid`), even with an empty fragment, because configuration declarations select whole documents. The identity remains `(source key, normalized path)`; configuration and artifact declarations of the same identity share one file read and one catalogue entry.

### C3 — Order and shared budgets (REQ-346, REQ-353; obligation D3)

One document stage per run evaluates, in this deterministic order: configuration declarations of each evaluated source in source-key order and authored order, then artifact declarations in identifier and authored order. The existing per-document (1 MiB), aggregate (16 MiB) and count (1,000) budgets are consumed once per identity in that order; there is no second budget. Configuration first gives the project-level selection priority when a budget is exhausted, and is independent of artifact identifiers. Operational read failures keep `INPUT_UNREADABLE` (exit 2).

The stage runs, as before, only on a valid complete graph (standalone) or the authoritative/observed graph (federation, integrity valid). It runs when the graph declares documents or an evaluated source configuration contains the `documents` key. In a federation only sources whose configuration was loaded and whose root is bound contribute declarations.

### C4 — Diagnostics without artifact attribution (REQ-347; obligation D2)

Configuration warnings use the existing fixed codes and reasons: `DOCUMENT_REFERENCE_INVALID` with `invalid`, `outside_source`, `unsafe`, `missing`, `limit` or `encoding`. `DOCUMENT_SECTION_MISSING` cannot arise. Each carries `artifact_id: null`, `location: {source, path: "reqspindle.yaml"}` and `document: {reference, reason}`; its stable identity is (code, null, location, reference). Severity stays fixed warning, non-configurable and non-waivable: policy and waiver vocabularies accept only policy codes (waivers also require an artifact), so attempts remain `CONFIG_INVALID`. Warnings count in summaries and restitution ordering like other warnings, never affect exit codes, integrity, policy compliance, graph, matrices or coverage.

### C5 — Version selection (REQ-297, REQ-083; obligation D2)

A run with evaluated document facts belongs to one of two document tiers:

- **Project tier** when at least one evaluated source configuration contains `documents`, including an explicitly empty list. Rationale: the selection must depend on declarations, not on whether a warning happened to occur, and an empty list is an explicit opt-in that exercises the new contract.
- **Artifact tier** (M3.4) otherwise, when only artifact records declare documents.

Runs without evaluated facts keep the released pre-M3.4 versions. Runs of the artifact tier keep the released v0.5.2 (M3.4) versions byte-for-byte; only project-tier runs use the successors below.

### C6 — Output contracts

| Contract | Pre-M3.4 | Artifact tier (released) | Project tier standalone | Project tier federated |
| --- | --- | --- | --- | --- |
| Configuration input | 0.1–0.4 | 0.1–0.4 | 0.5 | 0.5 (sources); 0.4/0.5 (project) |
| `validate` report | 0.3 / 0.4 | 0.5 / 0.6 | **0.7** | **0.8** |
| `build` result | 0.2 / 0.3 | 0.4 / 0.5 | **0.6** | **0.7** |
| Normalized generator input | 2 / 3 | 4 / 5 | **6** | **7** |
| Generation proof | v2 / v3 | v4 / v5 | **`reqspindle-generation-v6`** (identities-6) | **`reqspindle-generation-v7`** (identities-7) |
| Portal data | 0.2 / 0.3 | 0.4 / 0.5 | **0.6** | **0.7** |
| Portal manifest | 0.1 / 0.2 | 0.3 / 0.4 | 0.3 (unchanged) | 0.4 (unchanged) |

Successors compose the M3.4 schemas by reference and override only the diagnostic (artifact ID `null` permitted solely for a configuration-located document diagnostic) and the `documents` member (C7). The manifest's `documents` member lists files with an unchanged shape, so manifest versions are unchanged; the proof domain identifies the tier. The browser accepts portal data 0.1–0.7. `rules` 0.3, `policies` 0.2/0.3, traceability, `next-id` 0.1 and artifact schemas 0.1–0.3 are unchanged. A `scripts/m35_derive_schemas.py` helper documents the derivation; committed schemas are authoritative and released schema files are not edited.

### C7 — Generator handoff and proof (REQ-354; obligations D2, D3)

The project-tier `documents` member is `{files, references, project}`:

- `project`: one entry per evaluated source whose configuration contains `documents`, in source-key order: `{source, references: [authored strings]}`. This binds the configuration declarations themselves into the input and proof, so the generator can verify the facts without reading sources.
- `references`: configuration rows first, `{origin: "configuration", index, reference, source, path, fragment: null, state, reason}` with `state` `resolved` or `target_unavailable`; then the unchanged artifact rows.
- `files`: unchanged, once per identity.

`validate_documents` recomputes the expected configuration rows from `project` (grammar with the root declaring path) and the artifact rows from the graph, and keeps every existing consistency check. The proof binds `project` and all rows; the generator derives every page from bound facts.

### C8 — Portal (REQ-348, REQ-350, REQ-352; obligation D3)

- **Overview.** When the bound `project` declarations contain at least one reference, the overview shows a "Project documents" section after the headline: one entry per available identity (automatic title, logical path, link to the document page) and one entry per unavailable reference (literal reference and reason, marked unavailable, no link), in declaration order, deduplicated by identity. In a federated project, entries are grouped under one sub-heading per declaring source. The section is absent when no source declares references (absent or empty lists). Artifact-only documents are never listed there.
- **Document page.** A configuration-selected document shows "Project document · selected by `reqspindle.yaml`" (with the source in a federation) in its metadata line and its context panel, whether or not items also declare it. The "Declaring items" list keeps every actual item backlink with its scope, including missing sections; a project-only document says "No declaring items." No artifact association is fabricated.
- **Catalogue and search.** Unchanged mechanisms: all bound files appear once per identity in both views and in the global search index. The empty catalogue message becomes "No documents are selected."
- **Media, rendering, links.** Unchanged; images in a configuration-selected document are authorized only by its owning source's `portal.resources.include`.

### C9 — Provenance and publication (REQ-354)

Configuration-selected files are ordinary bound files: same committed-match computation, `DOCUMENT_NOT_COMMITTED` reason, inventory and manifest listing, once per identity. Technical eligibility never grants publication authority.

### C10 — M5.1 reconciliation (obligation D4)

Not performed here; `work-m5.1` is untouched. In addition to the M3.4 obligations (M3.4 design §10), M5.1 must, when it resumes: accept configuration 0.5 wherever it reads configurations, preserving the closed 0.1–0.4 vocabularies; reconcile its outputs with report 0.7/0.8, build result 0.6/0.7, normalized input 6/7, proofs v6/v7 and portal data 0.6/0.7; and treat a portal document declaration (configuration or artifact) as conferring no MCP retrieval authority. Affected: REQ-310, 315, 317–321, 335; TST-298, 302, 304, 305, 307, 316.

## 3. Requirement and test allocation

| Requirement | Design | Verification |
| --- | --- | --- |
| REQ-345 | C1, C6 | TST-325 |
| REQ-346 | C2, C3 | TST-325, TST-330 |
| REQ-347 | C2, C4, C5 | TST-326 |
| REQ-348 | C8 | TST-327 |
| REQ-350 | C4, C8 | TST-326, TST-327 |
| REQ-349, 351 | unchanged (C8) | TST-327, TST-328 |
| REQ-352 | C8 | TST-329 |
| REQ-353 | C3, C8 | TST-330, TST-332 |
| REQ-354 | C7, C9 | TST-331 |

## 4. Residual limitations

The overview lists configuration declarations in authored order without sorting or hierarchy. A configuration warning points at the root configuration file, not at a line. Document limits remain shared and consumed in the order of C3, so an artifact declaration may become `limit`-unavailable because of project documents. Documents are still evaluated only on a valid graph; an invalid project shows no document facts.
