# M3.5 — Proposed amendments to existing specification

Status: draft for independent specification review. Functional choices are approved in [the decision record](m3-5-decisions.md). The following are proposed exact additions/replacements; canonical approved artifacts are unchanged. No new engineering IDs or changes to typed relationships are proposed.

## Requirements

In `docs/requirements/m3-4.yaml`:

### RSP-REQ-345 — Document declarations

Replace the sentence “No authored title, additional reference object, DOC artifact, separate document configuration or document lifecycle is required.” with:

> In addition, ReqSpindle shall accept an optional documents list at the root of the owning standalone or federated-source configuration, selecting complete Markdown documents by repository-relative paths, without heading fragments. This field shall not be permitted in the federated-project integration configuration. Introduce configuration version 0.5 for this extension, preserving earlier supported configuration versions and their unchanged contracts without rewriting inputs or requiring migration. A federation shall accept supported source configuration versions together under the existing context and source admission rules. No authored title, additional reference object, DOC artifact, separate document declaration file or document lifecycle is required.

All other sentences remain unchanged. The artifact schema remains 0.3.

### RSP-REQ-346 — Document resolution and identity

Replace the first sentence with:

> ReqSpindle shall resolve item-declared document paths relative to the source file declaring the item (YAML bundle or Markdown front matter), and configuration-declared document paths relative to the owning repository root, allowing parent-relative segments only while remaining within the declaring source repository.

Append:

> Configuration and artifact declarations of the same normalized source/path shall share a single document identity and the existing per-document and aggregate collection limits. No document is implicitly selected through ordinary links or directory membership.

### RSP-REQ-347 — Document reference validation

Replace the second sentence with:

> Report invalid document targets and missing sections as attributable fixed-severity, non-configurable and non-waivable warnings identifying the source, declaring location and authored reference, with the declaring artifact ID for item declarations and the root configuration location without an invented artifact ID for configuration declarations, which shall not by themselves block validation or generation; do not generate a functioning link to an unavailable target.

Append:

> Malformed configuration document lists retain existing structural configuration rejection semantics. Configuration references use the same evaluation scope, safe access, operational failure semantics and document limits as item references; a section fragment in a configuration reference is an invalid reference target.

### RSP-REQ-348 — Document catalogue

Replace “explicitly selected by item declarations” with “explicitly selected by artifact declarations or owning source configurations”. Replace the last sentence with:

> Distinguish documents from engineering artifacts; no duplicate entry per configuration declaration, referring item or heading. Project documents shall participate in the same catalogue and global search as artifact-selected documents.

### RSP-REQ-350 — Item-document navigation

Append:

> Identify configuration-selected project documents as such on their document pages, whether or not they also have declaring artifacts. Preserve every actual declaring-item backlink and its scope; do not invent an artifact association for a configuration declaration. The project overview shall provide a Project Documents section when project document references are declared, with automatically derived titles and links for available targets, unavailable references identifiable without functioning links, and source grouping in a federated project. Hide the section when no project document references are declared; do not list artifact-only documents in it. Preserve all existing graph, traceability, coverage and policy semantics.

REQ-349, 351, 352, 353 and 354 already apply to included documents without restricting their origin and are unchanged. REQ-155 and REQ-159 already govern the overview; no additional count or layout contract is needed. REQ-255/256 already establish explicit contexts and source ownership; REQ-297 already governs versioned output compatibility. Review these conclusions rather than duplicating transverse obligations.

## Acceptance definitions

In `tests/acceptance/m3-4.yaml`, append the following steps and expected observations; preserve all existing steps, expectations, methods and verifies links.

### RSP-TST-325 — Document declarations and confined collection

Additional step:

> Exercise configuration 0.5 standalone and federated-source document declarations with no artifact references, with both declaration mechanisms selecting the same source/path, and with distinct sources selecting equal logical paths. Mix supported legacy and 0.5 source configurations in a federation. Check earlier configuration versions and a federated-project configuration containing documents, root-relative paths, and forbidden section fragments. Inspect applicable versioned outputs and unchanged artifact schemas.

