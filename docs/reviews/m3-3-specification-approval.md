# M3.3 functional specification approval

On 2026-12-15 the project owner explicitly approved the M3.3 — Rich Markdown and Engineering Diagrams functional specification on `work-m3.3` at commit `e870bfc375ce1d66149e4a827d87eba678313d89`, tree `320b63ac253d7f4f7f0e26f78f17f4d2dc5a4fa6`, and authorized the engineering artifact updates and the start of technical design.

## Original owner approval (French)

> J'approuve officiellement la spécification fonctionnelle M3.3 — Rich Markdown and Engineering Diagrams, à la révision `e870bfc375ce1d66149e4a827d87eba678313d89`.
>
> Cette approbation couvre :
>
> - Les décisions M3.3-01 à M3.3-20.
> - Les exigences RSP-REQ-338 à RSP-REQ-344.
> - Les amendements proposés à RSP-REQ-088 et RSP-REQ-170.
> - Les cas de test RSP-TST-319 à RSP-TST-324.
>
> J'accepte le résultat de la revue indépendante et la prise en compte des quatre recommandations non bloquantes pendant la conception et la vérification.
>
> J'autorise la mise à jour des artefacts d'ingénierie et le démarrage de la conception technique de M3.3. Cette approbation ne constitue pas une autorisation d'implémentation.

## Independent review and validation evidence

The owner-provided independent specification review identifies the same candidate and tree, confirms the branch tip at review time, and concludes **READY_FOR_SPECIFICATION_APPROVAL**: 20/20 decisions addressed, seven new requirements with draft definition coverage, six acceptance cases, two acceptable amendments, zero blocking findings, four non-blocking recommendations and no additional requirements or cases requested.

Owner-reported local validation: 38 files, 613 artifacts, zero errors, warnings, infos or waivers, valid integrity, compliant policies, complete evaluation and diagnostics (zero detected/exported/omitted). The supplied command output does not itself identify a Git revision. The independent reviewer confirmed the candidate identity and definition mappings through read-only GitHub access but did not re-execute validation, browser tests or dependency security checks. Post-promotion validation remains to be performed.

## Accepted non-blocking recommendations

| ID | Affected artifacts | Required follow-through |
| --- | --- | --- |
| NB-01 | REQ-343, TST-323 | Consider cumulative workloads from multiple diagrams as well as excessive individual diagrams; verify that resource protection preserves page navigation and usability. |
| NB-02 | REQ-339, TST-320 | Verify the pinned renderer in the installed package and generated portal, and the absence of diagram rendering during build. |
| NB-03 | REQ-088, TST-057, TST-137, TST-138 | Record applicability of raster-only regression assertions to authored image references; preserve unaffected security and media assertions. |
| NB-04 | REQ-085, REQ-339, REQ-344 | Review the selected Mermaid release, bundled dependencies, licenses and security configuration under the existing dependency-control obligation. |

These are open design and verification obligations, not completed verification or new requirement/test IDs.

## Scope and next gate

Record this approval in Git before lifecycle promotion. The succeeding artifact update shall promote RSP-REQ-338–344 and RSP-TST-319–324 to approved and apply only the exact reviewed additions to the descriptions of RSP-REQ-088 and RSP-REQ-170, as specified in the reviewed [functional decision register](../planning/m3-3-decisions.md). Preserve their approved status, other fields and unaffected regression obligations. No new actors, use cases, components, schemas, commands, configuration keys, rules or policies are authorized.

Approval covers definitions, not execution evidence or implementation acceptance. Technical design may begin. Design review and explicit implementation authorization remain separate gates. No implementation, merge to main, release or publication is authorized by this record.
