# M3.3 native Mermaid security amendment approval

On 2026-12-15 the project owner approved the reviewed amendment at commit `4b8954b5e4f3ad71bac733a8b7919d482b12f392`, tree `bfd9697aa417932dc9ff6000ee9699a6d40471cc`, on `work-m3.3`.

## Original approval (French)

> J'approuve officiellement l'amendement de la spécification M3.3 à la révision `4b8954b5e4f3ad71bac733a8b7919d482b12f392`.
>
> Cette approbation couvre :
>
> - La révision des décisions M3.3-14 et M3.3-15.
> - La modification de RSP-REQ-343 et RSP-TST-323.
> - L'abandon de l'obligation d'isolation spécifique du rendu Mermaid.
> - L'utilisation des protections natives de Mermaid et des protections existantes du portail.
> - La prise en compte des recommandations NB-05 et NB-06.
>
> J'accepte les risques résiduels liés à cette simplification, compte tenu du contexte actuel d'utilisation de ReqSpindle.
>
> J'autorise la mise à jour des artefacts d'ingénierie, les investigations techniques ciblées F-01 et F-02 et la finalisation du plan d'implémentation.
>
> Cette approbation ne constitue pas une autorisation d'implémentation.

## Review and validation

The owner-provided independent review confirmed candidate identity, tree and baseline ancestry, and concluded READY_FOR_APPROVAL for the specification amendment and READY_FOR_IMPLEMENTATION_PLANNING for technical design. No blocking findings or additional artifact IDs were requested at these gates. The owner reported validation at clean, synchronized candidate HEAD 4b8954b: 38 files, 613 artifacts, zero errors, warnings, infos or waivers, valid integrity, compliant policies, complete evaluation and diagnostics. The reviewer did not execute browser experiments; post-amendment validation remains pending.

Apply the reviewed exact replacement for RSP-REQ-343 and replacement steps and expected fields for RSP-TST-323 in [the design proposal](../architecture/m3-3-mermaid.md), incorporating NB-05 by retaining the rejected-diagram export check. Preserve IDs, approved statuses, links and unaffected obligations. Update decisions M3.3-14 and M3.3-15. NB-06 requires documentation of native resource protection limitations and absence of rendering isolation. NB-01 is dispositioned by native limits, lazy rendering and representative multiple-diagram verification; NB-02–04 remain applicable. The recommendations are not verified yet.

## Remaining authorization gate

Before implementation authorization, resolve F-01 (minimum CSP compatibility changes consistent with retained portal protections) and F-02 (standalone SVG export security and independence, including external-reference cases) by a small targeted feasibility check using the existing frontend toolchain and Chrome. Select and review a pinned Mermaid release and native limits. Record actual evidence and any incompatibilities; no iframe, custom sanitizer, parser, resource scheduler or parallel portal prototype. If the native approach cannot satisfy retained obligations, bring the concrete conflict to the owner rather than weaken those obligations or introduce additional mechanisms without approval.

The owner accepts residual dependency and rendering risks under the current usage model, not blanket exceptions to REQ-088, REQ-170, REQ-341 or other retained requirements. Technical investigations and plan finalization are authorized; implementation, acceptance, merge, release and publication are not.
