# M3.5 — Specification approval

Date: 2026-12-16. Branch: `work-m3.5`.

Approved specification proposal: `12cb85865e0894fe3c35e16a82e36ba046ff3190`.
Reviewed tree: `f50790f1f6b02af0cfebc525d43ab0f50046d419`.

## Original owner approval (French)

> J'approuve officiellement la spécification M3.5 — Project Documents, à la révision `12cb85865e0894fe3c35e16a82e36ba046ff3190`.
>
> Cette approbation couvre :
>
> - Les dix décisions fonctionnelles M3.5-D01 à D10.
> - Les amendements de RSP-REQ-345, 346, 347, 348 et 350.
> - Les extensions de RSP-TST-325, 326, 327, 329, 330, 331 et 332.
> - Les conclusions et les quatre obligations non bloquantes de la revue indépendante.
>
> Je confirme qu'aucun nouvel identifiant d'exigence ou de cas de test ne doit être créé.
>
> J'autorise l'enregistrement de cette approbation, l'application des amendements aux artefacts existants et la validation du référentiel résultant.
>
> Je confirme le maintien des obligations de réconciliation avec M5.1.
>
> Cette approbation ne constitue pas encore une autorisation d'implémentation, d'intégration, de livraison ou de publication.

## Reviewed scope and disposition

- [Functional decisions](../planning/m3-5-decisions.md): D01–D10.
- [Exact amendments](../planning/m3-5-specification-amendments.md): five existing requirements and seven existing acceptance definitions.
- Owner-supplied independent specification review of the exact proposal revision and tree above: READY_FOR_SPECIFICATION_APPROVAL. No blocking finding, mandatory correction or additional engineering ID. Canonical approved artifacts were unchanged during review. No software tests or validation commands were run by that reviewer.
- The branch head and reviewed tree were confirmed in GitHub before recording approval.

## Retained delivery obligations

| Obligation | Applicable IDs and minimum follow-through |
| --- | --- |
| D1 — Configuration | REQ-345/347/255/256; TST-325/326. Specify configuration 0.5 dispatch and malformed-list classification; verify mixed 0.4/0.5 federated-source admission. Legacy standalone configurations do not become eligible federation members. Preserve context, ownership and access rules. |
| D2 — Output contracts | REQ-083/297/347/354; TST-325/326/331. Identify and version every changed machine-readable contract, including diagnostics without artifact attribution. Resolve empty-list version selection explicitly. Preserve unaffected released formats. |
| D3 — Shared document behavior | REQ-346/350/351/353; TST-325/327/328/330. Verify deterministic shared budgets, project-only navigation, dual-selection deduplication, missing-section backlinks and source-specific media authorization using existing acceptance cases. |
| D4 — M5.1 reconciliation | REQ-345/297 and M5.1 REQ-310/315/317–321/335; TST-298/302/304/305/307/316. Reconcile configuration 0.5 and changed output contracts when M5.1 resumes; portal selection confers no MCP retrieval authority. Preserve the M5.1 branch. |

The retained obligations are delivery work, not completed verification. REQ-349 and REQ-351–354 remain applicable unchanged; REQ-155/159, REQ-255/256 and REQ-297 retain their transverse obligations. TST-328 remains applicable.

## Authorized canonical changes

Apply only the exact amendments to RSP-REQ-345/346/347/348/350 and append the approved steps and expected observations to RSP-TST-325/326/327/329/330/331/332. Preserve all IDs, approved statuses, existing typed relationships, test methods, unaffected criteria and historical execution records. No new engineering artifacts are authorized. Validate the resulting engineering baseline and record the actual outcome separately.

Architecture/design approval, implementation authorization, integration, release and publication remain separate gates. This approval does not grant them.
