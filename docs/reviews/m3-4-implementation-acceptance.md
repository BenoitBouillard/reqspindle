# M3.4 — Architecture approval and implementation acceptance

Date: 2026-12-16. Branch: `work-m3.4`.

Accepted implementation revision: `a426587f0eb29344f40046227a0ab786159a8baa`.
Accepted tree: `44ec22278cebd91aa3736850096c7d733488a14d`.

## Original owner approval and acceptance (French)

> J'approuve officiellement l'architecture et la conception de M3.4 — Engineering Documents, ainsi que la décision RSP-ADR-014.
>
> J'accepte officiellement l'implémentation de M3.4 à la révision `a426587f0eb29344f40046227a0ab786159a8baa`.
>
> Cette acceptation couvre :
>
> - La réalisation du périmètre fonctionnel approuvé.
> - Les conclusions des revues indépendantes.
> - La correction et la clôture du constat F1.
> - La clôture des obligations de vérification V1 à V4.
> - Les résultats de vérification et les preuves associées.
> - Les modalités d'exécution mixtes de TST-332 et la réutilisation des preuves automatisées complémentaires.
> - Les corrections des fixtures associées à RSP-TST-203 et RSP-TST-206 et leurs résultats de vérification.
>
> J'accepte la réutilisation des preuves de régression applicables et les limitations de vérification documentées.
>
> Je confirme le maintien de l'obligation de réconciliation avec M5.1.
>
> J'autorise l'enregistrement de cette approbation et de cette acceptation, ainsi que le passage de RSP-ADR-014 aux états `approved` et `accepted`.
>
> Cette acceptation ne constitue pas encore une autorisation d'intégration, de livraison ou de publication.

## Authority and reviewed design

- [Approved specification](m3-4-specification-approval.md) and [validated baseline](m3-4-approved-baseline-validation.md).
- [Integrated delivery authorization](m3-4-integrated-delivery-authorization.md), commit `7103233809e23cc6a9d0db41079796acc75ebc37`.
- [Architecture and design](../architecture/m3-4-documents.md), [RSP-ADR-014](../decisions/adr-014-engineering-documents.md), [implementation plan](../planning/m3-4-implementation-plan.md).
- [Implementation, correction and verification record](../verification/m3-4-implementation.md).

The M3.4-only integrated delivery pilot deferred intermediate design and plan approval checkpoints, not the human acceptance gate. The owner now approves the reviewed architecture and design, including ADR-014 as implemented: evaluator-owned document facts, confined source-local reads, shared heading computation, versioned document-aware output contracts and digest-bound publication qualification. The context-free rules command remains at version 0.3; its document-aware counterpart includes the new fixed-severity rules. No general process change is authorized by this acceptance.

## Independent review and closure

| Review or obligation | Disposition |
| --- | --- |
| Combined independent review, `7a98ad7c1188117f6c5d5971d70efb2132e441a0` | CORRECTIONS_REQUIRED: satisfactory design, one implementation defect F1 and four verification obligations. |
| Targeted review, `de855b4509c61c98a5e92a20aca7efa418dd21fe` | No remaining product defect; F1 and V1–V3 closed; ADDITIONAL_VERIFICATION_REQUIRED for TST-332 and its procedure correction. |
| F1 — REQ-350 / TST-327 | Missing-section declarations retain explicit unavailable scope and working declaring-item backlinks; regression and browser evidence retained. |
| V1 — REQ-351/354 / TST-328/331 | Same portal bytes checked at root and nested paths. |
| V2 — REQ-353/284/290 / TST-330/273/279 | Targeted document Mermaid controls/exports and federated portal-data 0.5 source and traceability verification. |
| V3 — REQ-085/093/354 / TST-053/062/331 | Closed under [owner toolchain decision](m3-4-toolchain-decision.md); same-toolchain reproducibility retained. |
| V4 — REQ-353 / TST-332 | Procedure corrected at `1d0f0bf` and `e77f9a4`. Mixed manual/agent execution accepted by owner and recorded with evidence at `f491c4b4ae4012b9716911c5d9a6b38a163c6cfe`. |
| TST-203 and TST-206 | Case-insensitive filesystem fixture corrections at the accepted revision; assertions and product unchanged. Both tests now pass in the targeted M3.2 run. |

The final closure assessment checked candidate identity, evidence-only changes after `de855b4`, the TST-332 record and selected textual evidence. It did not independently execute the tests or inspect every screenshot. The subsequent fixture correction diff was inspected; only two test fixtures and the verification record changed. The accepted candidate was confirmed at the branch head and tree before recording this approval.

## Accepted verification evidence and limitations

The final full installed-wheel campaign before the fixture corrections recorded 1,328 collected: 1,322 passed, two failed (TST-203 and TST-206), four skipped. The corrected M3.2 campaign recorded 125 passed, three skipped and no failures. Combining applicable unaffected evidence and this targeted rerun yields 1,324 passes, zero failures and four skips; this is a consolidated result, not a single new full-suite execution. Historical failures retain their recorded outcomes. The accepted evidence also includes 20 passing M3.4 browser check groups, retained frontend typecheck and 14 Node tests, byte-identical assets under the recorded toolchain, and successful baseline validation (633 artifacts, zero errors and warnings).

The owner accepts the documented mixed TST-332 execution, the automated coverage of non-manually executed subcases, reuse of applicable regression evidence, one suitable verification platform/browser, and the other documented verification limitations. These do not imply execution of skipped tests or independent re-execution by the approval recorder. No additional product implementation defect or blocking review finding remains.

D9 remains a mandatory future M5.1 reconciliation obligation: preserve schema compatibility and independent MCP document authorization. No M5.1 change or implicit retrieval authority is authorized.

## Gate boundary

Record this human approval before promoting RSP-ADR-014 from draft/proposed to approved/accepted. Only that lifecycle transition is authorized; preserve its normative content and relationships. Post-promotion engineering baseline validation is to be recorded separately; no new execution results are claimed by this approval.

M3.4 implementation and verification are accepted at the exact revision and tree above. Integration, release and official portal publication remain separate explicit owner authorizations. No production code, generated bundles, test criteria or historical evidence is changed by this acceptance record.
