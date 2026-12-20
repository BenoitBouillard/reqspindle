# M3.9 — Combined G1/G2 owner approval

In the Codex conversation, project owner Benoit Bouillard approved the candidate presented on branch `codex/m3.9-g1-g2`, based on v0.5.7 delivery baseline `ffbc07722962a7ed2303c0fd3f01300ab6c238b2`:

> J'approuve conjointement G1 et G2 de M3.9 à la révision 5b1ddd7c62ae3a6bdff8b57fbc9870f1984387ed.
>
> Cette approbation couvre les décisions D01 à D04, les amendements proposés, la conception, la stratégie de vérification et l'absence de revue indépendante conformément au processus adapté.
>
> Enregistre cette approbation, applique les amendements et réalise l'implémentation et les vérifications applicables.

G1 approves D01–D04 and the [exact amendments](../planning/m3-9-specification.patch), SHA-256 `ec555e2c3322e093b7bb791aa7a74e5b30e2b6e9a1b138a83ebb06fb634b9bea`. RSP-REQ-355 and RSP-TST-327/333/284 retain their approved status. IDs and typed relationships are retained, with no deferred artifacts.

G2 approves the [design, verification plan and review tailoring](../planning/m3-9-decisions.md) and authorizes applying the patch and implementing and verifying that scope. The change is bounded and low-impact, so independent review is omitted under section 2 of the engineering approval process. G3 acceptance and integration, release and publication require separate authorization.
