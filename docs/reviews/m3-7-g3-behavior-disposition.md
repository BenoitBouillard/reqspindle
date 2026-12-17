# M3.7 — Owner disposition of print and filter behavior before G3

Date: 2026-12-17. Owner: Benoit Bouillard.

Implementation candidate: `7c331c361bf1c247a609826d55937b6dbcf1b6f8` (`work-m3.7`). Evidence: [M3.7 implementation and verification evidence](../verification/m3-7-implementation.md), including the post-walkthrough corrections. The candidate was verified on GitHub.

In the M3.7 ChatGPT conversation, immediately after the scoped recommendation to accept the current exploration print behavior, the filter-chip placement, the limitation of direct browser printing, and the active theme of printed diagrams, the owner replied:

> oui, on ne change rien. J'accepte

## Accepted dispositions

| Item | Owner disposition |
| --- | --- |
| Exploration graph printing | Accept printing the current view, clipped to the printable width as documented, without printing nodes outside the viewport or forcing a refit. Existing textual alternatives print only if opened. No new graph export or automatic expansion. |
| Filter selections | Accept individual removal labels under the toolbar, outside the collapsible Filters panel, so the active selection remains visible when that panel is closed. |
| Native browser print | Accept the documented best-effort limitation of direct browser printing (Ctrl+P): rendering pending diagrams is started but not awaited. The shared Print / PDF action is the reliable path for drawing pending diagrams before calling print. |
| Diagram theme | Accept retention of the active diagram theme in print, including dark-theme diagrams, subject to readability. |

No product or specification change is requested to resolve these four points. Preserve the approved scope and all unaffected verification obligations. Reuse valid earlier regression results only after assessing their applicability to the final candidate; the independent reviewer should examine the post-correction impact on diagram lifecycle and other affected behavior without mandating redundant full-suite execution.

These dispositions accept the specified behavior and documented limitations only. They are **not G3 acceptance**, an assertion of passed unexecuted tests, an authorization to integrate, release or publish, or acceptance of any unrelated review finding. Independent G3 review and explicit owner acceptance/integration authorization remain required.
