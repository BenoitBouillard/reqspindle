# M5 integration, release and portal publication authorization

On 2026-12-14, Benoît Bouillard, project owner, explicitly made three decisions:

1. “J’autorise l’intégration de M5 au commit 19f275cd5de74502022fb6ea582fa363ad816e66 dans main.”
2. “J’autorise la release ReqSpindle v0.5.0.”
3. “J’autorise la publication du portail officiel correspondant à M5.”

## Authorized baseline

- Accepted engineering baseline and implementation acceptance: `19f275cd5de74502022fb6ea582fa363ad816e66`.
- Accepted product revision: `d80474c0329e0a2cba9ad8fe46af1c2db67e000c`.
- Reviewed evidence: `b2a733878ee391e836da4f0599b8ea0e1b5b8aed`, with the independent Round 2 verdict READY_FOR_IMPLEMENTATION_ACCEPTANCE.
- Reported engineering state: 599 records, valid integrity, complete evaluation, zero errors, 249/249 approved requirements covered by approved test definitions and one temporarily accepted lifecycle warning (REQ-030 addresses UC-010). Preserve that disposition without a waiver, policy change or relationship removal.

## Scope of authorization

Integration: integrate the accepted work-m5 history and this authorization into main without squashing away decisions or evidence. At authorization, main is `c1a64b30aaafd0191bc02fa19ce2aa31e98bbd47`, one commit beyond the common ancestor `c49e03b7f28cfd133aa9cf4b1ed8017d93e5275b`. The main-only change is confined to docs/ai-execution-policy.md. Preserve it and the accepted M5 history, including the M5.1 roadmap entry. Recheck branch identities and verify the resulting merge against both parents; stop on unexpected divergence, conflict or material change to accepted product inputs.

Release: prepare and publish ReqSpindle v0.5.0 under the existing release procedure. Limit changes to release preparation, version metadata, applicable documentation and required release records. Build and verify fresh wheel and sdist and SHA-256 checksums; bind the annotated tag and release assets to the exact final release revision. Validate the engineering baseline and compare diagnostic identities and coverage, accounting explicitly for authorized release-record additions. Preserve the accepted product behavior, historical evidence and engineering relationships.

Portal publication: generate and deploy the official Engineering Portal corresponding to the authorized final M5 baseline using the verified release executable and applicable publication procedure. Verify generation, technical eligibility, exact source revision and deployed content. Preserve the prior authorized site on failure. Authorization does not waive applicable publication gates or authorize publication of arbitrary federated projects.

Follow AGENTS.md, the applicable AI and verification execution policies (including the main-only policy update), and approved proportionality principles. Reuse valid acceptance evidence and perform release-specific and change-impact-driven checks. Report failed gates and unavailable verification explicitly. Do not expand M5 or begin M5.1.

This record grants three separate authorizations. It does not claim that integration, release or publication has been performed.
