# M3.6 — Portal Reading and Navigation Usability: decision record

Status: draft proposal. The owner decisions below were given on 2026-12-16. This record is not a G1, G2 or G3 approval and authorizes no implementation, integration, release or publication.

Baseline: `ca4dc19d1c72c2473f9f0795de4d0adf25bcb010` (v0.5.3).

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
| M3.6-D09 | An 8ch minimum cell width is not approved. Investigate generic solutions before implementation. | Experiments complete, see [table feasibility](../verification/m3-6-table-feasibility.md); recommendation awaits approval |

Table of contents corrections retained: scope the global `nav` rule, remove duplicate numbering, correct indentation, preserve hierarchy and anchors.

## Persistent presentation preferences

### Persisted

| Preference | Scope | Default | Reset |
| --- | --- | --- | --- |
| Navigation expanded or compact | Per hosted portal | Expanded | The toggle |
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

No stored value: defaults. Invalid or unknown values: ignored, unknown column keys dropped. Storage unavailable or full: controls work for the current page. Nothing is added to URLs or generated data.

## Remaining decisions requiring owner arbitration

| ID | Question | Alternatives | Recommendation |
| --- | --- | --- | --- |
| M3.6-A1 | The G1/G2/G3 process is on `work-simplified-approvals` (two commits, `3f51bf6`), not on `main`. | (a) integrate it first; (b) proceed on the branch text and integrate later | (a). Approvals should cite a process present in the baseline |
| M3.6-A2 | Accept the table solution: the renderer marks short hyphenated or slashed words as unbreakable and very long words as breakable, in table cells only. | (a) accept; (b) CSS only, identifiers still split at hyphens | (a). Only tested option meeting all D09 outcomes. It depends on word length and punctuation, not on identifier patterns or column names |
| M3.6-A3 | Collapse large relationship groups (101 rows on one component page)? Not covered by D01 to D09. | (a) defer; (b) add to Lot B | (a). Keeps scope; full width already helps |
| M3.6-A4 | Align Search and Traceability control styling? Not covered by D01 to D09. | (a) defer; (b) add to Lot B | (a). Cosmetic |
