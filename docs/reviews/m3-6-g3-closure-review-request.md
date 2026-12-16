# M3.6 — targeted independent closure review request (G3)

**Request.** Verify that the corrections close the G3 findings F-01, F-02 and F-03 and the `#records` anchor remark, without regression. Review the owner-authorized catalogue row tint, which the G3 review did not cover. Return READY_FOR_G3 or NOT_READY_FOR_G3 with findings.

| Item | Value |
| --- | --- |
| Repository, branch | `BenoitBouillard/reqspindle`, `work-m3.6` |
| Previously reviewed candidate | `42b8e2aec4bfd6ccc65c509da3ccdd0d53587134` (NOT_READY_FOR_G3) |
| Corrected product revision | `2c8531e` (tree `feea4e2b0c26243018495ff71d9491a917964bf8`); the head of the branch adds records only |
| Diff to review | `42b8e2a..work-m3.6` |
| Correction evidence | [M3.6 G3 corrections](../verification/m3-6-g3-corrections.md) |
| Earlier evidence | [implementation record](../verification/m3-6-implementation.md), including the row tint section |

## Scope

1. **F-01** (`frontend/src/head.ts`, `catalogue.ts`, `health-table.ts`): preferences reapplied on `pageshow` with `persisted`; URL state, filters and storage isolation preserved. Evidence: the M3.6 smoke F-01 group, an actual Chrome BFCache restoration proven by a page marker.
2. **F-02** (`status.css`):
   - identifiers outside tables are atomic boxes capped at the line;
   - breadcrumb, flex-label and diagnostic-entry shrinking;
   - pre-M3.6 wrapping restored for health-table cells;
   - `h1 img` capped at the heading width.

   Check that the short-identifier and compact-column behaviour is preserved (groups 137/129 and F-02). The full-page overflow scan and the pre-M3.6 comparison set this scope.
3. **F-03** (`portal/static.py` `_outline_levels`, `portal/render.py` `levels`): rendered level = 2 + outline depth, identical to the Contents nesting; anchors unchanged. Note that an authored jump (H2 to H4) is now rendered one level deeper instead of two.
4. **`#records`** retained on the listing section when its duplicate heading is omitted.
5. **Catalogue row tint**: `42d9a99` (authorization), `b432b6e` (implementation), `020815f` (evidence). Lifecycle-coloured row backgrounds in artifact catalogues, Status text kept, contrast measured in both themes.

## Already accepted by the reviewer (not to be reopened)

The TST-136 disposition, the generic duplicate Provenance heading correction, the obsolete-column fallback.

## Remaining for the G3 owner decision

The TST-332 and `m5-smoke` execution limitations, as documented.

## Not authorized

G3 acceptance, integration into `main`, release, publication.
