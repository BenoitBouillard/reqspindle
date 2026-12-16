# M3.6 — Portal Reading and Navigation Usability: decision record

Status: draft proposal. The owner decisions below were given on 2026-12-16. This record is not a G1, G2 or G3 approval and authorizes no implementation, integration, release or publication.

Baseline: `9788c75` (`main`: v0.5.3 and the accepted G1/G2/G3 process). The measurements were taken on `ca4dc19`; product code is identical.

## Proposed milestone

**M3.6 — Portal Reading and Navigation Usability.** It continues the M3.x portal series after M3.5. Proposed release line: v0.5.4, subject to separate release authorization.

Proposed roadmap row:

| Milestone | Objective | Deliverables | Acceptance gate |
| --- | --- | --- | --- |
| M3.6 | Portal reading and navigation usability. New RSP-REQ-355; amendments to approved portal requirements. | Lot A: table wrapping and layout corrections. Lot B: full-width artifact and document pages, collapsible navigation, local presentation preferences. | Affected acceptance definitions and RSP-TST-333, independent review and owner acceptance. |

## Owner decisions

| ID | Decision | Disposition |
| --- | --- | --- |
| M3.6-D01 | Two implementation lots: A, rendering and layout defects; B, usability enhancements. One milestone and release may hold both. | Accepted |
| M3.6-D02 | Remove the permanent right sidebar from artifact detail. Remove redundancy, consolidate metadata in the header, keep applicable diagnostics visible, collapse technical inspection, separate coverage from description, use the available width, preserve all non-redundant information and capabilities. | Accepted |
| M3.6-D03 | Remove the permanent right sidebar from document pages. Separate collapsible Contents and Declaring items sections near the beginning; preserve navigation, anchors and traceability. | Accepted |
| M3.6-D04 | Collapsible navigation with expanded and compact modes. Persist relevant presentation preferences in browser-local storage, including navigation state and per-catalogue columns, through a narrow exception. No new controls solely to persist them, no preference screen, no synchronization, no engineering data in storage. | Accepted, extended scope |
| M3.6-D05 | No additional line-length or prose-width constraint. | Rejected proposal |
| M3.6-D06 | Show the document title once and omit it from Contents, preserving heading hierarchy and anchors. | Accepted |
| M3.6-D07 | No reading mode or fullscreen control. | Rejected proposal |
| M3.6-D08 | Keep the current padding and margin strategy; reassess after the other changes. | Deferred |
| M3.6-D09 | An 8ch minimum cell width is not approved. Investigate generic solutions before implementation. | Experiments complete, see [table feasibility](../verification/m3-6-table-feasibility.md); direction accepted by A2 |

Table of contents corrections retained: scope the global `nav` rule, remove duplicate numbering, correct indentation, preserve hierarchy and anchors.

## Persistent presentation preferences

### Persisted

| Preference | Scope | Default | Reset |
| --- | --- | --- | --- |
| Navigation expanded or compact | Per hosted portal location | Expanded | The toggle |
| Optional columns, All artifacts and each type catalogue | Per portal and catalogue | Current defaults | Catalogue Reset restores and forgets |
| Optional columns, diagnostics table (and any other health table that offers them) | Per portal and table | None selected | Table Reset |

### Not applicable

- **Theme:** the portal has no reader control. `presentation.theme` is a build option and `system` follows the operating system.
- **Column ordering:** not configurable today.

### Inventoried and not persisted

| Control | Reason |
| --- | --- |
| Search query, filters, sort, grouping, page | Already in shareable URLs; they select engineering content |
| Graph roots, direction, depth, filters, branches | Already in shareable URLs |
| Traceability matrix type, scope, filters, sort | Selection of engineering content |
| Documents list or tree | Two distinct pages |
| Contents, Declaring items, technical and other disclosures | Page-specific; a predictable default is better |
| Diagram zoom and pan, fullscreen, diagnostic row selection, mobile menu | Transient |

### Behavior

Stored values are kept when the portal is regenerated at the same location. No stored value: defaults. Invalid or unknown values: ignored, unknown column keys dropped. Storage unavailable or full: controls work for the current page. Nothing is added to URLs or generated data.

## Owner decisions on open items

Given on 2026-12-16 after independent review of candidate `27ee43a`. These decisions are not G1 or G2 approval and authorize no implementation.

| ID | Decision | Disposition |
| --- | --- | --- |
| M3.6-A1 | Reconcile the milestone branch with `main`, which contains the approved engineering process. | Decided, done in `e940683` |
| M3.6-A2 | Use the generic Markdown renderer solution for tables, subject to closure of finding F-04. | Accepted with condition |
| M3.6-A3 | Collapsible relationship groups. | Deferred |
| M3.6-A4 | Alignment of Search and Traceability controls. | Deferred |
| M3.6-A5 | Preserve authored document structure. Suppress the redundant title heading only when it is a genuine leading heading; when authored content precedes the first heading, keep it in place. Preserve inline links, formatting, heading hierarchy and deterministic anchors. | Decided |

No owner arbitration is currently open. Interpretation applied under A5, for confirmation at G1: a title heading that stays in place also stays in Contents.

### Attributable owner approval — A5

2026-12-16, 14:21 (Europe/Paris), in the independent review conversation for candidate `27ee43aff05d2088cdbdbca524daf72c9c504138`:

> For M3.6 A5, I approve preserving authored document structure and suppressing the repeated title only for a leading title heading. This resolves A5 only and does not constitute G1/G2 approval.

This statement resolves A5 only. It does not approve the combined G1/G2 gate or authorize implementation, integration, release or publication. The Contents interpretation above remains subject to confirmation at G1; closure of F-03 requires independent review of the aligned specification and design.
