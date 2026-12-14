# M5 implementation plan approval and implementation authorization

On 2026-12-14, Benoît Bouillard, project owner, explicitly approved the M5 implementation plan at `946555be028cb7a47c87e338e920dc15263763fa` and authorized implementation, following the independent Round 2 verdict READY_FOR_IMPLEMENTATION_AUTHORIZATION at that exact revision. The independent review closed M5-PLAN-F01; no further technical design review is required before implementation.

## Authorized baseline and scope

- Approved specification: `af92ab82564cdea668bed49de24de26c2893348f`; owner approval: `a436c668c00e9e50c7556c2d91c930f64c790fae`; scoped lifecycle application: `1023a70bb5edc66e6e3f336e06f510457743e402`.
- Approved [detailed design](../architecture/m5-detailed-design.md) and [implementation plan](../planning/m5-implementation-plan.md), including the correction distinguishing complete collection, integrity validity and policy compliance for federated publication eligibility.
- All five work packages are authorized: context and collection; graph and evaluation; commands and traceability; portal, generation and publication; guides and candidate verification. The approved requirements, acceptance definitions, scoped compatibility transitions and verification assignments remain binding.

## Explicit lifecycle disposition

The owner separately approved the following decisions at the reviewed revision:

- "Approbation de RSP-UC-006 sans modification de contenu." Set RSP-UC-006 to approved, preserving its title, description, relationships and all other fields.
- "Maintien de RSP-UC-010 en draft et acceptation temporaire de l’avertissement restant, sans dérogation ni suppression de relation." Retain RSP-UC-010 in draft, including the existing addresses relationship from RSP-REQ-030. Temporarily accept the known warning with rule/code `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`, subject RSP-REQ-030, relationship `addresses`, target RSP-UC-010. This is an explicit owner disposition of that diagnostic, not a validator waiver, policy change, approval of UC-010 or authorization to implement its deferred scope. Revisit at the applicable future baseline review.

Apply the authorized UC-006 status change before product implementation and validate with the accepted ReqSpindle 0.4.0 tool. The reported starting collection contains 599 records, 249/249 approved requirements directly covered by approved test definitions and 26 lifecycle warnings. Expect exactly the 25 warning identities targeting UC-006 listed in the reviewed plan to disappear and the single UC-010 warning to remain; verify by stable identity, report any additional diagnostic or discrepancy, and do not infer further approvals. Preserve all policy settings and waivers. These expected results are not execution evidence.

## Conditions and remaining gates

Follow AGENTS.md, the approved AI and verification execution policies and the reviewed plan. Keep implementation and verification proportionate; execute applicable regression and acceptance checks, including both specification-review recommendations and the M5-PLAN-F01 publication vectors. Escalate material contract or feasibility conflicts rather than changing the approved specification. Do not expand M5 to ApiScale adoption, evidence assessment, historical baseline reconstruction or hierarchical systems engineering.

Stop at a pinned implementation candidate ready for independent implementation review and separate owner acceptance. This authorization does not approve any unrelated lifecycle or normative changes, historical test retirement, implementation acceptance, integration into main, product release or official portal publication. It grants implementation authority only; no new software verification or acceptance result is claimed.
