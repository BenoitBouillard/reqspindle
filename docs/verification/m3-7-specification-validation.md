# M3.7 — Specification validation evidence

Status: deterministic validation and feasibility assessment of a proposal, for independent combined G1/G2 review. It approves nothing, changes no canonical artifact and is not implementation verification.

## Identity

| Item | Value |
| --- | --- |
| Candidate (`work-m3.7`, `origin/work-m3.7`) | `add6f672f3a67dceca73c3f33194e5c35e252f76`, tree `d2d68fedef73e0b892643caf8c539c5f93cd6983` |
| Baseline (`main`, delivered v0.5.4) | `77d4731670a3f11ba2c589b6e205317e8bbf55af`, tree `15ae04919851e99b5a2ee34db4ef426621e81992` |
| Candidate vs baseline | Only `docs/planning/m3-7-decisions.md` and `docs/planning/m3-7-specification.patch` added (`git diff --name-status`); no canonical artifact, configuration or product file differs |
| Specification patch | SHA-256 `1d68a7d99c17072d82b3bf1f8f5cfe8fd44c87c93e724dc0dccccd5c9c39e955` (matches the value in the decisions record) |
| Candidate tree with the patch applied (temporary, not committed) | `5a75cb252535d598f581069ecfe0d152ab1558d6` |
| Tool | ReqSpindle 0.5.4 (`reqspindle --version`), installed into a fresh virtual environment from the baseline source tree |
| Environment | macOS 27.2, Python 3.11.7, 2026-12-17 |

Method: two isolated local clones of the repository (baseline and candidate, both detached; the working checkout and its state were not touched). `git apply --check` and `git apply` of the patch to the candidate clone succeeded; it modifies exactly `docs/requirements/m3-1.yaml` (one line) and `tests/acceptance/m3-1.yaml` (one added step and one added expected result; existing steps and expected results retained verbatim).

## Reproduce

In a clean clone of the candidate, with ReqSpindle 0.5.4 installed:

```bash
git apply docs/planning/m3-7-specification.patch
reqspindle validate --project . --format json
reqspindle policies --project . --format json
reqspindle traceability --project . --matrix requirement-to-test --coverage --format json
```

## Results

| Measure | Baseline | Candidate + patch |
| --- | --- | --- |
| Exit codes: validate, policies, traceability | 0, 0, 0 | 0, 0, 0 |
| Diagnostics (detected / exported / omitted) | 0 / 0 / 0 | 0 / 0 / 0 |
| Integrity, policy compliance, evaluation and diagnostics completeness | valid, compliant, complete, complete | identical |
| Summary | 638 artifacts, 47 files, 0 errors, 0 warnings, 0 infos, 0 waived | identical |
| Assessed requirements, covered, coverage | 267, 267, 100.00 % | identical (full coverage object equal) |
| Excluded from coverage | 35 draft, 0 in review, 3 obsolete | identical |
| Waivers | none | none |

Comparison by stable identity:

- **Diagnostic identities:** both sets are empty; none added or removed.
- **Artifact IDs:** 638 and 638; symmetric difference empty. Statuses (506 approved, 121 draft, 11 obsolete) and types are unchanged per artifact.
- **Changed artifacts (full record comparison):** exactly `RSP-REQ-167` (`description` only) and `RSP-TST-135` (`steps` and `expected` only). Status of both stays `approved`; no other field changed.
- **Relationships:** the complete incoming/outgoing graph is equal. RSP-TST-135 still has only `verifies → RSP-REQ-167`; RSP-REQ-167 relationships are unchanged.
- **Policies:** `reqspindle policies` output is identical.
- **Traceability report:** differs only in source provenance (`commit` and `workspace` clean → dirty), as expected for an uncommitted patch.

Coverage reports definition links, not executed tests. These results show the patch is structurally and semantically consistent for the tool; they do not review wording quality.

## Feasibility and proportionality (source inspection of the baseline)

No prototype was built.

| Decision | Assessment |
| --- | --- |
| D04 empty diagnostics | **Feasible, low risk.** One conditional in `src/reqspindle/portal/templates/status.html` (header summary at the `#overview` paragraph; section at `detail-diagnostics-section`). The summary becomes a `<span id="diagnostics">` when the population is complete and empty; the section is not rendered. `aria-labelledby="diagnostics"` exists only on the omitted section. The "Explore artifact diagnostics" link is already conditional. |
| D02 filter removal | **Feasible, small.** Combine filters are native multi-selects built in `frontend/src/catalogue.ts` (`restoreControls`) and `frontend/src/health-table.ts`; both already write `state.facets`, reset the page to 1, call `apply()`/URL writing and render unavailable selections as "(unavailable)". Removal chips reduce to deleting one value from `state.facets`, rebuilding the controls and calling the existing apply path. Two near-duplicate implementations exist, so a shared helper in `frontend/src/controls.ts` is proportionate. |
| D01 catalogue icons | **Feasible, moderate.** The needed data is already loaded for every catalogue view: `app.ts` reads the `diagnostic` documents and the `diagnostics_complete` flag is passed to `catalogue()`. Existing local sprite icons suffice (`circle-x`, `triangle-exclamation-point`, `info`, `circle-check`, `shield-off`, `circle-question-mark`); no new asset or dependency. The ID cell is rendered in one place (`catalogue.ts`, pinned columns). |
| D03 native print | **Feasible, low–moderate.** No print stylesheet or print action exists today. The shell elements to omit are separable (`nav.domain-nav`, `header.portal-header`, `nav.breadcrumbs`, footer, toolbars); a `@media print` block in `status.css` plus a small button calling `window.print()` needs no new dependency and respects the JavaScript-required policy. Closed `<details>` do not print, consistent with "preserve disclosure state". Highest-risk items are listed under V-04. |

