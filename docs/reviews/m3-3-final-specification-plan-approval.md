# M3.3 final specification amendment and implementation plan approval

Date: 2026-12-15. Owner-approved reviewed revision: `bc3ba0c95fa434318960d1c9ea22d70a4f336f67`; tree `b173fe02eb9d9d850da2e60cd82e054d7f852640`, branch `work-m3.3`.

## Original approval (French)

> J'approuve officiellement l'amendement final de la spécification et le plan d'implémentation M3.3 à la révision `bc3ba0c95fa434318960d1c9ea22d70a4f336f67`.
>
> Cette approbation couvre :
>
> - Les amendements aux décisions M3.3-04, M3.3-09, M3.3-14 et M3.3-15.
> - Les modifications de RSP-REQ-088, RSP-REQ-341, RSP-REQ-343 et RSP-TST-323.
> - Le traitement des résultats de faisabilité F-01 et F-02.
> - Les choix techniques et les six étapes du plan d'implémentation.
> - Les points de vérification complémentaires identifiés lors de la revue finale.
>
> J'accepte les risques résiduels documentés et les limitations du périmètre fonctionnel.
>
> J'autorise la mise à jour des artefacts d'ingénierie et la validation de la baseline résultante.
>
> Cette approbation ne constitue pas encore une autorisation d'implémentation.

## Independent review and disposition

The owner-provided final targeted independent review confirmed candidate identity, tree, ancestry and the absence of implementation changes. Both the specification amendment and implementation plan received READY_FOR_APPROVAL, with zero blocking findings, no additional artifacts or feasibility experiments, and no further pre-implementation review recommended. The reviewer did not repeat validation or the browser probes. The preceding clean engineering baseline validation at `d0b1a06` reported 38 files, 613 artifacts and no diagnostics; validation of the resulting amended baseline remains pending.

Apply the exact normative changes in section 2 of the [reviewed plan](../planning/m3-3-implementation-plan.md), preserving approved statuses, IDs, unaffected fields and typed relationships. F-01 and F-02 remain FAIL against the previous contract in the [historical feasibility evidence](../verification/m3-3-feasibility.md); their accepted dispositions narrow the specification, not the experimental results. Verification under the amended contract remains outstanding.

The five complementary verification points accepted by the owner are:
- Invalidate previous exportable results after failed rendering or theme updates.
- Exercise raw source boundaries, comment-heavy input and UTF-16 counting semantics.
- Verify representative permitted and prohibited navigation under native Mermaid link handling.
- Release application-owned Blob URLs and temporary references, including after failed export.
- Verify actual production bundled dependency versions, licenses and notices.

Retain NB-01–06, all six M3.3 acceptance definitions, applicable TST-057/137/138 regressions, and the full applicable end-of-implementation regression suite under the existing verification execution policy. No additional artifact IDs are required.

## Authorization boundary

The specification amendment and the six-step implementation plan are approved. Updating engineering artifacts and validating the resulting baseline are authorized. Production implementation, acceptance, integration, release and publication remain unauthorized; implementation requires a separate explicit owner authorization.
