# M3.3 Mermaid rendering — technical design proposal

Status: draft for design review; not implementation authorization.

Approved functional baseline: `c27e29091b86e7177cf56f5e90765a1b51d09cfa`. See [functional decisions](../planning/m3-3-decisions.md), [specification approval](../reviews/m3-3-specification-approval.md), RSP-REQ-338–344 and RSP-TST-319–324. The owner reported validation of the clean, synchronized worktree at this baseline on 2026-12-15: 38 files, 613 artifacts, zero diagnostics, valid integrity, compliant policies and complete evaluation. No new implementation tests were executed.

## Proportionate security approach

The owner agreed to prefer simple build-time Markdown checks and established Mermaid/browser protections over a bespoke security subsystem. This does not amend RSP-REQ-343 or remove its isolation obligation. Existing M3 security, media and publication contracts remain applicable.

- Extend the existing closed Markdown token renderer in `src/reqspindle/portal/render.py`. Recognize the fenced Mermaid language, emit a controlled placeholder with inert escaped source and check straightforward input bounds and disallowed configuration or features before browser rendering. Keep the original source accessible, including for rejected blocks. Do not write a Mermaid grammar or invoke Mermaid at build time. Build-time checks are defense in depth, not proof of safe execution.
- Reuse the deferred frontend asset loading pattern and compile a separate local renderer through the existing frontend toolchain. Pin a maintained, patched Mermaid release and its locked dependencies. Include the renderer and required local assets and notices in the wheel, generated asset inventory and generation proof. No user-side Node, CDN or remote fetch.
- Prefer the native security configuration, disable authored overrides of security-sensitive settings and active interactions, and reuse the browser's CSP and isolation mechanisms. Evaluate native sandbox support first; if insufficient, consider one reusable isolated rendering context with sequential jobs and state reset rather than a dedicated iframe for every diagram. The actual choice must satisfy the approved isolation outcome, not merely avoid active SVG in the final display. Do not weaken the parent portal's script or resource policy. No bespoke sanitizer or parser if an established mechanism suffices.
- Prefer displaying a checked, self-contained SVG as an image instead of inserting arbitrary renderer output into the parent DOM, if compatible with the supported diagram families and controls. Image-context restrictions do not protect the rendering phase or standalone SVG exports; independently enforce safe SVG output, including external references, active content and styles. Derive PNG from the same accepted image. Keep export failure local.
- Use native size and edge limits where available, a bounded rendering queue and proportionate per-diagram and cumulative page workload bounds. Check before expensive work; an iframe or timer alone does not guarantee recovery from a synchronous long task. Establish effective containment with targeted evidence rather than inventing a complex resource scheduler.
- Preserve lazy rendering, responsive display, theme integration, keyboard-accessible source/copy, enlargement, zoom/pan and both exports. Use existing portal controls where practical. Preserve ordinary fenced code, authored raster admission, static hosting, relocatability, determinism and all validation/publication gates. Rejected or invalid diagram input is a local presentation failure, not a new engineering diagnostic or gate.

## Targeted feasibility checks before finalizing design

1. Select the exact Mermaid release, review dependency notices and advisories, and verify a local isolated render with the portal CSP, including configuration override prevention. Confirm which native sandbox or browser isolation approach actually satisfies the requirement; reject silent weakening of isolation.
2. Confirm a representative range of diagrams can be displayed and exported as self-contained, safe SVG and PNG under both themes, without remote resources. Reuse an established output control where sufficient.
3. Establish practical input, individual and cumulative workload limits and demonstrate that excessive or invalid input does not make the portal unusable. Record the limitations of the chosen approach.

Use the smallest executable checks needed to resolve these uncertainties; no parallel portal prototype. Record version-specific restrictions, selected design and numeric limits in the completed design and implementation plan. If a simpler solution cannot satisfy an approved requirement, seek an explicit owner amendment rather than reinterpret it.

## Review recommendation disposition

| Finding | Design/verification action |
| --- | --- |
| NB-01 | Include cumulative diagram workloads in resource protection and TST-323 verification. |
| NB-02 | Verify pinned assets in installed wheel and generated inventory; no Mermaid rendering during build (TST-320). |
| NB-03 | Retain TST-057/137/138 raster-only assertions for authored image references and all unaffected security checks; distinguish trusted renderer output. |
| NB-04 | Record pinned Mermaid version, dependencies, licenses, notices, security advisory review and enforced configuration. |

The four recommendations remain open until the corresponding evidence exists. No approved artifact content is changed by this proposal.

References for design investigation: [Mermaid configuration](https://mermaid.js.org/config/configuration), [security levels](https://mermaid.js.org/config/usage), [configuration schema](https://mermaid.js.org/config/schema-docs/config), [SVG image-context restrictions](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image).
