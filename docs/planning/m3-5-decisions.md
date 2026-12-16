# M3.5 — Project Documents: functional decisions

## Authority and scope

On 2026-12-16 the project owner requested project-level Markdown documents that appear in the portal without artificial artifact associations. The owner explicitly agreed to decisions D01–D10 below and requested extension of existing requirements rather than creation of new requirements ("oui, on etends les **exigences existantes** plutot que d'en créer de nouvelles. Je suis d'accord avec les décisions").

M3.5 extends the released M3.4 document pipeline in v0.5.2. The dedicated branch is based on main at `224c97cc424dc593196045e971285864c12cd3bd`. No new requirement or acceptance-case IDs are planned. This record approves functional choices only; exact normative amendments are proposed in [the specification amendment draft](m3-5-specification-amendments.md) and require independent review and explicit owner approval before modifying approved artifacts. No architecture approval, implementation authorization, integration, release or publication is granted.

| ID | Owner-approved decision |
| --- | --- |
| M3.5-D01 | Optional top-level documents list in reqspindle.yaml; no separate declaration file. |
| M3.5-D02 | Plain Markdown paths relative to the declaring repository root, selecting whole documents; no section fragments, authored titles, IDs, statuses or categories in this list. Artifact-level section references remain unchanged. |
| M3.5-D03 | Declarations belong to each standalone or federated source repository, not the federation integration configuration. The unified portal includes the selected source documents. |
| M3.5-D04 | Use the existing common document catalogue, list/tree views and global search for both selection mechanisms. |
| M3.5-D05 | Deduplicate by existing source identity and normalized logical path, including documents selected by both mechanisms. |
| M3.5-D06 | Show a Project Documents section on the overview when project documents are declared, with direct access to available documents, grouped by source for a federation; do not automatically add artifact-only documents. |
| M3.5-D07 | Identify a project's document selection on its page and retain all actual declaring-artifact backlinks and section scopes. No invented artifact association. |
| M3.5-D08 | Reuse M3.4 evaluation, confinement, limits, diagnostic classifications, controlled rendering, source-owned media authorization, provenance and publication gates. |
| M3.5-D09 | No new artifact kind, artifact lifecycle, engineering relationship, graph, coverage or policy impact. |
| M3.5-D10 | Preserve existing configurations and artifact formats without mandatory migration. |

## Selected authoring syntax

Illustrative addition in the source root configuration:

```yaml
documents:
  - docs/engineering-process.md
  - docs/system-scope.md
```

A document may be selected by this list, an artifact, or both. No recursive inclusion, globbing or external retrieval is introduced. Use the existing document title extraction.

## Proposed contract implications

Configuration 0.4 has a closed vocabulary. Propose configuration 0.5 for explicit standalone, federated-source and federated-project contexts, with the new list permitted only in the first two. Preserve all earlier schemas; do not silently migrate or reinterpret them. Mixed supported source configuration versions must remain usable in a federation under the documented context contract. Exact dispatch/compatibility contracts are design work.

Project declarations lack an artifact ID. Their diagnostics must be attributable to the source root configuration and literal reference, without fabricating an artifact ID, retaining fixed non-configurable/non-waivable warnings for ordinary invalid references. Structural configuration errors retain CONFIG_INVALID and existing failure semantics. The exact output schema changes and version selection must be reviewed under REQ-297. Runs using no new declarations must preserve existing output contracts where applicable. Keep existing M3.4 limits and deterministic deduplication across both selection mechanisms. Do not weaken existing publication gates.

A document referenced only from configuration is an explicitly selected document, not a graph node. A missing project document should remain identifiable on the overview without a functioning document link; this is a proposed specification detail extending the existing unavailable-reference convention. The overview section is absent when no project references are declared. Retain the existing incomplete/invalid-graph evaluation restrictions.

Preserve M5.1 and extend its retained reconciliation obligation to the new configuration and any changed output contracts. Source declaration for portal inclusion does not confer MCP retrieval authorization.

## Next gate

Review the exact proposed amendments to existing requirements and tests. Retain historical definitions and execution evidence at their original revisions. No implementation or new artifact IDs are authorized here. Integrated delivery and v0.5.3 are proposed subsequent decisions, not yet granted.