Proportionality: the four changes reuse existing templates, data and icons, add no data format, persistence or dependency, and keep the single normative amendment narrow. No concern.

## Findings

### Blocking findings

None. The proposal validates cleanly and the amendment is limited to RSP-REQ-167 and RSP-TST-135.

### Decisions or clarifications recommended for G1/G2 (non-blocking)

| ID | Finding | Recommendation |
| --- | --- | --- |
| F-01 | **Print has no explicit requirement.** No requirement, use case or test mentions printing (searched `docs/requirements`, `docs/use-cases`, `docs/architecture`, `tests/acceptance`). D03 introduces a user-visible action and print presentation rules while stating that no new artifact ID is proposed and mapping it to REQ-150, 153, 154, 164, 167, 170, 179, 349. Those requirements do not obligate a print action, so the mapping is an interpretation, and AGENTS.md asks that new functionality be associated with an existing or proposed requirement. Also, REQ-150 requires the header, sidebar and breadcrumb on all pages; D03 omits them in print only. | The owner should explicitly decide at G1 either to accept D03 as presentation within the listed requirements (recording that REQ-150 applies to screen presentation) or to add a small proposed requirement and test. This is a scope decision, not a defect in the patch. |
| F-02 | **D01 is not purely derivable from the existing facets.** `app.ts` builds the independent facets "Diagnostic severity" and "Diagnostic outcome" per artifact, so severity and waived outcome are not paired per diagnostic. "Highest severity of non-waived diagnostics" and "all waived" need a per-artifact aggregate computed from the diagnostic records (which carry both fields). Missing/unknown values must map to the unknown icon. | Implementation detail; record in the G3 plan. No amendment needed. |
| F-03 | **Placement of Print / PDF is unspecified.** The artifact detail has an actions row; other page types do not. | Design detail for implementation (one shared shell control is simplest). Specify it in the implementation plan. |

### Verification obligations retained for G3 (implementation level)

| ID | Obligation |
| --- | --- |
| V-01 | **Existing tests encode the superseded D04 contract and must be updated, not weakened:** `tests/m36/test_pages.py` (header `href="#diagnostics"`, anchor list, `id="diagnostics"` before `id="authored"`) and `frontend/test/m36-smoke.mjs` (expects the "No selected diagnostics for this artifact." text, the `.detail-diagnostics` section and a resolvable `#diagnostics` anchor for every artifact). Update them to the amended RSP-TST-135 outcomes and keep the incomplete and populated cases. `docs/architecture/m3-consultation.md` and the M3.6 plan mention the section; the plan is recorded as historical. |
| V-02 | TST-135 needs fixtures for a complete empty, complete populated, incomplete empty and incomplete populated artifact. Existing tests already produce incomplete diagnostic populations (`tests/m3/test_portal_dashboard.py`, `frontend/test/portal-smoke.mjs`), so this is achievable without new mechanisms. |
| V-03 | Icon cell: keep the link name equal to the exact canonical ID (icon outside the link text or hidden from it), a textual accessible label and counts independent of colour (REQ-091), no change to column defaults, sort or stored column preferences. Verify the unknown/incomplete state never shows a green check. |
| V-04 | Print risks to inspect in Chrome (Playwright 1.58.2 and Chromium are already present for tests, so `emulateMedia` and PDF checks need no new dependency): `.diagram-viewport` (`overflow: hidden`, `max-height: 65vh`, pan/zoom transform) and `.graph-plot` (cytoscape canvas, fullscreen `position: fixed`) can clip or blank in print; tables with `.catalogue-scroll { overflow-x: auto }` can be clipped; dark theme must switch to light values; repeated table headers, page breaks and blank pages. The exploration view's textual relationships (REQ-179) are the fallback content if canvas printing is inadequate. |
| V-05 | Filter chips: distinct accessible removal name including the facet; focus placement after removal; URL, history and page state; unavailable (restored) values; behaviour in both `catalogue.ts` and `health-table.ts` surfaces, including the chooser-based project health views. |
| V-06 | Run the regression areas named in the decisions record (RSP-TST-122, 124, 129–132, 135, 137, 142–146, 327, 333, 040, 136) in one supported environment and report actual outcomes; this document executed none of them. |

### Contradictions

None found between the decisions record, the patch and the amended requirement/test text: the REQ-167 wording, TST-135 steps and expected results and D04 agree, including the retained `#diagnostics` fragment and the unchanged behaviour for populated and incomplete cases. The decisions record's preliminary patch check is reproduced here with the full tool.

## Limitations

- No product code was built or run; no portal, browser or unit test was executed. The feasibility assessment is by source inspection.
- The reproduced tool is 0.5.4 built from the baseline source; the official release artifact was not separately compared.
- This evidence is not an independent review; reviewer independence from the author of this record is not established here.
- The canonical approved artifacts are unchanged; approval status, implementation authorization, merge, release and publication remain with the owner.

## Readiness

Ready for independent combined G1/G2 review of candidate `add6f672f3a67dceca73c3f33194e5c35e252f76` with patch SHA-256 `1d68a7d9…c9c39e955`, with F-01 presented to the owner as an explicit decision and F-02/F-03 and V-01 to V-06 recorded as implementation-plan obligations.
