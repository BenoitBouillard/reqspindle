# M3.3 — Targeted feasibility disposition and implementation plan

Status: approved by the owner at reviewed revision bc3ba0c; see the [final approval record](../reviews/m3-3-final-specification-plan-approval.md). No implementation authorization.

Baseline: `3d9fcf3fd00512f36c983290c6c4c832ceb18328`. Approved security amendment: `d0b1a067e0b81e37d87857513f407486d5772349`. Evidence: [M3.3 feasibility](../verification/m3-3-feasibility.md). The owner agreed on 2026-12-15 to limit supported diagrams to those without image references, retain SVG/PNG export, accept residual same-origin image retrieval during native Mermaid rendering, and use only a simple output check and raw source-length guard. The exact normative amendments below and the six-step plan are approved.

## 1. Disposition of feasibility findings

- F-01 remains FAIL against the previous contract. The observed minimum CSP adjustment is feasible. A native Mermaid renderer may retrieve authored same-origin images, including arbitrary SVG references, before output is available. The approved exception is confined to this renderer; it does not authorize ordinary Markdown SVG admission, arbitrary authored HTML/scripts/styles, resource collection, or off-origin automatic retrieval. Same-origin includes paths outside the portal directory if served on that origin. The owner accepts this residual risk for the current trusted-project usage; reconsider if exposure or trust assumptions change.
- F-02 remains FAIL against the previous contract. Reference-free representative diagrams exported successfully. Image references are unsupported, and detected image-bearing outputs shall not be exported. A simple check of the returned diagram DOM, including SVG image/feImage elements and any HTML img elements, is sufficient as the approved scope guard; it is not a general sanitizer, pre-render network prevention, or exhaustive detection of all resource dependencies. The unsupported state preserves source and an explanation; the simplest implementation may discard the preview after rendering. No image inlining or custom parser. The revised contract still requires supported exported diagrams to be faithful and independent.
- Native text-limit substitution: check raw source length before rendering, retain the native limits, and treat reported native limit/error output as failed, not exportable. Verify the pinned version's error signaling, including the observed resolved replacement SVG. Do not rely solely on promise resolution to mark success.
- The previous experimental results are retained unchanged. These approved dispositions do not turn either experiment into a PASS. They establish a narrowed design path; implementation/acceptance evidence for the revised contract remains outstanding.

## 2. Approved exact specification amendments

No new artifact IDs, changes to status, actors, components, policies, schemas, configuration or commands. Preserve all unaffected fields and links. These are normative scope changes, not waivers or completed tests.

### Decisions

- M3.3-04: append: "Image references within Mermaid diagrams are outside the supported authoring scope; ordinary Markdown image handling remains unchanged."
- M3.3-09: append: "SVG and PNG exports apply to supported, successfully rendered diagrams without image references. Detected image-bearing and rejected diagrams are not exportable."
- M3.3-14: append: "Native rendering may retrieve authored same-origin image references before detection; this residual risk is accepted solely for Mermaid rendering. Preserve off-origin automatic retrieval restrictions and ordinary Markdown admission."
- M3.3-15: append: "Check raw source length before rendering to avoid the native text-limit replacement being treated as an exportable diagram; retain the native limits."

### RSP-REQ-088 — replace only the last sentence of the description

Replace "It does not authorize authored executable markup, arbitrary SVG references or active embeds." with:

> It does not authorize authored executable markup, arbitrary SVG references in ordinary Markdown or active embeds. As a limited exception, native Mermaid rendering may retrieve authored same-origin image references before an unsupported diagram is identified; these references are outside the supported diagram authoring scope and do not enter the ordinary Markdown resource admission or copy process. Off-origin automatic retrieval remains prohibited.

The rest of REQ-088 remains unchanged, including the authorized raster subset and authored source fidelity. REQ-170 continues to preserve these updated security boundaries. REQ-171/172 are not amended.

### RSP-REQ-341 — replace the description

> The portal shall let the reader export a supported, successfully rendered Mermaid diagram without image references as SVG or PNG without an external service. Each exported image shall represent the full rendered diagram, remain usable independently of the portal, and comply with the diagram security restrictions. Detected image-bearing diagrams and rejected or failed diagrams shall not be exportable; explain the unavailability to the reader.

### RSP-REQ-343 — append to the existing description

> Image references within Mermaid diagrams are unsupported; apply the limited same-origin retrieval exception in RSP-REQ-088. Identify image-bearing renderer output using a simple output check and prevent its export, preserving source and an explanatory local state. Check raw source length before invoking Mermaid and treat native limit or error results as failures, including replacement error diagrams returned without rejection. No exhaustive image-reference detection, custom parser or sanitizer is required.

REQ-338/342/344 already establish supported syntax restrictions, localized failure behavior and authoring guidance; retain their text.

### RSP-TST-323 — replace steps and expected fields

Steps:
- Exercise representative HTML/script and CSS injection attempts, configuration overrides, active links, off-origin image references and same-origin PNG/SVG references. Observe requests and unrelated portal content; distinguish attempted/blocked requests from actual retrieval. Exercise multiple diagrams on one page and ordinary consultation after a failure.
- Exercise raw source at and beyond the selected limit (including comment-heavy source), native edge limits and native error-result handling. Attempt to export rejected, failed and detected image-bearing diagrams.
- Export representative supported reference-free diagrams as SVG and PNG, open independently of the portal and verify full faithful output, no unauthorized active content and no automatic resource dependencies. Retain the applicable ordinary Markdown raster and SVG rejection regressions.

