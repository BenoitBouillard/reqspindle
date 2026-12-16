# M3.4 integration and release authorization

Date: 2026-12-16. Branch: `work-m3.4`.

Following [implementation acceptance](m3-4-implementation-acceptance.md) and [accepted baseline validation](m3-4-accepted-baseline-validation.md), the owner was offered integration into main and publication of the updated official Engineering Portal, without necessarily creating a new product release. The owner responded:

> on fait une nouvelle release. J'aimerais utiliser cette fonction dans apiscale

This is recorded as authorization to integrate accepted M3.4 and deliver a new product release, including the corresponding official portal update in the context of the preceding proposal. The selected release version is v0.5.2, continuing the current 0.5.x series; this number is a release-preparation choice, not a separately specified owner decision.

## Integration baseline

- Accepted implementation: `a426587f0eb29344f40046227a0ab786159a8baa`.
- Accepted and validated engineering baseline, including ADR-014 promotion and validation record: `39625ba797f1fcf19c53f42f7eb30929a06f5fbc`, tree `e5f4ccc0247f34b06810df0fd4e933fcb81bf842`.
- Main at authorization: `b0cc9a4b736365dfd51178e51740b9da275b284a`.
- Main has two commits not in the accepted branch, including the separately authorized Mermaid controls enhancement (`89d2cf854c278068367ca7ea0fb3950646960653`). Preserve both histories and all accepted behavior. Resolve overlapping frontend, guide and generated-asset changes by integrating their sources and regenerating the bundle, not selecting one branch's generated bundle blindly.
- Preserve local and remote `work-m5.1` at `f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`. M5.1 reconciliation remains a separate obligation.

## Delivery conditions

Prepare v0.5.2 release metadata, notes, roadmap and release source record following the existing release convention. Check the version/tag is available before creating it. Preserve engineering approval states and historical verification evidence. Validate the integrated baseline and run release-specific and merge-impact checks, especially the shared Mermaid controls on document pages and the installed guide. Reuse unaffected accepted evidence; expand verification only where integration impact requires it. Follow the [owner toolchain decision](m3-4-toolchain-decision.md).

Build a fresh wheel and sdist, verify installation and bundled resources, record SHA-256 checksums, and bind the annotated tag and release distributions to the final verified source revision. Publish only after the release gates pass. Generate the corresponding official portal from the clean release revision using the verified executable; check generation, publication eligibility, manifest/inventory and revision binding before deployment. Preserve the existing official site if a gate fails. Verify the deployed output.

The intended first downstream use is ApiScale. No modification of an ApiScale repository is authorized by this record. No M5.1 implementation, unrelated change or weakening of verification is authorized. This record does not claim that integration, release or publication has already occurred.
