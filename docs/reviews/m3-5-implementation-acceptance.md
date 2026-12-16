# M3.5 — Architecture approval and implementation acceptance

Date: 2026-12-16. Branch: `work-m3.5`.

Accepted implementation revision: `9b68e2a92fda589be9f45007d724ed83bbb6503a`.
Accepted tree: `12d36e9a5013d5166cbcde8b75e2664cc235d010`.

## Original owner approval and acceptance (French)

> J’approuve officiellement l’architecture et la conception de M3.5 — Project Documents.
>
> J’accepte officiellement l’implémentation de M3.5 à la révision 9b68e2a92fda589be9f45007d724ed83bbb6503a.
>
> Cette acceptation couvre :
>
> * La réalisation du périmètre fonctionnel approuvé.
> * Les conclusions des revues indépendantes.
> * La correction et la clôture des constats F-01 et F-02.
> * La clôture des obligations de vérification V-01 et V-02.
> * Les résultats de vérification et les preuves associées.
> * Les preuves équivalentes précédemment acceptées pour RSP-TST-332.
>
> J’accepte la réutilisation des preuves de régression applicables et les limitations de vérification documentées.
>
> Je confirme le maintien des obligations de réconciliation avec M5.1.
>
> J’autorise l’enregistrement de cette approbation et de cette acceptation.
>
> Cette acceptation ne constitue pas encore une autorisation d’intégration, de livraison ou de publication.

## Authority and approved design

- [Specification approval](m3-5-specification-approval.md), approved canonical baseline `46c5e5364bcae5665c9d3d6d890cf946e5d3ddf9`.
- [Integrated delivery authorization and initial validation](m3-5-implementation-authorization.md), `7169a82bec26aacd7552d37ee36b836021334e6c`.
- [Architecture and design](../architecture/m3-5-project-documents.md) and [implementation plan](../planning/m3-5-implementation-plan.md).
- [Implementation and verification record](../verification/m3-5-implementation.md).

The owner approves the reviewed design C1–C10 and its implementation within the ten approved functional decisions. Configuration 0.5 adds an owning-source document declaration; the M3.4 pipeline, identity, shared budgets, rendering and publication gates are reused. The successor machine-readable contracts support configuration-attributed diagnostics without invented artifact IDs. No new engineering IDs, lifecycle transitions, engineering relationships or normative amendments are introduced by this approval. Integrated delivery for this milestone does not establish a general process change.

## Independent review and closure

| Review or obligation | Disposition |
| --- | --- |
| Consolidated review, `de0ce786faa6faad4364dda25363eb06cbe92d43` | CORRECTIONS_REQUIRED: satisfactory design, accessibility defect F-01, documentation corrections F-02 and targeted verification V-01/V-02. |
| F-01 — REQ-350/159, TST-327 | Closed: distinct source-group HTML IDs and accessible list labels, including source key heading; regression oracle rejects old prefix. |
| F-02 — REQ-345/347/353 | Closed: C1 command-specific CONFIG_INVALID exit codes and guide version-selection paragraph corrected; no change in product behavior. |
| V-01 — REQ-346/353/354, TST-325/330/331 | Closed: document-only federation member, source-owned raster authorization, committed provenance and dirty-document publication rejection verified. |
| V-02 — REQ-284/290, TST-273/279 | Closed: portal-data 0.7 source controls and scoped traceability JSON/CSV parity with CLI. |
| Targeted review, `9b68e2a92fda589be9f45007d724ed83bbb6503a` | READY_FOR_IMPLEMENTATION_ACCEPTANCE; all four points closed. |

The corrections are at `2c47f33a51cd853c6c3e24bd92365f6369ff7971` (tree `e4759dfb2c680b45d8e1ddbc999967ddbc7dc77d`); the final candidate adds only the verification record after that commit. The independent reviews inspected the GitHub design, source changes, test assertions and recorded evidence. They did not independently rerun software tests or reproduce distributions. The accepted branch head and tree were confirmed in GitHub before recording this approval.

## Accepted verification evidence and limitations

- Full installed-wheel regression at `2ba833ee7a4f8b3f78602e5c7ae99fced4c12ed4`: 1,334 passed, 4 skipped, 0 failed.
- Targeted correction verification: 20/20 M3.4 and M3.5 Python tests, 47 onboarding tests passed and one skipped, 16/16 M3.5 browser check groups.
- Reused applicable evidence: 22/22 M3.4 browser groups, frontend typecheck, 14/14 Node tests and same-toolchain bundle reproduction.
- Final targeted self-validation: 43 files, 634 artifacts, zero diagnostics, valid integrity and compliant evaluation. Installed guides current and identical to source.

The earlier full regression is reused with targeted correction evidence; it is not represented as a new full-suite run at the accepted revision. Skipped tests retain their status. The owner accepts the documented single-platform/browser limitations and the [candidate-specific equivalent evidence decision for TST-332](m3-5-tst-332-verification-decision.md). Its guide test and browser evidence were rerun after corrections. The manual acceptance definition and historical M3.4 execution remain unchanged; no manual M3.5 execution is claimed.

D1–D3 are closed by design and verification. D4 remains a mandatory future M5.1 reconciliation obligation, including configuration 0.5, changed output versions and independent MCP retrieval authorization. No M5.1 modification is authorized.

## Gate boundary

M3.5 architecture, design, implementation and verification are accepted at the exact revision and tree above. No new ADR or status promotion is needed. This acceptance record does not change product code, schemas, acceptance definitions or historical evidence. Integration, release and official portal publication remain separate explicit owner authorizations.
