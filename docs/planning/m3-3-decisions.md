# M3.3 — Rich Markdown and Engineering Diagrams: functional decisions

## Status and authority

The project owner established M3.3 and selected Mermaid on 2026-12-14 (roadmap decision commit `c83dc9db09ae36998de70848ccfca69b55df50b7`). In the subsequent functional-definition discussion the owner explicitly agreed to decisions 01–06 (option A for 06), 07–10 as recommended, and 11–15 as recommended after clarification of the security risks and the proportionality of the isolation requirement. On 2026-12-15 the owner also prioritized M3.3 delivery before completion of M5.1 and approved decisions 16–20 and the proportionate functional scope (seven new requirements, two proposed amendments, six acceptance cases, no new actors or use cases). This record captures functional decisions as of 2026-12-15. The functional specification and exact amendments were subsequently approved by the owner at the reviewed revision; see the [approval record](../reviews/m3-3-specification-approval.md). On 2026-12-15 the owner approved the targeted security amendment at the reviewed revision 4b8954b; see the [security amendment approval](../reviews/m3-3-security-amendment-approval.md). The final amendment to decisions 04, 09, 14 and 15 and the implementation plan were approved at the reviewed revision bc3ba0c; see the [final approval record](../reviews/m3-3-final-specification-plan-approval.md). The revised decisions below supersede earlier versions. Implementation authorization remains separate.

M3.3 extends the existing static portal on the M5 baseline, independently of M5.1. Existing engineering validation, deterministic generation, offline consultation, relocatability, security and publication obligations remain applicable unless explicitly revised and approved.

## Owner-approved decisions

| ID | Decision | Rationale |
| --- | --- | --- |
| M3.3-01 | Mermaid is the sole diagram engine in M3.3. | Avoid multiple engines and additional user runtime dependencies. |
| M3.3-02 | Recognize standard fenced Markdown blocks with the `mermaid` language identifier; no artifact data model extension. | Keep diagrams textual, versionable and portable. |
| M3.3-03 | Support these blocks on all existing portal-rendered Markdown surfaces, regardless of artifact kind or source repository. | Consistent rendering for local and federated content; no new Markdown ingestion surface implied. |
| M3.3-04 | Support diagram types available in the bundled Mermaid version, subject to security restrictions. Image references within Mermaid diagrams are outside the supported authoring scope; ordinary Markdown image handling remains unchanged. | Do not artificially restrict the feature to UML. Document actual version support and experimental syntax limitations. |
| M3.3-05 | No graphical diagram editor in the portal. | Preserve read-only consultation. |
| M3.3-06 (A) | Author-maintained diagrams only; defer automatic generation from the engineering graph. | Keep M3.3 focused and avoid duplicating graph exploration capabilities. |
| M3.3-07 (B) | Render diagrams in the browser during consultation; do not generate SVG during `reqspindle build`. | Preserve the Python installation and static output architecture. |
| M3.3-08 (B) | Render on demand when a diagram becomes visible. | Avoid unnecessary initial rendering work. |
| M3.3-09 (C) | Provide responsive display, source viewing and copying, full-screen enlargement, zoom and pan, and SVG and PNG exports. SVG and PNG exports apply to supported, successfully rendered diagrams without image references. Detected image-bearing and rejected diagrams are not exportable. | Support consultation and reuse in engineering documents. |
| M3.3-10 (C) | Integrate with light and dark portal themes and the shared visual language; do not infer engineering lifecycle status from diagram elements. | Maintain visual consistency without confusing illustrative content with structured engineering facts. |
| M3.3-11 (A) | Do not validate Mermaid syntax in `reqspindle validate`. | Separate documentary rendering from engineering validity and avoid requiring JavaScript in the Python validator. |
| M3.3-12 (B) | On rendering failure, show a local error and preserve accessible diagram source; keep remaining page content usable. | Contain individual diagram failures. |
| M3.3-13 (A) | Invalid Mermaid syntax alone does not block portal generation or publication. | Consistent with browser rendering and independent engineering validation. Existing security and publication gates still apply. |
| M3.3-14 (B, amended) | Treat diagram input as untrusted and enforce native Mermaid strict security mode and protected settings, preserving existing portal security boundaries. No separate rendering isolation or iframe. Native rendering may retrieve authored same-origin image references before detection; this residual risk is accepted solely for Mermaid rendering. Preserve off-origin automatic retrieval restrictions and ordinary Markdown admission. | Proportionate to current single-user, non-commercial usage; residual risks explicitly accepted. |
| M3.3-15 (B, amended) | Use fixed native Mermaid resource limits and ordinary lazy rendering, without new project configuration or custom complexity analysis or scheduler. Check raw source length before rendering to avoid the native text-limit replacement being treated as an exportable diagram; retain the native limits. | Keep resource protection proportionate; no absolute execution-time guarantee. |
| M3.3-16 (A) | Bundle a fixed Mermaid release in the installed ReqSpindle package and generated portal; no download or separate runtime installation. | Preserve offline use and reproducibility. |
| M3.3-17 (A) | Enable Mermaid Markdown rendering without new project configuration. | Avoid unnecessary configuration and migration. |
| M3.3-18 (B) | Extend the version-matched Engineering Guide with examples, supported syntax, and restrictions; refer to upstream documentation for detail. | Support human and AI authors without duplicating an entire upstream guide. |
| M3.3-19 (A) | Treat diagram labels, including artifact IDs, as documentary text; no automatic artifact navigation or graph relationships. | Preserve typed engineering facts as the authoritative source. |
| M3.3-20 (B) | Load the Mermaid library only when a diagram needs rendering. | Avoid unnecessary cost on pages without diagrams or before rendering is needed. |

