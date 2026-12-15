# M3.4 — Engineering Documents: functional decisions

## Status and authority

On 2026-12-15, the project owner agreed to the item-declared document approach, including a minimal list of Markdown paths with optional section anchors and no author-supplied title. The owner subsequently agreed to the consolidated decisions below and requested that they be recorded on a dedicated branch before further functional definition.

This is a functional decision record, not an approved specification, implementation plan, implementation authorization, acceptance, integration or publication authorization. The decision identifiers are for this planning record only.

M3.4 builds on the static engineering portal, M5 multi-repository collection and the accepted M3.3 rich Markdown and Mermaid functionality. The initial branch base is main at `0603c312a8419a1b006f3d08cedc64b21de2663c`, which contains the accepted M3.3 candidate `24b3c594a3df90466881e0f89ab2ca655af59301`. Existing engineering and publication obligations remain applicable unless explicitly amended and approved.

## Owner-approved decisions

| ID | Decision | Rationale |
| --- | --- | --- |
| M3.4-01 | Add an optional `documents` field common to all artifact kinds. | Associate documentary content with existing engineering items. |
| M3.4-02 | Represent the field as a list of references to Markdown files, without additional authored metadata or mandatory titles. | Keep authoring minimal and avoid duplicate information. |
| M3.4-03 | Resolve file paths relative to the YAML file declaring the item. | Preserve ordinary repository-relative authoring and document organization. |
| M3.4-04 | Allow an optional section fragment using a GitHub-compatible heading anchor convention. | Support precise references without custom section metadata. |
| M3.4-05 | Extract document and referenced section titles from Markdown automatically; use the filename when no document title is available. | Avoid maintaining titles in both YAML and Markdown. |
| M3.4-06 | Include the complete document in the portal even when a reference targets only one section; navigate to that section. | Preserve context and allow ordinary document consultation. |
| M3.4-07 | Deduplicate documents referenced by multiple items or through multiple sections. | Maintain a single portal document rather than copies per reference. |
| M3.4-08 | Generate the Documents catalogue from document references declared by items. | No separate list of documents to maintain. |
| M3.4-09 | Provide bidirectional navigation between documents and their associated items, retaining section-level reference information where applicable. | Facilitate navigation from engineering items to supporting documents and back. |
| M3.4-10 | Check existence of referenced documents and sections; invalid references produce non-blocking warnings. | Make broken references visible without treating them as engineering relationship failures. Existing security and publication gates still apply. |
| M3.4-11 | Reuse the rich Markdown rendering provided by M3.3, including Mermaid diagrams and applicable existing rendering restrictions. | Maintain a consistent portal and avoid a second renderer. |
| M3.4-12 | Document references do not establish typed engineering relationships or affect engineering traceability matrices. | Distinguish documentary navigation from authoritative engineering relationships. |
| M3.4-13 | Do not introduce a DOC artifact kind, separate document configuration or additional document lifecycle. | Git remains the document source of truth; ReqSpindle provides consultation. |

## Selected authoring syntax

Example field in an existing artifact record (paths and headings are illustrative):

```yaml
documents:
  - ../architecture/system.md
  - ../architecture/portal.md#security
```

The first entry references a whole document; the second references the Security section of a document. No `title` property or structured reference object is required. The exact schema and validation contract remain to be specified.

## Open functional decisions

The following points were identified for subsequent discussion and have not yet been approved as detailed functional contracts:

- Resolution of ordinary Markdown links between documents and from documents to engineering items, including links to documents not explicitly declared by items.
- Integration of documents into global portal search.
- Document identity, reference resolution and provenance in a multi-repository collection.
- Application of existing Markdown/media security, path confinement and publication rules to document collection and rendering.

The specification should also clarify the concrete anchor-generation convention and duplicate headings, diagnostics and the command(s) that evaluate references, and reuse of existing rendering and publication mechanisms. These are elaborations to be reviewed, not additional owner-approved functionality. In particular, a non-blocking broken-reference warning does not override existing security or publication gates.

## Scope discipline

Keep the portal static and read-only. Reuse existing mechanisms wherever applicable and avoid introducing a document-management system, document-specific approval workflow or independent document inventory authored by users. The exact requirements, acceptance cases, affected schemas, rules, architecture and implementation plan will be determined and reviewed separately. No implementation or specification amendment is authorized by this record.
