# M3.6 — targeted independent G3 closure review

**Date:** 2026-12-16  
**Verdict:** NOT_READY_FOR_G3 — original findings closed; one additional finding in the owner-authorized catalogue row tint.

## Candidate identification

| Item | Verified value |
| --- | --- |
| Repository | `BenoitBouillard/reqspindle` |
| Branch | `work-m3.6` |
| Previously reviewed candidate | `42b8e2aec4bfd6ccc65c509da3ccdd0d53587134` |
| Corrected candidate | `b6f9ae008b4c5609da238dc53a9a78fc31136ee8` |
| Candidate tree | `178f61df6c50fb06802ac0c038c528a0343ce667` |
| Corrected product revision | `2c8531e9d24a7c1970678188163eb9f9b2309510` |
| Product tree | `feea4e2b0c26243018495ff71d9491a917964bf8` |
| Main baseline | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |

The GitHub candidate and product identities were inspected directly. The candidate is 19 commits ahead of main and zero behind at review time. The previous review-to-candidate diff is five commits, 16 files, with no modification to canonical requirement or acceptance definitions, configuration or architecture. The corrected candidate adds only three documentation changes to the corrected product revision. Uncommitted `scripts/portal.sh` work is outside the reviewed candidate.

Scope follows [the targeted request](m3-6-g3-closure-review-request.md): closure of F-01 to F-03, the records anchor, and the catalogue tint added since the previous review. The previous G3 verdict was NOT_READY_FOR_G3 with three blocking findings; the closure table summarizes them, rather than purporting to reproduce the unarchived original report verbatim.

## Closure

| Finding | Disposition | Basis |
| --- | --- | --- |
| F-01 — stale navigation and column preferences on BFCache restore | CLOSED | Persisted pageshow now rereads preferences in head.ts, catalogue.ts and health-table.ts, restores controls and redraws without changing URL or filter state. Added smoke verifies actual cached catalogue and Diagnostics pages via retained JS markers, changes storage from a second tab, checks current headers and navigation mode, aria-pressed, URL query and search field. |
| F-02 — exceptionally long identifiers and promoted title images overflow | CLOSED | Non-table identities are bounded atomic inline boxes and may wrap when needed; table identities remain unbroken and scroll locally. Title images are bounded. Breadcrumb, diagnostic, icon-label and health-table rules correct further regressions from the same inherited wrapping change. The added smoke covers an exceptionally long valid ID, short IDs and a loaded 2400px image at 375/1280px. The recorded page scan and pre-M3.6 comparison support the broader CSS scope. |
| F-03 — skipped document heading levels | CLOSED | _outline_levels and _contents use the same authored-level stack; rendered level is 2 + depth (capped at h6). Anchors remain based on the original heading extraction. Artifact Markdown retains its existing shift. Authored H2-to-H4 jumps are normalized to a single descent. Unit and browser tests cover mixed level and skipped authored level cases. |
| Retained records anchor | CLOSED | When a duplicate title is removed, the labelled listing section keeps id="records". The new regression test covers the anchor. |

The already accepted TST-136 interpretation, generic duplicate heading removal and obsolete-column fallback remain accepted. No repeat of the full independent review is necessary.

## F-04 — lifecycle tint can communicate status by colour alone

**Blocking — RSP-REQ-091 (non-color-only status), RSP-REQ-164.**

The owner-authorized tint is correctly limited to artifact catalogue rows. It reuses semantic lifecycle colours, does not alter status values or engineering semantics, and measured text/link contrast is satisfactory in both themes. However:

- In `frontend/src/catalogue.ts`, only ID and title are pinned; Status is an optional column and an all-optional-columns-hidden selection is explicitly supported.
- In the row construction, lifecycle dataset/class are applied independently of the visible column selection. The cell loop omits hidden columns.
- In `src/reqspindle/portal/templates/status.css`, row tint applies to every catalogue row with data-lifecycle.
- Consequently a row whose Status column is hidden still communicates lifecycle status through its background alone, contrary to REQ-091. Its data attribute and CSS class are not a meaningful non-colour cue to users. The manual evidence that compares tint to visible Status text does not cover this combination.

Required correction: preserve optional column choice and ensure that whenever lifecycle tint communicates status it has a meaningful non-colour cue, including with Status hidden. Recommended approach if tint is retained with hidden Status: a compact, visually distinctive indicator with meaningful accessible labelling. Alternatively, suppress lifecycle tint when Status is hidden. Do not make the Status column mandatory or change the approved requirements merely to accommodate this issue. Confirm in light/dark themes, on a fresh page, after column toggles and restoration of the stored preference. A targeted catalogue browser/visual check and normal affected regression are sufficient; no repeat of the previous full campaign is required unless the correction touches shared behavior.

## Verification assessed

From [G3 correction evidence](../verification/m3-6-g3-corrections.md) and [implementation evidence](../verification/m3-6-implementation.md):

- Clean wheel from corrected product revision, SHA-256 `4959a0460bc3697131fbb6cafc8f44d3267438ae7553bbc193c7a768fd88ca01`.
- Reported Python regression: 1,343 passed, 4 skipped, 0 failed; Node 14/14, typecheck clean and reproducible bundles.
- Reported Chrome smokes: M3.6 15 groups; M3.4 22; M3.5 16; portal three fixture variants; Mermaid and lifecycle (3/3 real BFCache restores); traceability; empty portal.
- Reported scan: zero overflowing fixture pages at 375/1280 px. The broad scan uses file://; the targeted checks use HTTP.
- Reported validation: 46 files, 637 artifacts, zero diagnostics.

These results were reviewed against the source, test assertions and recorded evidence; the reviewer did not independently execute the suite, browser campaign or contrast measurements.

The TST-332 manual procedure and m5-smoke were not rerun. They remain explicit owner dispositions for G3. Available substitute evidence supports accepting those limitations: unchanged document-authoring contract and passing test_332_guide_example; M3.4/M3.5 federated checks. The legacy tests/unit directory remains outside the established regression set; only macOS Chrome is claimed. No manual walkthrough was repeated for the correction campaign. Existing accepted residual risks are unchanged.

## Next step

Close F-04 with a focused correction and targeted verification, then a targeted independent closure check of F-04 only. Owner G3 remains pending, including disposition of TST-332 and m5-smoke. No integration into main, release or publication is authorized by this review.

This review record is documentation only; the candidate and product hashes above identify the inspected material independently of the later archival commit.
