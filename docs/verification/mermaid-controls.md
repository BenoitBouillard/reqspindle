# Mermaid consultation controls — post-release refinement

Date: 2026-12-15. Base: `0603c312a8419a1b006f3d08cedc64b21de2663c`.
Branch: `codex/mermaid-controls`. The owner requested wheel/trackpad zoom like the
relationship graph, Copy source and exports grouped under an ellipsis menu, then
icon-only toolbar controls in narrow views. That request authorizes this scoped
implementation under existing RSP-REQ-340/341 and guide requirement RSP-REQ-344.
No approved engineering artifact, test definition or lifecycle status was changed.

## Result

The existing camera now accepts wheel events, including the Ctrl-wheel path used
for trackpad pinch in Chrome. It normalizes pixel/line/page deltas, retains the
0.1–8 zoom bounds, and keeps the diagram point under the pointer stationary.
Only active rendered diagram viewports intercept these events; page scrolling
outside them and over unavailable diagrams remains available. Pointer drag,
keyboard controls and full-diagram SVG/PNG export continue to use existing state.

Copy source, Export SVG/PNG and prepared download links are in a native details
expander labelled Diagram actions, displayed as an ellipsis button. This reuses the
portal's disclosure pattern with ordinary buttons and Tab navigation. Escape
closes it and restores focus; clicking or moving focus outside dismisses it.
Copy closes the menu; exports remain reachable in it. Theme/lifecycle invalidation
closes the expander and clears stale resources. Failure handling explicitly opens
`.diagram-source`, rather than the newly added actions expander.

At the existing 48rem narrow-view breakpoint, the four direct toolbar buttons
show their icons only. Explicit accessible names and hover tooltips preserve the
labels. The actions menu keeps its text to distinguish SVG and PNG. Shared button
styling also applies when the diagram is moved into the enlargement dialog. The
installed Engineering Guide describes the gestures, menu and compact controls.

![Narrow dark view](mermaid-controls-evidence/actions-dark.png)

## Actual verification

The [evidence index](mermaid-controls-evidence/index.json) identifies tested file
hashes, the development wheel, commands and captured outputs. The local wheel
retains repository version 0.5.1 and is a development candidate; release and
publication remain separate decisions. The released tag and official portal were
not updated by this work.

Environment: existing local macOS 27.2 arm64/Python 3.11.7 and Chrome 159.0.8154.59;
unchanged pinned frontend dependencies. Node 26.15.0/npm 11.21.3 remain the previously
documented toolchain deviation. No additional platform campaign was run.

- TypeScript checking, bundle generation and **14 frontend tests passed**.
- **52 browser assertion groups passed**: the prior 49 Mermaid groups plus three
  control groups under RSP-TST-321. Actual Chrome wheel and Ctrl-wheel events were
  trusted and default-prevented in the viewport. Cursor anchoring, zoom bounds,
  delta modes, unaffected browser/page zoom, page scrolling outside the viewport,
  reset, keyboard menu/copy/Escape, outside dismissal, light/dark styling and
  narrow/full-screen operation passed. At 360px the four icon buttons fit on one
  row and retain accessible names/tooltips; desktop labels remain visible.
- Existing RSP-TST-320/321/323 lifecycle checks passed with the new menu: three real
  BFCache restores (back, forward, back), three separately identified simulated
  timing cycles, pending PNG cancellation, deferred visibility, URL revocation and
  held native-result rejection. Test helpers now enter the actions menu; stale
  download assertions inspect DOM presence even when the expander is closed.
- **51 Python tests passed, one native Windows-only case skipped** in
  `tests/m3/test_mermaid.py`, `tests/m3/test_portal_detail.py` and
  `tests/m32/test_onboarding.py`. These cover affected Markdown, raster/detail and
  installed-guide obligations, including the TST-137/138 raster/SVG regression
  assertions in the existing detail suite. Guide export/check passed outside the checkout.
- The installed wheel's changed JS/CSS/guide resources match the source bytes;
  the generated portal inventory passed verification. Engineering validation
  remains valid/compliant/complete with 39 files, 614 artifacts and zero diagnostic
  identities. All existing engineering records and definition coverage are
  unchanged.

The controller's wheel and Ctrl-wheel paths were exercised through Chrome
automation; no physical trackpad gesture was performed manually. Synthetic delta
modes and extreme bounds are application-path checks, not hardware qualification.
Screenshots in both themes were inspected. Native security settings, CSP,
dependencies, source admission and export serialization were not changed; their
unaffected accepted evidence is reused. The unrelated accepted TST-203/TST-206
failures and deferred BFCache automation recommendation are untouched. No new
product failure remains in the affected checks. Subsequent release and
publication remain separate decisions.


## Owner integration authorization

On 2026-12-15 the owner instructed: “livre cela sur main. Ca sera dans la prochaine
livraison”. This explicitly authorizes integration of candidate
`89d2cf854c278068367ca7ea0fb3950646960653` into `main` for the next release.
The tested implementation and captured verification are unchanged and reused.
No independent review or engineering-artifact approval is inferred from this
instruction. Integration does not create a release, change the existing v0.5.1
tag/assets or update the official portal. The version decision and publication
remain deferred to the next authorized delivery. Preserve `work-m5.1`.
