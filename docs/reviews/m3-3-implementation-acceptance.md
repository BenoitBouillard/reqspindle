# M3.3 implementation acceptance

Date: 2026-12-15. Branch: `work-m3.3`.

Accepted implementation revision: `24b3c594a3df90466881e0f89ab2ca655af59301`.
Accepted tree: `4e01b7e5d03bb3a9a7dbf6b7dc0a85da4b337174`.

## Original owner acceptance (French)

> J'accepte officiellement l'implémentation de M3.3 — Rich Markdown and Engineering Diagrams, à la révision `24b3c594a3df90466881e0f89ab2ca655af59301`.
>
> Cette acceptation couvre :
>
> - La réalisation des six lots du plan d'implémentation approuvé.
> - Les résultats de vérification et les preuves associées.
> - La correction et la clôture du point F-01.
> - Les conclusions de la revue indépendante finale.
>
> J'accepte les écarts de vérification documentés, notamment les deux échecs préexistants associés à RSP-TST-203 et RSP-TST-206, qui seront traités séparément.
>
> J'accepte le report de la recommandation non bloquante concernant le test BFCache.
>
> Je confirme l'acceptation des risques résiduels précédemment approuvés.
>
> Cette acceptation ne constitue pas encore une autorisation d'intégration, de livraison ou de publication.

## Evidence and independent review

- [Approved specification and implementation plan](m3-3-final-specification-plan-approval.md).
- [Implementation authorization](m3-3-implementation-authorization.md), authorized engineering baseline `ad3db97`, authorization record commit `d9d319e4`.
- Initial implementation candidate `1e8daea1f52f1ef0407d7fdfbbf814019cdb5085`: the owner-provided independent review returned CORRECTIONS_REQUIRED solely for the BFCache lifecycle finding F-01.
- [Implementation and correction evidence](../verification/m3-3-implementation.md), including [initial evidence index](../verification/m3-3-evidence/index.json) and [BFCache correction evidence index](../verification/m3-3-evidence/bfcache-index.json).
- Final owner-provided independent review of `24b3c594a3df90466881e0f89ab2ca655af59301`: READY_FOR_IMPLEMENTATION_ACCEPTANCE. F-01 closed; zero remaining blocking findings, one non-blocking recommendation, two pre-existing failures requiring owner disposition. The reviewer confirmed the direct ancestry, actual Chrome BFCache reproduction and three successful real restorations, separately identified simulated cycles, resource cleanup, lazy rendering, export recovery and stale-result protection. Nine independently recalculated SHA-256 digests matched. The reviewer did not rerun Chrome tests or rebuild the wheel.

The correction evidence reports 49 successful existing Mermaid browser assertion groups, three successful targeted Python tests, one successful targeted Node test, successful TypeScript checking and resource generation, and successful engineering validation (38 files, 613 artifacts, zero diagnostics). Earlier applicable evidence is retained: full regression selection 1,309 passes, two failures and four initial skips; 110 affected Python tests and 14 frontend tests passed in the original implementation campaign. These campaigns are distinct, not additive. The fourth skipped compatibility case later passed; the three Windows-specific exclusions remain justified. These are recorded execution results, not tests independently executed when recording this acceptance.

## Accepted deviations and deferred follow-up

| Item | Owner disposition |
| --- | --- |
| RSP-TST-203 | Accept the documented pre-existing case-only rename/worktree-state failure on the case-insensitive macOS filesystem for M3.3; investigate and correct separately. |
| RSP-TST-206 | Accept the documented pre-existing explicit-file-selection failure on the case-insensitive filesystem for M3.3; investigate and correct separately. |
| BFCache automation recommendation | Defer explicit inconclusive reporting when the browser cannot perform real BFCache restoration. Actual restoration evidence for this candidate is retained. |
| Other documented verification deviations | Accepted, including the Node/npm environment differences, Windows exclusions, and the existing esbuild development-server advisory outside the exercised scope. |
| Native Mermaid limitations | Previously approved residual risks remain accepted under the final specification. |

The two failing regression cases were reproduced on the authorized starting revision and are independent of M3.3 according to the reviews. Acceptance does not mark them passed, waive their engineering obligations, or authorize changing their definitions. Follow-up remains outstanding. The historical feasibility findings F-01/F-02 retain their original FAIL results under the previous contract; the implementation-review BFCache F-01 is a distinct, closed finding.

## Gate boundary

M3.3 implementation and verification are accepted at the exact revision and tree above. This record adds documentary acceptance only. It does not change production code, generated bundles, engineering artifacts, or verification outcomes. Integration, version/release decisions and official portal publication require separate explicit owner authorization.
