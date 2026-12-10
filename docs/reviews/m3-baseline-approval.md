# M3 engineering specification baseline approval

On 2026-12-10 the project owner, Benoît Bouillard, explicitly approved the M3 specification at commit `f923f8579c185fb8707a454774b288882520c8c9`, tree `ea4259a2556dad71f1e9546dbba83b2cf0c5bc66`, based on the fifth independent review archived at commit `6690094cf2fef4420d362c045dc8123aa7267106`.

## Original approval statement (French)

> J'approuve officiellement la spécification M3 de ReqSpindle au commit `f923f8579c185fb8707a454774b288882520c8c9`, arbre Git `ea4259a2556dad71f1e9546dbba83b2cf0c5bc66`, sur la base de la cinquième revue indépendante archivée au commit `6690094cf2fef4420d362c045dc8123aa7267106`.
>
> Cette approbation couvre les 53 décisions fonctionnelles, les 93 exigences M3, les contrats d'architecture et les 140 critères d'acceptation associés aux 88 cas de test.
>
> J'autorise l'enregistrement de cette approbation dans Git ainsi que l'intégration des rapports de revue et de leurs preuves dans `spec/m3`, sans modification du contenu normatif approuvé.
>
> J'autorise la préparation du plan d'implémentation M3 et sa revue indépendante.
>
> Cette approbation ne constitue pas une autorisation d'implémentation.

## Approved scope

- M3-D01 through M3-D53.
- RSP-REQ-016–023 and RSP-REQ-065–149 (93 requirements).
- Applicable M3 architecture, configuration, interfaces, use cases, workspace and publication contracts in the exact reviewed tree.
- RSP-TST-034–121 (88 acceptance definitions) and their 140 indexed criteria, not execution results.

The [fifth independent review](m3-specification-review-round-5.md) concluded M3_SPECIFICATION_READY_FOR_HUMAN_APPROVAL. All 27 findings resolved, zero remaining blockers or owner decisions. The released M2 validator accepted 339 artifacts, 797 resolved relationships, zero errors and the same 57 historical warnings, with byte-identical repeated reports. Linux M2 regression: 990 passed, one skipped; M1: 79 passed, one skipped. Both skips were Windows-only tests. See [archived evidence](m3-review-evidence/round-5/). These are independent observations on the reviewed candidate, not on a future M3 implementation.

## Integration and authorization boundary

Merge commit `521479988f10245a13a397a59eac1de31ef17e52` integrated the complete independent review history and 90 review/evidence files by original Git blob identity, preserving all 158 original candidate files byte-for-byte. The approved normative content is pinned to the original candidate, not to an independently modified later revision.

The owner authorizes preparation and independent review of an implementation plan only. The plan must establish the exact schemas, dependency/toolchain choices, platform mechanisms, fixture vectors, numerical security/resource/performance limits, accessibility/browser verification and publication rehearsal procedures identified in the approved baseline. Mandatory limits and acceptance procedures require plan review and human approval before explicit implementation authorization.

No M3 implementation, execution acceptance, release, publication or deployment is authorized by this decision. M1/M2 approved historical records remain unchanged. The review archive branch is retained; subsequent planning and independent plan review may be recorded as separate commits on spec/m3 without editing the approved normative content. This approval record precedes any lifecycle metadata promotion under AGENTS.md. All future normative changes require renewed approval; no approval is inferred from a commit or validation result.