## Proportionate specification scope

The owner agreed to reuse RSP-UC-002, RSP-UC-017 and RSP-UC-018, and the existing guide-consultation use case RSP-UC-028 where applicable. No new actors, use cases, components, CLI commands, configuration keys, schemas, validation rules or policies are introduced. Existing static hosting, relocatability, determinism, media and publication obligations remain applicable. M3.3 is prioritized before completion of M5.1; preserve the M5.1 branch and reconcile the delivered baseline when resuming it. Release numbering remains subject to separate owner authorization.

Approved requirements: RSP-REQ-338–344 in [m3-3.yaml](../requirements/m3-3.yaml). Approved acceptance definitions: RSP-TST-319–324 in [m3-3.yaml](../../tests/acceptance/m3-3.yaml). The ID ranges follow the checked M5.1 requirement and test catalogues to avoid their known IDs.

### Approved amendments to existing requirements

These exact additions were reviewed and explicitly approved, and are applied to the existing approved YAML records. Existing obligations and unaffected regression tests remain in force.

- **RSP-REQ-088:** append to the existing description: "The controlled Mermaid rendering defined by RSP-REQ-338 and RSP-REQ-343 is an authorized extension; only the trusted portal renderer may generate diagram markup. It does not authorize authored executable markup, arbitrary SVG references in ordinary Markdown or active embeds. As a limited exception, native Mermaid rendering may retrieve authored same-origin image references before an unsupported diagram is identified; these references are outside the supported diagram authoring scope and do not enter the ordinary Markdown resource admission or copy process. Off-origin automatic retrieval remains prohibited."
- **RSP-REQ-170:** append to the existing description: "Recognize and display authored Mermaid blocks as specified by RSP-REQ-338 through RSP-REQ-343, preserving other Markdown rendering and existing security boundaries."


The final amendments to RSP-REQ-088, RSP-REQ-341, RSP-REQ-343 and RSP-TST-323 are defined in section 2 of the [approved implementation plan](m3-3-implementation-plan.md). The earlier REQ-088 addition above incorporates its final replacement sentence and limited exception.

## Remaining verification obligations

- Identify all existing Markdown rendering surfaces and preserve other fenced code blocks and existing safe Markdown behavior.
- Select and pin the actual bundled Mermaid release, verify supported diagram types and document beta or unsupported features. Do not promise support for syntax not present in the selected release.
- Use the approved native configuration and CSP adjustment; verify supported standalone exports and the explicit same-origin exception under the final contract. Historical F-01/F-02 results remain FAIL against the previous contract. Verify compatibility with full-screen, zoom/pan, theme changes and SVG/PNG exports.
- Use the selected native limits and raw source guard; verify reported errors and representative multi-diagram workloads; document native protection limitations and absence of isolation (NB-06). Do not introduce new engineering validity ceilings.
- Preserve deterministic generated portal files, local assets, root and nested HTTP deployment and read-only source repositories. Browser-generated SVG is not itself a generated portal build file.
- The implementation plan is approved. Retain NB-01 through NB-06, the final review verification points and the full applicable regression suite; obtain separate implementation authorization.

No implementation or verification results are asserted by this decision record.