Expected:
- Protected native settings remain enforced; tested input does not introduce unauthorized active content, off-origin automatic retrieval or changes to unrelated portal content. Same-origin image retrieval during native Mermaid rendering is permitted by the narrow REQ-088 exception, but detected image-bearing output is marked unsupported, source and explanation remain accessible, and no SVG/PNG export is produced. Ordinary Markdown resource admission remains unchanged.
- Raw source over the selected limit is rejected before Mermaid invocation; native limit violations and reported errors, including replacement error diagrams, produce local explanatory states with accessible source and no export. Normal page consultation and supported diagrams remain usable in the exercised scenarios.
- Tested supported exports are faithful, independently usable and have no unauthorized active content or automatic resource dependencies.

Keep all existing verifies relationships. TST-321 continues to cover both export formats for supported diagrams and the consultation controls. TST-057/137/138 continue to cover ordinary authored image references and unaffected security assertions; no general weakening of those tests.

## 3. Approved implementation plan

1. **Dependency and bundle.** Pin Mermaid 12.4.1 and regenerate the existing frontend lock. Review actual resolved versions, notices and advisories (including ELK EPL-2.0 option and source availability obligations; DOMPurify Apache-2.0 option). Reuse esbuild separate lazy-loaded bundle, existing content-addressed static asset generation, generation proof, inventory and wheel package data. No runtime Node, remote service, remote font/icon, or CDN. Use the existing toolchain; report any deviation from its documented version, not an unrelated upgrade. The disposable experiment lock is not the production lock.
2. **Markdown integration.** Extend the existing closed token renderer in `src/reqspindle/portal/render.py` for standard fenced mermaid blocks. Emit controlled markup with escaped source; preserve ordinary fences and source fidelity. No syntax checking or Mermaid execution in validate/build. Integrate with all existing Markdown surfaces, including federated sources.
3. **Browser integration.** Reuse the deferred asset loading pattern in `frontend/src/app.ts`; render on visibility, sequentially where practical. Use normal document rendering with the native strict configuration recorded in the evidence: protected settings, htmlLabels false, maxTextSize 50000, maxEdges 500, startOnLoad false, suppressErrorRendering true, local fonts, arrowMarkerAbsolute false. Apply light/dark theme through application configuration without enabling security-sensitive overrides. Guard raw source with a 50,000 UTF-16 code-unit limit before invoking Mermaid (matching JavaScript string length). Handle native errors and limits, including resolved error SVG, in the existing local failure model. Inspect output for image-bearing elements before enabling export; no custom sanitizer, parser, iframe, scheduler or security subsystem.
4. **CSP.** Use the tested minimum changes: `style-src 'self'; style-src-elem 'self' 'unsafe-inline'; style-src-attr 'unsafe-inline'`, and `img-src 'self' blob:` for image/rasterization. Keep all other directives unchanged. These style allowances are document-wide; retain the controlled Markdown renderer and native protected settings. Do not enable inline/eval scripts, remote hosts, data image sources or frame/object permissions. Verify actual behavior and report a concrete conflict if further relaxation is needed.
5. **Consultation and exports.** Reuse existing controls/dialog patterns and CSS for responsive display, source viewing/copy, enlargement, keyboard access, zoom/pan, theme changes and local errors. Use browser SVG serialization with explicit dimensions and standard Blob/image/canvas PNG conversion. Export the full supported diagram independently of viewport zoom. Do not export rejected, failed or detected image-bearing diagrams. Keep failures local; no image inlining or remote resource access. Document that strict does not disable all user-activated HTTPS links and that native limits are not execution-time/memory guarantees.
6. **Documentation and verification.** Extend the version-matched Engineering Guide with supported syntax, image restriction, same-origin residual risk, absence of isolation, native limit limitations, error/export behavior and examples. Execute targeted acceptance definitions TST-319–324 and applicable portal regressions including TST-057/137/138, packaging, inventory, repeat generation, root/nested offline hosting and federated Markdown. Cover native configuration and multi-diagram behavior (NB-01), installed bundle and no build-time rendering (NB-02), ordinary Markdown regressions (NB-03), dependency notices (NB-04), rejected export (NB-05) and documented residual limitations (NB-06). Use one suitable environment under existing verification policy; no additional security campaign or broad platform matrix.

## 4. Gate and final review verification points

Independent review concluded READY_FOR_APPROVAL for both the amendment and plan, with no blockers or additional experiments or review rounds. The owner approved both. Do not repeat valid experiments solely for review. The previous feasibility results are sufficient evidence of the reference-free path, not proof of full implementation or acceptance. The simple guards and retained security/export outcomes must be verified during implementation. If they cannot be satisfied, report the concrete conflict for owner decision. Validate the resulting amended baseline and obtain separate explicit implementation authorization before production changes.

Retain the full applicable end-of-implementation regression suite under the existing verification execution policy. The final review adds the following verification points within the existing scope:

- Invalidate previous exportable results after failed rendering or theme updates.
- Exercise raw source boundaries, comment-heavy input and UTF-16 counting semantics.
- Verify representative permitted and prohibited navigation under native Mermaid link handling.
- Release application-owned Blob URLs and temporary references, including after failed export.
- Verify actual production bundled dependency versions, licenses and notices.
