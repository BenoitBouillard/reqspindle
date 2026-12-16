# Independent engineering review — ReqSpindle M3.6

Portal Reading and Navigation Usability — combined G1/G2 specification and design review, 2026-12-16.

This is the historical report of the independent ChatGPT review returned to the owner on 2026-12-16, transcribed from the review conversation into Markdown. Interactive presentation elements are represented as text and tables. Findings and verdict refer to the originally inspected candidate, not the subsequent correction candidate. No closure review is claimed.

## 1. Candidate identification

| Item | Verified value |
| --- | --- |
| Repository | BenoitBouillard/reqspindle |
| Branch | work-m3.6 |
| Candidate | `27ee43aff05d2088cdbdbca524daf72c9c504138` |
| Tree | `b669bd423d34868b27424740b084080df04c96c6` |
| Main at review | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |
| Common ancestor | `ca4dc19d1c72c2473f9f0795de4d0adf25bcb010` |
| Divergence | 1 ahead, 3 behind main |
| Changed files | 4; 603 additions, 0 deletions |

Both remote revisions matched the expected values. Only the four planning and feasibility documents were added. No product code, approved requirements, acceptance cases or schemas changed.

[Candidate commit](https://github.com/BenoitBouillard/reqspindle/commit/27ee43aff05d2088cdbdbca524daf72c9c504138) · [Revision-bound comparison](https://github.com/BenoitBouillard/reqspindle/compare/9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5...27ee43aff05d2088cdbdbca524daf72c9c504138)

## 2. Baseline and approval process

The simplified process is approved and integrated into main; its applicability to ongoing milestones is explicitly established by the owner acceptance record. The two branches had no overlapping changed files. The updated baseline includes engineering process changes and the root configuration migration to 0.5 with Project Documents enabled.

Combined G1/G2 is appropriate for this simple functional evolution, with limited specification changes and no major architectural change. Section 2 of the approved process permits grouping. Reconcile the baseline before formal combined approval and perform targeted deterministic validation. Do not reopen the approved process or repeat its independent review.

Sources: [engineering process §§2–6](https://github.com/BenoitBouillard/reqspindle/blob/9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5/docs/engineering-process.md), [G3 owner acceptance record](https://github.com/BenoitBouillard/reqspindle/blob/9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5/docs/reviews/simplified-approval-process-decision.md).

## 3. Owner decisions D1–D9

| Decision | Assessment | Conclusion |
| --- | --- | --- |
| D1 — Separate defects and enhancements | Satisfactory | Lots A and B provide appropriate separation. |
| D2 — Artifact detail layout | Satisfactory | Full width with retained metadata, diagnostics and technical inspection. |
| D3 — Document layout | Satisfactory | Separate collapsible sections preserve documentary navigation. |
| D4 — Navigation and preferences | Correction required | Persistence boundaries need specification precision. |
| D5 — No prose-width constraint | Satisfactory | No additional width restriction. |
| D6 — Single document title | Correction required | Specification and design differ for non-leading headings. |
| D7 — No reading mode | Satisfactory | No unnecessary controls. |
| D8 — Unchanged global padding | Satisfactory | Existing strategy retained. |
| D9 — Generic table sizing | Acceptable in principle | Feasibility supports the approach; acceptance wording needs adjustment. |

No justification exists for a personal workspace, preference-management screen, reading mode or new engineering data model.

## 4. Blocking findings

Four targeted corrections are required before combined G1/G2 approval. None requires fundamental redesign.

### F-01 — Baseline reconciliation and deterministic validation

Process — G1 entry criterion.

The candidate is based on ca4dc19. The implementation plan reports temporary-clone validation: 635 baseline artifacts, 637 proposed, zero errors and zero warnings on both. These are credible reported results, but canonical amendments have not been committed and the temporary validation candidate is not independently identifiable. Validation predates the configuration migration in main.

Required correction:

- Reconcile with 9788c75.
- Validate the exact proposed specification against the reconciled baseline, identifying tested content and tool version.
- Compare diagnostic identities, artifact and relationship changes, policy results and applicable coverage.
- Record proposed lifecycle transitions for REQ-355 and TST-333 and the approval scope of existing amended artifacts.

No repetition of table experiments or approval-process compatibility assessment is necessary.

References: [implementation plan — Engineering impact](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/docs/planning/m3-6-implementation-plan.md), engineering process §§1, 5 and engineering conventions.

### F-02 — Persistence isolation missing from normative contract

Specification — REQ-355 / TST-333.

D4 and the preference inventory establish persistence per hosted portal. The plan identifies same-origin cross-portal interference as a risk. REQ-355 specifies independence between catalogues and tables but not separately hosted portals. TST-333 does not exercise that boundary. Browser-local storage is origin-scoped, not automatically path-scoped.

Required correction: add portal-level isolation to REQ-355 and verify it through TST-333 with two portals at different paths on the same origin. Persistence should survive regeneration at the same hosted location. Storage key construction, format version and helper implementation are delegated technical choices.

References: [decision record — Persistent presentation preferences](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/docs/planning/m3-6-decisions.md), [specification amendments — New artifacts](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/docs/planning/m3-6-specification-amendments.md).

### F-03 — Document title handling not consistently defined

Specification and design — REQ-349 / TST-327.

Existing REQ-349 extracts a title from the first Markdown heading even when content precedes it. The proposed amendment requires the title to appear once, but the plan retains the original heading when it is not the first content.

Example:

```markdown
Introductory paragraph.

# Document title

## First section
```

The proposed design would display Document title in the page header and authored body, contradicting the unconditional TST-327 expectation.

Required correction: align the requirement, design and acceptance expectation. Reviewer recommendation: preserve the authored heading when introductory content precedes it and limit suppression to a genuine leading title heading. Preserve semantic content, meaningful inline links and formatting, and original deterministic anchors of subsequent repeated headings.

References: REQ-349, TST-327, implementation plan — Target layout / Document page, [existing document architecture §§4 and 7](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/docs/architecture/m3-4-documents.md#4-heading-anchors-d2).

### F-04 — Markdown table acceptance exceeds demonstrated feasibility

Specification — REQ-170 / TST-137.

The proposed acceptance wording requires ordinary words and short identifiers to remain unbroken. The feasibility report identifies exceptions: words split across inline formatting are not protected; longer hyphenated words may break; some ordinary hyphenated compounds still split in the real-page sweep.

The recommended design is acceptable, but its contract should not promise an unconditional result that the solution does not provide.

Required correction: qualify specification and acceptance to express intended readability, including representative short identifiers, ordinary text and necessary wrapping of long content. Do not make the 24-character threshold an approved requirement.

References: REQ-170, TST-137, [table feasibility — Recommendation and limitations](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/docs/verification/m3-6-table-feasibility.md).

## 5. Specification amendment proportionality

| Category | Requirements | Tests |
| --- | ---: | ---: |
| Persistence compatibility | 6 | 9 |
| Functional presentation changes | 4 | 4 |
| New persistence contract | 1 | 1 |

The 10 existing requirement and 13 existing acceptance-case amendments are proportionate. Artificial reduction risks contradictory approved obligations. REQ-355 is justified as the central normative contract governing permitted browser storage, TST-333 as its dedicated acceptance case. Their traceability relationships are semantically appropriate. No further requirement, acceptance case, actor, use case, component or ADR is necessary.

REQ-070, 074, 178 and 184 may retain their prohibitions within their respective search, exploration and contextual-navigation scopes. REQ-179 constrains the visualization dependency rather than the shared shell.

## 6. Markdown table feasibility

Reported experimental results across 20 cases per variant:

| Variant | Short-word splits |
| --- | ---: |
| Current renderer and CSS | 137 |
| Scoped wrapping | 22 |
| 8ch minimum cell width | 14 |
| Recommended renderer and CSS | 0 |

Indicator column width remains 35 px. Four of 20 cases require table scrolling, compared with ten for the 8ch floor.

Reported sweep of 44 real portal pages:

| Measurement | Current | Proposed |
| --- | ---: | ---: |
| Split words at 1280 px | 316 | 6 |
| Split words at 390 px | 1890 | 9 |
| Pages with horizontal page overflow | 0 | 0 |
| Page script errors | 0 | 0 |

CSS-only wrapping does not adequately protect short hyphenated words. A uniform minimum width unnecessarily expands compact columns. Generic renderer-generated spans address the observed problem without identifier-specific recognition or column-specific sizing. Local horizontal scrolling is acceptable when the table cannot fit.

The existing portal/render.py uses a closed Markdown token renderer with escaped text, controlled links and allowlisted markup. Fixed renderer-owned spans in table cells are compatible with this architecture. No expansion of authored HTML or additional sanitizer is required. Operate on appropriate parsed text tokens, not serialized HTML substitutions. Preserve inline code, link destinations, escaped characters, image resolution and Mermaid source.

Temporary experimental fixtures and scripts are unavailable in the repository. Numerical results are reported feasibility evidence, not independently reproduced verification. This does not justify another pre-approval feasibility campaign; retain representative fixtures as implementation regression tests.

Technical recommendation: accept A2 subject to F-04.

## 7. Architecture and implementation plan

Both lots are feasible against the inspected implementation. Lot A corrects table wrapping/rendering, Contents, spacing and alignment. Lot B provides artifact and document layout changes, compact navigation and storage helper, then catalogue and health-table preferences. Applicable verification and independent implementation review precede G3. Sequencing and dependencies are appropriate.

| Area | Assessment |
| --- | --- |
| Artifact layout | Template permits relocation without engineering projection changes. |
| Document layout | Reuse existing heading extraction and anchors. |
| Navigation | Existing desktop and mobile navigation provide a suitable foundation. |
| Catalogue preferences | Extend existing optional-column state and Reset action. |
| Health tables | Reuse the storage helper for optional columns. |
| Storage failures | Guarded access and in-memory fallback suffice. |
| Mermaid | No rendering architecture change required. |
| Federation | No source ownership, relationship or data contract change required. |

The plan correctly covers pages without portal.js. The additional head script should be locally bundled, compatible with the existing script-src 'self' policy and included in generated-asset inventory and generation identity. No CSP relaxation is justified.

Sources at the inspected candidate: [status.html](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/src/reqspindle/portal/templates/status.html), [static.py](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/src/reqspindle/portal/static.py), [catalogue.ts](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/frontend/src/catalogue.ts), [health-table.ts](https://github.com/BenoitBouillard/reqspindle/blob/27ee43aff05d2088cdbdbca524daf72c9c504138/frontend/src/health-table.ts).

## 8. Non-blocking recommendations

| ID | Recommendation |
| --- | --- |
| NB-01 | Explicitly supersede general storage prohibition in docs/architecture/m3-portal.md; avoid unnecessarily rewriting historical designs. |
| NB-02 | Use REQ-355 consistently as central persistence exception; align TST-142 and TST-329 without weakening checks. |
| NB-03 | Update amended requirement titles where appropriate, particularly REQ-161 (temporary column selection). |
| NB-04 | Retain representative table regression fixtures instead of recreating the entire experimental campaign. |
| NB-05 | Keep exact existing section identifiers when relocating artifact/document information, including absent diagnostics. |
| NB-06 | Stored optional selections cannot hide mandatory ID/title columns or essential diagnostic information. |
| NB-07 | Clarify that Reset still resets query and filters as well as forgetting column preference. |

Ordinary delegated engineering work; no separate owner approvals required.

## 9. Remaining owner decisions at the time of review

| Decision | Reviewer recommendation | Disposition at review |
| --- | --- | --- |
| A1 — Approval process baseline | Reconcile with updated main. | Resolved in principle by process integration; branch reconciliation remains. |
| A2 — Generic renderer | Accept. | Include in combined G2 approval. |
| A3 — Collapse large relationship groups | Defer. | Outside scope. |
| A4 — Align Search and Traceability controls | Defer. | Outside scope. |

Additional material clarification A5 (F-03): preserve authored structure and suppress the repeated title only for a leading title heading (recommended), or require the title to appear only once even when introductory content precedes the heading.

No other material owner arbitration necessary. Word-length threshold, storage key format, icon selection, disclosure implementation and CSS details are delegated.

## 10. Retained implementation verification obligations

These remain in implementation and G3 scope, not pre-G2 execution prerequisites.

| Area | Required verification |
| --- | --- |
| Artifact fidelity | All ten types; exact authored fields, coverage, provenance, relationships and normalized copy. |
| Diagnostics | Present, absent and incomplete selections; retained navigation and explicit completeness. |
| Document consultation | Leading/non-leading headings, repeated headings, heading-free documents, anchors, declaring items and project-selected documents. |
| Markdown tables | Short identifiers, compact indicators, long strings, links, inline code, formatting boundaries, hostile markup and narrow widths. |
| Preferences | Defaults, reloads, browser restart, navigation, independent catalogue and portal scopes, reset, invalid values and unavailable storage. |
| Runtime boundaries | Allowlisted presentation preferences only; no extra network requests, engineering content persistence or CSP relaxation. |
| Accessibility | Keyboard operation, visible focus, meaningful labels, current section and usable mobile presentation. |
| Mermaid | Rendering, lazy initialization, resizing, fullscreen, export, failure handling and existing BFCache restoration protections. |
| Other portal views | Overview, Search, Traceability, Relationships, Decomposition, health pages and federated Sources view. |
| Build and distribution | Deterministic generation, packaged assets, generation identity, root and nested hosting paths. |
| Engineering semantics | Unchanged graph, traceability, diagnostic, coverage and policy computation semantics. |
| Documentation | Version-matched Engineering Guide reflecting actual preference storage. |

One supported local environment with Chrome suffices under the approved verification policy. No additional browser or OS campaign required. A single final regression campaign is acceptable if both lots are delivered together.

## 11. Overall verdict

**NOT_READY_FOR_G1_G2**

Four blocking findings, seven non-blocking recommendations, one additional arbitration at the time of review. The simplified process does not prescribe a literal machine-readable combined verdict; the terminology adapts existing review practice.

The milestone, functional direction, renderer solution and implementation strategy are acceptable in principle. No major architectural issue or unnecessary scope expansion identified. Findings concern baseline reconciliation, specification precision and consistency between intended behavior and acceptance definitions.

Recommended next steps:

1. Resolve A5 and confirm dispositions of A2–A4.
2. Reconcile work-m3.6 with current main and correct F-01–F-04.
3. Run targeted deterministic specification validation and commit the corrected proposal with evidence.
4. Conduct targeted independent closure review restricted to the four findings and material changes.
5. Submit one combined G1/G2 approval request identifying the exact reviewed candidate and authorized implementation scope.

No need to repeat the complete independent review.

### Review limitations and declarations

Candidate identity, branch divergence, changed files, proposed amendments, applicable requirements, acceptance definitions, engineering policies and relevant portal implementation sections were inspected directly through GitHub. Temporary amendment validation, browser experiments and reported visual measurements were not independently executed; limitations are reflected in the findings and obligations. Preserving non-leading headings was a reviewer-proposed resolution at the time of review, not yet an owner decision.

No repository modification, commit, merge, implementation authorization, release or publication was performed as part of the original review.

## 12. Subsequent record — archival addition, not closure review

The owner subsequently explicitly approved A5 on 2026-12-16 at 14:21 (Europe/Paris). The exact statement is recorded in [the A5 approval commit](https://github.com/BenoitBouillard/reqspindle/commit/58b351e39feeb87492c1d6b9c9a49a54313940e8) in the milestone decision record. The recorded interpretation concerning Contents remains for confirmation at G1. The earlier recommendation and original verdict are preserved above.

The branch also contains a [specification review response](m3-6-specification-review-response.md) and updated [decision record](../planning/m3-6-decisions.md), which report baseline reconciliation and subsequent dispositions of A1–A5. These are not assessed for closure by this historical report.

The owner authorized recording this review in Git on 2026-12-16. Archiving it is not G1/G2 approval, implementation authorization, independent closure of F-01–F-04, integration, release or publication.
