# M3.3 Mermaid rendering — technical design

Status: final specification amendment and implementation plan approved at reviewed revision bc3ba0c. See [final approval](../reviews/m3-3-final-specification-plan-approval.md) and [approved implementation plan](../planning/m3-3-implementation-plan.md), which supersede earlier conflicting normative or technical details below. F-01/F-02 remain FAIL against the previous contract; their dispositions are approved, with implementation verification pending. No implementation authorization.

Approved functional baseline: `c27e29091b86e7177cf56f5e90765a1b51d09cfa`. See [functional decisions](../planning/m3-3-decisions.md), [specification approval](../reviews/m3-3-specification-approval.md), RSP-REQ-338–344 and RSP-TST-319–324. The owner reported validation of the clean, synchronized worktree at this baseline on 2026-12-15: 38 files, 613 artifacts, zero diagnostics, valid integrity, compliant policies and complete evaluation. No new implementation tests were executed.

## Owner direction: simplify diagram security

The owner directed:

> Je suis d'accord pour la simplification: on ne fait rien de plus que ce que Mermaid rend possible. Pas d'iframe.
> On reste pragmatique: pour l'instant je suis le seul utilisateur et le but n'est pas de faire un produit commercial.

Use the built-in Mermaid controls and retain the existing portal security boundaries. Do not introduce an iframe, a separate rendering context, a custom sanitizer, a second Mermaid parser or a security subsystem for diagrams. This is a deliberate scope reduction for the current single-user, non-commercial context, not a claim that the resulting renderer is immune to hostile input. Mermaid defects, expensive layouts and unsafe standalone exports remain potential residual risks; reconsider this decision if the trust or exposure model changes. Existing portal and publication obligations remain applicable. The owner explicitly approved the amendment and accepted the residual risks at the reviewed revision 4b8954b.

## Historical initial security amendment (superseded where amended by the final plan)

- M3.3-14: replace option C with option B — enforce the native Mermaid security configuration; no separate rendering isolation or iframe.
- M3.3-15: retain fixed, non-user-configurable resource protection, limited to Mermaid's native controls and ordinary lazy rendering. No custom complexity analysis or scheduler.

The approved replacement description of RSP-REQ-343 is:

> ReqSpindle shall render Mermaid diagrams using the bundled engine's native strict security mode, protected security settings and native input-size and edge limits. Preserve the existing controlled Markdown and portal security boundaries, including the prohibition on automatic external retrieval. When the renderer rejects a diagram or reports a limit violation, apply the local failure behavior of RSP-REQ-342. No separate rendering isolation or custom diagram security subsystem is required.

The approved replacement steps and expected fields of RSP-TST-323 are:

- Steps: Exercise representative HTML/script and CSS injection attempts, configuration overrides, active links, external resource references and inputs at and beyond the selected native Mermaid limits. Observe network requests and existing portal content. Exercise several diagrams on one page and ordinary consultation following a reported failure.
- Steps: Inspect representative SVG and PNG exports and open them independently of the portal; check for unauthorized active content and external resource retrieval. Attempt to export rejected content; verify that no export is produced.
- Expected: The selected native security settings remain enforced for the tested input. The tested diagrams do not introduce unauthorized active content, external retrieval or modifications of unrelated portal content. Native limit violations and reported rendering errors produce local explanatory states with accessible source. The tested exports contain no unauthorized active content or external dependencies. Normal page consultation and supported diagrams remain usable in the exercised scenarios. Rejected diagrams cannot be exported.

Retain the existing test ID, method, level, title, description and verifies relationships. The test is representative verification of the chosen integration, not a security certification or guarantee against arbitrary denial of service. The existing requirements for safe controlled Markdown, offline operation, independent export usability and localized reported rendering failures remain applicable; if the native approach fails them, report the gap rather than silently relaxing them.

NB-01: use existing lazy rendering and consider sequential rendering to avoid unnecessary concurrent work; test representative multi-diagram use, but do not require a separate resource scheduler or an absolute time bound. NB-02 through NB-04 remain unchanged.

## Technical approach (initial design; final details in approved plan)

- Extend the existing closed Markdown token renderer in `src/reqspindle/portal/render.py`. Recognize the fenced Mermaid language and emit controlled HTML with inert escaped source. Keep original source accessible. Do not execute Mermaid at build time or develop Mermaid-specific syntax validation in Python.
- Compile a separate local renderer through the existing frontend toolchain and reuse the deferred asset loading pattern. Select and pin a maintained, patched Mermaid release and its locked dependencies. Include the renderer, local assets and notices in the wheel, generated asset inventory and generation proof. No user-side Node, CDN or remote fetch.
- Render in the normal portal document using Mermaid's native strict configuration and protected settings, including native size and edge limits. No iframe or separate rendering sandbox. Retain the existing CSP's protections; any narrow compatibility adjustment must be justified and must not permit unauthorized active content or external retrieval.
- Use Mermaid's generated SVG for display and ordinary browser APIs for SVG/PNG export. No additional custom SVG security engine. Verify representative exported images against the retained security and offline usability obligations. Keep export failure local.
- Preserve lazy rendering, responsive display, theme integration, keyboard-accessible source/copy, enlargement, zoom/pan and both exports. Reuse existing portal controls where practical. Preserve ordinary fenced code, authored raster admission, static hosting, relocatability, determinism and all validation/publication gates. Rejected or invalid diagram input is a local presentation failure, not a new engineering diagnostic or gate.

## Remaining verification work

The approved implementation plan establishes Mermaid 12.4.1, the native configuration and CSP changes, the limited same-origin image retrieval exception, image-bearing output exclusion, source length guard and error classification. No further feasibility investigation or review is required before baseline validation and separate implementation authorization. Verify the revised contract during implementation; report material incompatibilities rather than bypass existing obligations. Record version-specific limitations in the Engineering Guide.

| Finding | Design/verification action |
| --- | --- |
| NB-01 | Representative multi-diagram consultation and native-limit verification; no custom scheduler. |
| NB-02 | Verify pinned assets in installed wheel and generated inventory; no Mermaid rendering during build (TST-320). |
| NB-03 | Retain TST-057/137/138 raster-only assertions for authored image references and all unaffected security checks; distinguish trusted renderer output. |
| NB-04 | Record pinned Mermaid version, dependencies, licenses, notices, security advisory review and enforced configuration. |

NB-05 retains a negative export check for rejected diagrams in TST-323. NB-06 requires the Engineering Guide to document native resource protection limitations and absence of rendering isolation. No recommendation is asserted verified. The final approved amendments are applied to the requirements and acceptance catalogues; see the final plan for the exact current text and final review verification points.

References: [Mermaid configuration](https://mermaid.js.org/config/configuration), [security levels](https://mermaid.js.org/config/usage), [configuration schema](https://mermaid.js.org/config/schema-docs/config).
