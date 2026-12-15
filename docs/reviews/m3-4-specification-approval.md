# M3.4 — Engineering Documents: functional specification approval

On 2026-12-16 the project owner explicitly approved the M3.4 functional specification at commit `2ac679903842e72b3e293fbe95e20c4b20799d94`, tree `8d5ed15e4ce2347d7a32c1f8dbee3624f81b332b`, on `work-m3.4`, including the exact proposed amendments and accepted review follow-through. The branch head and Git tree were confirmed through GitHub before recording this approval.

## Original owner approval (French)

> J'approuve officiellement la spécification fonctionnelle de M3.4 — Engineering Documents, à la révision `2ac679903842e72b3e293fbe95e20c4b20799d94`.
>
> Cette approbation couvre :
>
> - Les 25 décisions fonctionnelles et leurs clarifications approuvées.
> - Les exigences RSP-REQ-345 à RSP-REQ-354.
> - Les cas de test RSP-TST-325 à RSP-TST-332.
> - Les amendements proposés à RSP-REQ-246, RSP-REQ-152, RSP-TST-232 et RSP-TST-123.
> - Les conclusions de la revue indépendante de la spécification.
>
> J'accepte le traitement des recommandations N1 et N2 pendant la conception et l'implémentation, ainsi que la clarification rédactionnelle N3 lors de l'application des amendements.
>
> J'accepte les obligations de conception et de vérification D1 à D9, notamment la réconciliation ultérieure avec M5.1 et la préservation des autorisations indépendantes d'accès aux documents par MCP.
>
> J'autorise l'enregistrement de cette approbation, l'application des amendements, la transition des nouveaux artefacts vers le statut approved et la validation du référentiel résultant.
>
> Cette approbation ne constitue pas une approbation de l'architecture ni une autorisation d'implémentation, d'intégration, de livraison ou de publication.

## Evidence and independent review

The [functional decisions](../planning/m3-4-decisions.md), [draft requirements](../requirements/m3-4.yaml), [acceptance definitions](../../tests/acceptance/m3-4.yaml), [initial validation](m3-4-specification-validation.md), [correction response](m3-4-specification-validation-response.md) and [round-two validation](m3-4-specification-validation-round-2.md) establish the reviewed specification.

The owner-supplied independent review, titled "Independent specification review — M3.4 Engineering Documents", concluded **READY_FOR_SPECIFICATION_APPROVAL** at the above review candidate. The reviewer confirmed that the review candidate differs from the validated candidate `74db5e28ba58d520cfa6600fbf488cacc2e5147c` only by the round-two report. The reviewer accepted the existing deterministic evidence, reviewed the actual artifacts and proposed amendments, confirmed closure of F1–F3 and incorporation of O1–O3, found no blockers, and recommended joint approval of all ten requirements, eight cases and four amendments, with three non-blocking recommendations. No further independent specification review round was requested.

The round-two report records ReqSpindle v0.5.1 validation of 632 artifacts across 41 source files, exit 0, valid integrity, complete evaluation, compliant policies, zero diagnostics, 256/256 assessed existing requirements covered, 63 valid new typed links, and 10/10 draft requirements linked to acceptance definitions. The review did not rerun this evidence or verify implementation, schema 0.3, the canonical amendments or a combined M5.1 implementation. Post-approval validation remains required by the owner.

## Accepted recommendations

| ID | Affected artifacts | Follow-through |
| --- | --- | --- |
| N1 | REQ-345, REQ-246, TST-325, TST-232 | Include a schema 0.3 test vector with both implementation_refs and documents during detailed test design or implementation. |
| N2 | REQ-070, REQ-122, REQ-124, REQ-152, REQ-352; TST-123, TST-329 | Preserve access to applicable existing artifact filtering and sorting without unnecessarily duplicating catalogue controls. |
| N3 | REQ-246, TST-232 | Clarify explicitly that 0.1 implementation_refs and 0.1/0.2 documents are invalid variants when applying the amendment. |

## Accepted design and verification obligations

| ID | Follow-through | Affected artifacts |
| --- | --- | --- |
| D1 | Exact schema 0.3, dispatch and mixed-version handling. | REQ-345, 246, 208; TST-325, 232 |
| D2 | Reference grammar, heading normalization, duplicate headings and fragment encoding. | REQ-346, 347, 349, 351; TST-325–328 |
| D3 | Diagnostic identities, ordinary warning classification and existing failure propagation. | REQ-347; TST-326 |
| D4 | Document identity encoding, deterministic routes and source-local resolution. | REQ-346, 348–351; TST-325, 327, 328 |
| D5 | Global search indexing, ranking, filtering and deterministic ties. | REQ-352; TST-329, 123 |
| D6 | Document-size limits and reuse of rendering and media protections. | REQ-353; TST-330, 332 |
| D7 | Digest binding, committed-content correspondence and protected-input handling. | REQ-354, 294, 300, 301; TST-331 |
| D8 | Version affected machine-readable outputs and normalized generator input. | REQ-345, 347, 354, 297, 083; TST-325, 326, 331 |
| D9 | Reconcile M5.1 schema support and independent MCP document authorization when that branch incorporates M3.4. | REQ-310, 315, 317–321, 335; TST-298, 302, 304, 305, 307, 316 |

M5.1 reconciliation must preserve authored documents in details, validate mutable fields against the selected schema, recognize 0.3 destinations and preserve mixed-version compatibility. No silent envelope migration. An M3.4 portal document declaration must not implicitly authorize MCP document retrieval; M5.1 REQ-315 and TST-302 remain binding. Do not modify the M5.1 branch as part of this approval.

These are retained design and verification obligations, not additional requirements or completed verification. No feasibility prototype or further specification review is required solely by the independent review.

## Authorized artifact update and next gate

Record this approval before lifecycle promotion. Promote RSP-REQ-345–354 and RSP-TST-325–332 from draft to approved. Apply only the four exact amendments in the reviewed [validation response](m3-4-specification-validation-response.md), with the explicitly accepted N3 clarification, preserving existing approved statuses, other fields and unaffected regression obligations. Preserve the M4 fixture-oracle step and historical evidence. Validate the resulting baseline using the installed accepted tool; report any outstanding diagnostics or limitations.

Approval covers definitions only. Architecture approval, implementation authorization, implementation acceptance, integration, release and publication remain separate gates.
