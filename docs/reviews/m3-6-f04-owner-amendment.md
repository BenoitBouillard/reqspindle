# M3.6 — owner amendment: non-colour-only status (F-04)

**Date:** 2026-12-16  
**Decision authority:** project owner  
**Reviewed product revision:** `2c8531e9d24a7c1970678188163eb9f9b2309510`  
**Reviewed candidate:** `b6f9ae008b4c5609da238dc53a9a78fc31136ee8`  
**Review record revision:** `f1355bae683576a1f91a961b1a3b898a87bc88db`

## Owner decision

Following [the targeted G3 closure review](m3-6-g3-closure-review.md), the owner stated that Status is in the default columns, and that hiding it is the user's voluntary choice. In response to the proposed narrow amendment and alignment of associated acceptance cases, the owner replied **"on fait cela"**.

Approved exception:

> Status information shall not rely exclusively on colour in the default presentation. Users may explicitly hide textual status indicators through configurable column selections while retaining supplementary colour cues.

This is a targeted normative amendment under section 4 of the [engineering approval process](../engineering-process.md), not a broad relaxation of accessibility. It preserves the existing non-colour-only status obligation everywhere except a user's explicit choice to hide a textual status indicator. It permits catalogue row tint to remain after such a choice; no additional icon or mandatory Status column is required merely to address that configuration. Other accessibility, contrast, semantic, keyboard and focus obligations remain unchanged.

## Specification and acceptance alignment

- RSP-REQ-091: retain all existing obligations and express the approved explicit-choice exception.
- RSP-TST-060: align only the non-colour-only-status oracle with that exception.
- RSP-TST-132: exercise the default non-colour presentation, the explicit column selection and reset/restoration; retain all other oracles.
- RSP-TST-129 and RSP-TST-333: existing catalogue fidelity and preference behavior remain applicable; no relaxation needed.
- RSP-TST-128 covers dashboard lifecycle information (not configurable catalogue columns); its non-colour-only obligation remains unchanged.
- The active M3 portal architecture should reflect the exception; historical original M3 verification documents are not rewritten.
- No lifecycle or traceability transitions are authorized.

## Material default-layout observation

The current catalogue template (`src/reqspindle/portal/templates/catalogue.json`, reviewed revision above) has Status as a default column in the unified and nine specialized catalogues. The specialized **test_execution** catalogue defaults to Outcome, Execution date and Test case; Status is available as an optional column. Outcome is not an alternative indicator of lifecycle status.

The owner-approved exception covers only explicit user choice, not a default omission. The test_execution default therefore requires a scoped resolution: either make Status a default column there or suppress lifecycle row tint when Status is not shown in that catalogue. The owner was asked to select between these alternatives. This record does not presume the selection or authorize an unrelated default-column/design change.

## Remaining work

Apply the approved specification/acceptance consistency amendment without product-scope expansion. Resolve the test_execution default-layout case according to the owner's selection. Perform deterministic validation against the reviewed baseline (stable diagnostic identities, artifact/relationship and coverage comparison), and targeted catalogue verification at the resulting exact revision: default, toggle Status, persisted selection, reset, light/dark theme, and test_execution default behavior. Reuse earlier verification where still applicable.

F-04 is not yet closed until these steps and targeted independent closure review are complete. F-01 to F-03 and the records anchor remain closed; the previously documented TST-332 and m5-smoke execution limitations remain for G3. No G3 acceptance, integration, release or publication is authorized.

## Application record

The approved exception is applied in the subsequent specification-amendment commit, with the scoped oracle updates to RSP-TST-060 and RSP-TST-132 and a matching note in the active portal architecture. A local PyYAML before/after check parsed all three YAML files and verified that exactly the description of REQ-091, the expected result of TST-060, and the steps/expected result of TST-132 changed. Artifact IDs, order, lifecycle states and relationships are unchanged. This check is not full ReqSpindle validation; the full deterministic validation and the test_execution resolution and targeted browser verification are still pending. No product implementation changed in the specification-amendment commit.

## Owner disposition of the deferred Test executions presentation (2026-12-16)

The owner noted that the full Test executions functionality has not yet been implemented. After confirming that M7 is responsible for execution evidence, the owner replied **"on fait cela et on valide"** to the proposal to defer the default-column decision to M7 and accept the current default omission as a temporary F-04 deviation without changing product code. This supersedes the pending choice between the two M3.6 design alternatives above. See [F-04 disposition and validation handoff](m3-6-f04-disposition.md) and the [M7 roadmap obligation](../planning/roadmap.md). The approved REQ-091 exception remains narrow and the current Test executions default is an explicitly accepted deviation, not generally compliant behavior. No release or publication authorization is implied.