Additional expected:

> Only supported owning-source configurations admit the list; legacy schemas and integration configurations reject the new field. Whole-document paths resolve within the declaring source, duplicates across mechanisms share one identity, distinct sources stay distinct, and inputs are not rewritten. Existing projects require no migration. Changed output contracts have explicit versions and unaffected released contracts remain usable.

### RSP-TST-326 — Document reference diagnostics

Additional step:

> Exercise project-only valid, missing, unsafe, oversized and fragment-bearing references, malformed configuration lists, and attempts to configure or waive their warning codes. Compare graph, both traceability matrices, coverage, policy outcomes and existing artifact diagnostic attribution against an equivalent artifact-only or no-document fixture.

Additional expected:

> Configuration reference warnings retain the existing fixed non-configurable/non-waivable classification, source, configuration location and literal reference without a fabricated artifact ID. Invalid targets do not get functioning links; malformed lists and operational failures retain existing failure semantics. Graph, matrices, coverage and policy outcomes are unchanged.

### RSP-TST-327 — Document catalogue and consultation

Additional step:

> Build standalone and federated fixtures with project-only, artifact-only, dual-selected, missing and unselected documents, and a fixture with no project declarations. Inspect the overview, both catalogue views, document-page project identification and actual item backlinks, including missing-section declarations for dual-selected documents. Exercise direct links, keyboard operation, visible focus and narrow viewports.

Additional expected:

> Project Documents appears only when project references are declared, groups by source where applicable, provides direct links for available project documents and identifies unavailable targets without links. Artifact-only documents are not listed in this section. All available selected documents appear once in the common catalogue; project identification and actual backlinks coexist without fabricated artifacts or lost section scope.

### RSP-TST-329 — Global document search

Additional step:

> Include a project-only document and a dual-selected document with unique title, path and text search terms, including distinct sources, and exercise the existing global search and filters.

Additional expected:

> Project documents are searchable through the same deterministic document index; dual-selected documents occur once per source/path. Existing artifact counts and catalogue behavior remain unchanged.

### RSP-TST-330 — Rich and bounded document rendering

Additional step:

> Include configuration-selected documents in the controlled-rendering, source-owned media and size-limit fixtures; exercise shared aggregate limits and deduplication across both declaration mechanisms.

Additional expected:

> The same rendering, authorization, per-document and aggregate limits apply regardless of declaration mechanism, with no second document collection budget.

### RSP-TST-331 — Document provenance and publication

Additional step:

> Include project-only and dual-selected documents in the committed, modified and untracked standalone and federated fixtures and inspect their document identities, digests and committed qualification in the generation proof, inventory and publication gate.

Additional expected:

> Configuration-selected documents obey the same committed-content and publication gates and are bound once per source/path to the verified output. Existing artifact-selected behavior remains unchanged.

### RSP-TST-332 — Document authoring guidance

Additional step:

> Inspect the installed guide and follow a project-only configuration document example, including a federated source example or its documented equivalent; check catalogue, overview and search access without creating an artifact association.

Additional expected:

> The guide correctly explains the configuration version, declaration ownership, path rules, compatibility, diagnostics and publication constraints. The example works without an artificial artifact declaration.

## Design obligations retained

Review exact config 0.5 dispatch and mixed source compatibility, malformed-list classification, diagnostics without artifact IDs, normalized generator input/proof, versioned output schemas, stable identities, budgets and source-owned authorization. Preserve the existing M3.4 pipeline and all applicable regression obligations. Include project configuration declarations in deterministic document-aware version selection even when the list is explicitly empty, or justify the exact compatible rule in design; do not alter released formats in place. Extend future M5.1 reconciliation to the new configuration and output versions without granting MCP access. No new implementation is authorized.

## Review and approval

Independent review shall confirm that the proposed amendments are sufficient and coherent, including unchanged requirements and verification scope. Exact amendments must receive renewed owner approval before application to canonical artifacts. Do not change their status or historical execution evidence as part of the draft.
