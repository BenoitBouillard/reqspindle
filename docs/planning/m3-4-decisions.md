# M3.4 — Engineering Documents: functional decisions

## Status and authority

On 2026-12-15, the project owner agreed to the item-declared document approach, including a minimal list of Markdown paths with optional section anchors and no author-supplied title. The owner subsequently agreed to the consolidated decisions below and requested that they be recorded on a dedicated branch before further functional definition. In the subsequent functional-definition discussion on 2026-12-15, the owner explicitly agreed to all recommended decisions M3.4-14 through M3.4-25.

This functional decision record is part of the specification explicitly approved by the owner on 2026-12-16 at `2ac679903842e72b3e293fbe95e20c4b20799d94`; see the [approval record](../reviews/m3-4-specification-approval.md). It is not an architecture approval, implementation plan, implementation authorization, acceptance, integration or publication authorization. The decision identifiers are for this planning record only. On 2026-12-15, after the initial deterministic validation report at `48d018b57d12d7560965a9930ab414d7f25bacb5`, the owner explicitly accepted the proposed resolutions of F1–F3 and O1–O3. The decisions below incorporate those clarifications; the exact normative amendments were independently reviewed and approved, including the accepted editorial clarification N3.

M3.4 builds on the static engineering portal, M5 multi-repository collection and the accepted M3.3 rich Markdown and Mermaid functionality. The initial branch base is main at `0603c312a8419a1b006f3d08cedc64b21de2663c`, which contains the accepted M3.3 candidate `24b3c594a3df90466881e0f89ab2ca655af59301`. Existing engineering and publication obligations remain applicable unless explicitly amended and approved.

## Owner-approved decisions

| ID | Decision | Rationale |
| --- | --- | --- |
| M3.4-01 | Add an optional `documents` field common to all artifact kinds. | Associate documentary content with existing engineering items. |
| M3.4-02 | Represent the field as a list of references to Markdown files, without additional authored metadata or mandatory titles. | Keep authoring minimal and avoid duplicate information. |
| M3.4-03 | Resolve file paths relative to the source file declaring the item, whether a YAML bundle or Markdown front matter. | Preserve ordinary repository-relative authoring and document organization. |
| M3.4-04 | Allow an optional section fragment using a GitHub-compatible heading anchor convention. | Support precise references without custom section metadata. |
| M3.4-05 | Extract document and referenced section titles from Markdown automatically; use the filename when no document title is available. | Avoid maintaining titles in both YAML and Markdown. |
| M3.4-06 | Include the complete document in the portal even when a reference targets only one section; navigate to that section. | Preserve context and allow ordinary document consultation. |
| M3.4-07 | Deduplicate documents referenced by multiple items or through multiple sections. | Maintain a single portal document rather than copies per reference. |
| M3.4-08 | Generate the Documents catalogue from document references declared by items. | No separate list of documents to maintain. |
| M3.4-09 | Provide bidirectional navigation between documents and their associated items, retaining section-level reference information where applicable. | Facilitate navigation from engineering items to supporting documents and back. |
| M3.4-10 | Check existence of referenced documents and sections; ordinary invalid references produce fixed-severity, non-configurable, non-blocking warnings. | Make broken references visible without treating them as engineering relationship failures. Existing security and publication gates still apply. |
| M3.4-11 | Reuse the rich Markdown rendering provided by M3.3, including Mermaid diagrams and applicable existing rendering restrictions. | Maintain a consistent portal and avoid a second renderer. |
| M3.4-12 | Document references do not establish typed engineering relationships or affect engineering traceability matrices. | Distinguish documentary navigation from authoritative engineering relationships. |
| M3.4-13 | Do not introduce a DOC artifact kind, separate document configuration or additional document lifecycle. | Git remains the document source of truth; ReqSpindle provides consultation. |
| M3.4-14 (B) | Resolve ordinary Markdown document links only to documents already selected through item declarations; do not recursively collect linked documents. | Preserve explicit selection and avoid accidental disclosure. |
| M3.4-15 (B) | Support explicit Markdown links to engineering item IDs, using the existing portal link convention (e.g. `[RSP-REQ-088](RSP-REQ-088)`); do not automatically link bare ID mentions. | Reuse existing navigation without inferring engineering relationships. |
| M3.4-16 | Support links to headings in the current document and other included documents. Unresolved local Markdown links remain visible as non-clickable text. | Preserve ordinary document navigation and readable content. |
| M3.4-17 (B) | Include documents in global portal search, indexing title, path and textual content, on a separate global search results page with All (default), Artifacts and Documents filters; keep the artifact catalogue unchanged. | Provide a unified engineering consultation experience. |
| M3.4-18 (C) | Provide both list and directory-tree views in the Documents catalogue. | Support lookup by title and browsing the source organization. |
| M3.4-19 | Provide an integrated document page with rich Markdown, automatic table of contents, associated items, provenance and source access. Navigate directly to a referenced heading when supplied. | Reuse the portal visual language and support contextual consultation. |
| M3.4-20 (B) | Resolve document paths within the declaring item's source repository, permitting parent-relative segments only while remaining confined to that repository. No cross-repository document reference syntax. | Support existing repository layouts while retaining confinement. |
| M3.4-21 | Identify documents by source repository identity and normalized logical file path, not filename alone or a new artifact ID. | Avoid collisions in multi-repository collections and support deduplication. |
| M3.4-22 (B) | Evaluate declared document references in both `reqspindle validate` and `reqspindle build`. Missing files and sections produce non-blocking warnings as agreed in M3.4-10; existing security restrictions remain applicable. | Detect broken references independently of portal generation. |
| M3.4-23 | Reuse existing authorized local raster image handling, resolving image paths relative to the Markdown document. No new image format, configuration or automatic external retrieval. | Preserve existing media and security boundaries. |
| M3.4-24 | Reuse existing provenance and publication mechanisms: source repository, logical file path, Git revision, local-change disclosure, deterministic generation, committed revision correspondence for official publication and separate publication authorization. | Retain verifiable engineering baselines without individual document approvals. |
| M3.4-25 | Reuse existing controlled Markdown and safety mechanisms with reasonable documented document-size limits. No new security subsystem, Markdown engine or special isolation mechanism. | Keep protections and implementation proportional. |

