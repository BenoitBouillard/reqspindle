# M3.3 — Rich Markdown and Engineering Diagrams: functional decisions

## Status and authority

The project owner established M3.3 and selected Mermaid on 2026-12-14 (roadmap decision commit `c83dc9db09ae36998de70848ccfca69b55df50b7`). In the subsequent functional-definition discussion the owner explicitly agreed to decisions 01–06 (option A for 06), 07–10 as recommended, and 11–15 as recommended after clarification of the security risks and the proportionality of the isolation requirement. This record captures functional decisions as of 2026-12-15. It is not approval of a complete specification, architecture, implementation plan, or implementation authorization.

M3.3 extends the existing static portal on the M5 baseline, independently of M5.1. Existing engineering validation, deterministic generation, offline consultation, relocatability, security and publication obligations remain applicable unless explicitly revised and approved.

## Owner-approved decisions

| ID | Decision | Rationale |
| --- | --- | --- |
| M3.3-01 | Mermaid is the sole diagram engine in M3.3. | Avoid multiple engines and additional user runtime dependencies. |
| M3.3-02 | Recognize standard fenced Markdown blocks with the `mermaid` language identifier; no artifact data model extension. | Keep diagrams textual, versionable and portable. |
| M3.3-03 | Support these blocks on all existing portal-rendered Markdown surfaces, regardless of artifact kind or source repository. | Consistent rendering for local and federated content; no new Markdown ingestion surface implied. |
| M3.3-04 | Support diagram types available in the bundled Mermaid version, subject to security restrictions. | Do not artificially restrict the feature to UML. Document actual version support and experimental syntax limitations. |
| M3.3-05 | No graphical diagram editor in the portal. | Preserve read-only consultation. |
| M3.3-06 (A) | Author-maintained diagrams only; defer automatic generation from the engineering graph. | Keep M3.3 focused and avoid duplicating graph exploration capabilities. |
| M3.3-07 (B) | Render diagrams in the browser during consultation; do not generate SVG during `reqspindle build`. | Preserve the Python installation and static output architecture. |
| M3.3-08 (B) | Render on demand when a diagram becomes visible. | Avoid unnecessary initial rendering work. |
| M3.3-09 (C) | Provide responsive display, source viewing and copying, full-screen enlargement, zoom and pan, and SVG and PNG exports. | Support consultation and reuse in engineering documents. |
| M3.3-10 (C) | Integrate with light and dark portal themes and the shared visual language; do not infer engineering lifecycle status from diagram elements. | Maintain visual consistency without confusing illustrative content with structured engineering facts. |
| M3.3-11 (A) | Do not validate Mermaid syntax in `reqspindle validate`. | Separate documentary rendering from engineering validity and avoid requiring JavaScript in the Python validator. |
| M3.3-12 (B) | On rendering failure, show a local error and preserve accessible diagram source; keep remaining page content usable. | Contain individual diagram failures. |
| M3.3-13 (A) | Invalid Mermaid syntax alone does not block portal generation or publication. | Consistent with browser rendering and independent engineering validation. Existing security and publication gates still apply. |
| M3.3-14 (C) | Treat diagram input as untrusted and render each diagram in an isolated environment with enforced security configuration. Neutralize or reject unauthorized active content, external resources and configuration bypasses. | Protect portal integrity and confidentiality. Native Mermaid and browser protections may satisfy the requirement if verified; no bespoke mechanism is mandated. |
| M3.3-15 (B) | Apply ReqSpindle-defined resource limits, without new project configuration. | Protect browser availability while keeping configuration simple. |

## Design and verification questions

- Identify all existing Markdown rendering surfaces and preserve other fenced code blocks and existing safe Markdown behavior.
- Select and pin the actual bundled Mermaid release, verify supported diagram types and document beta or unsupported features. Do not promise support for syntax not present in the selected release.
- Establish isolation and enforced security configuration, including prevention of unauthorized network requests and unsafe exported SVG. Verify compatibility with full-screen, zoom/pan, theme changes and SVG/PNG exports.
- Define practical resource limits, including input and rendering workload; verify graceful containment of excessive or invalid input. Do not introduce new engineering validity ceilings.
- Preserve deterministic generated portal files, local assets, root and nested HTTP deployment and read-only source repositories. Browser-generated SVG is not itself a generated portal build file.
- Complete distribution, documentation and compatibility decisions and define normative requirements and acceptance cases. Obtain independent specification review and explicit owner approval before implementation authorization.

No implementation or verification results are asserted by this decision record.
