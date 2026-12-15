# M3.3 integration, release and official portal authorization

Date: 2026-12-15. Authorizing owner: Benoît Bouillard.

## Original owner authorization (French)

> J'autorise officiellement :
>
> - L'intégration de M3.3 — Rich Markdown and Engineering Diagrams dans `main`, à partir de la baseline acceptée et de son enregistrement d'acceptation `3a47f9fb913b44aac15be520eda33bc7ef000cc1`.
> - La livraison de ReqSpindle v0.5.1.
> - La publication du portail d'ingénierie officiel correspondant à cette version.
>
> L'intégration, la livraison et la publication devront respecter les processus et obligations de vérification applicables.
>
> La branche `work-m5.1` devra être préservée.

## Baseline and separate gates

[Owner acceptance](m3-3-implementation-acceptance.md), recorded at
`3a47f9fb913b44aac15be520eda33bc7ef000cc1`, accepts implementation
`24b3c594a3df90466881e0f89ab2ca655af59301` and its verification/deviations.
It remains distinct from this authorization for integration, release and publication.
The accepted implementation includes the closed BFCache F-01 correction. Preserve
the accepted residual risks, deferred recommendation and documented pre-existing
RSP-TST-203/RSP-TST-206 failures; do not mark them passed or waive their definitions.

At authorization, `main` is `5149830dc4805e049505a82f93b9ae05eaaa914d`, an
ancestor of the accepted branch. Preserve the accepted history and product bytes.
Limit release preparation to version metadata, release notes, applicable planning
updates and the release source record. Keep engineering lifecycle approvals unchanged.
Verify a fresh sdist and wheel, SHA-256 checksums, installed version/resources,
engineering diagnostics and definition coverage, and the exact annotated release tag.
Reuse applicable accepted verification and run change-impact/release-specific checks.

Generate the official portal from the clean final release revision using the
verified release executable. Require successful generation, publication eligibility,
manifest/inventory verification and exact revision binding before deployment.
Verify the deployed output. Preserve prior official publication on a failed gate.

Preserve local and remote `work-m5.1` at
`f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`; do not merge, rebase or delete it.
No M5.1 implementation or unrelated engineering change is authorized.

This record grants three actions; their execution and actual verification evidence
are recorded separately. It does not itself claim a completed release or deployment.