## Selected authoring syntax

Example field in an existing artifact record (paths and headings are illustrative):

```yaml
documents:
  - ../architecture/system.md
  - ../architecture/portal.md#security
```

The first entry references a whole document; the second references the Security section of a document. No `title` property or structured reference object is required. The owner selected artifact schema 0.3 for the field, retaining unchanged support for schemas 0.1 and 0.2 with no mandatory migration. The exact schema and validation contract remain to be designed.

## Remaining specification and design details

The owner has agreed to the 25 functional decisions above. The following details are to be specified or designed and reviewed, not treated as further approved implementation decisions:

- Exact schema, reference syntax and heading-anchor convention (including duplicate headings and encoding).
- Diagnostic identities and behavior for invalid references, including the distinction between ordinary missing targets, invalid syntax, unsafe access and operational failures.
- Stable document routes and identity encoding; reuse existing source identifiers and resolve only authorized paths.
- Search integration and result representation, catalogue and page layout, and precise source access behavior.
- Document size limits, deterministic inventory and publication checks, and reuse of existing rendering and media mechanisms.

Only explicitly selected documents enter the portal. Non-blocking broken-reference warnings do not override existing security or publication gates. The approved requirements and acceptance cases establish the functional contract; technical design and implementation remain separate gates.

## Scope discipline

Keep the portal static and read-only. Reuse existing mechanisms wherever applicable and avoid introducing a document-management system, document-specific approval workflow or independent document inventory authored by users. The requirements and acceptance cases are approved; the affected schema contracts, rules, architecture and implementation plan will be determined and reviewed separately. No implementation is authorized by this record.

## Approved specification mapping

The approved specification comprises ten new requirements (RSP-REQ-345–354) in [m3-4.yaml](../requirements/m3-4.yaml) and eight acceptance definitions (RSP-TST-325–332) in [m3-4.yaml](../../tests/acceptance/m3-4.yaml). All are approved. The ID ranges follow the M3.3 and checked M5.1 catalogues.

| Decisions | Approved requirements |
| --- | --- |
| 01, 02, 13 | REQ-345 |
| 03, 07, 20, 21 | REQ-346 |
| 04, 10, 22 | REQ-347 |
| 06, 08, 14, 18 | REQ-348 |
| 04, 05, 19 | REQ-349 |
| 09, 12 | REQ-350 |
| 14, 15, 16 | REQ-351 |
| 17 | REQ-352 |
| 11, 23, 25 | REQ-353 |
| 24 | REQ-354 |

Reuse the existing actors, use cases, components and transverse obligations. Only the approved amendments to REQ-246, REQ-152, TST-232 and TST-123 are applied to existing artifacts. The specification includes version-matched authoring guidance, preservation of authored references in normalized inspection, attributable diagnostics, explicit qualification of omitted content, and source/content digest binding. Detailed design obligations and M5.1 reconciliation are retained in the approval record. Existing security and publication obligations are not relaxed.

The initial deterministic validation is recorded in [the validation report](../reviews/m3-4-specification-validation.md). The corrected draft and reviewed amendments are documented in [the validation response](../reviews/m3-4-specification-validation-response.md) and [round-two report](../reviews/m3-4-specification-validation-round-2.md). The owner approval record authorizes their application and the N3 clarification. Post-approval validation remains to be recorded; no implementation or software verification execution is asserted.
