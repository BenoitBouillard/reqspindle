# M3 scope reduction — Engineering Portal

Owner decision, 2026-12-10: reduce M3 to a practical read-only static engineering portal. The owner explicitly approved the seven complementary decisions below and requested this specification update on GitHub. The reduced baseline and plan have subsequently been approved; see [renewed approval](../reviews/m3-reduced-approval.md).

## Scope

Retain static generation, dashboard, catalogues, full-text search, positive filters, artifact details, direct relationships, graph/hierarchy exploration, diagnostics, rules/policies/waivers, provenance, static hosting, installed wheel and simple CI. Defer the personal workspace, favorites, preferences, annotations, feedback, projections, conflict handling and associated storage and exchange.

- RD01: generate only in an empty or nonexistent destination; no automatic replacement or recovery transaction. Protect existing files, sources and Git.
- RD02: invalid engineering configuration prevents portal generation; retain diagnostic-only output for other normal invalidities with valid configuration.
- RD03: defer local embedded Markdown media; render references inertly, without external fetch.
- RD04: combinable positive filters, no five-state algebra; retain availability distinctions.
- RD05: no contractual latency thresholds before real representative measurements.
- RD06: prioritize Linux/macOS and desktop Safari/Chrome. Basic responsive and accessible design; no exhaustive mobile/AT campaign or formal WCAG claim. M1/M2 compatibility unchanged.
- RD07: one combined independent review of the revised specification and plan, followed by explicit approval and renewed implementation authorization.

## Disposition of original requirements

All IDs use RSP-REQ-. The 36 retained and 30 simplified requirements remain assigned to M3 (66 total). The 27 deferred requirements remain draft artifacts without a milestone; do not treat them as release obligations or assign a future delivery date. Changed retained records 085, 097, 108 and 125 were also reviewed (scope wording or removal of workspace allocation) and are now approved.

| Disposition | IDs |
| --- | --- |
| Retain (36) | 016–023, 065, 072–073, 077–079, 083–085, 097, 105–108, 111–113, 115, 121, 125–128, 130–131, 133–134, 148 |
| Simplify (30) | 067–071, 074–076, 080–082, 086–096, 098, 117–119, 122, 124, 132, 149 |
| Defer (27) | 066, 099–104, 109–110, 114, 116, 120, 123, 129, 135–147 |

Six active use cases: UC-017–021 and UC-025. UC-022–024 and CMP-009/IFC-004 are deferred. The reduced acceptance catalogue contains 23 grouped cases covering all 66 requirements; original cases outside this set remain draft, without an M3 milestone. Original criteria and observation registry are historical, not the current release gate.

## Baselines and authority

Original approved specification: `f923f8579c185fb8707a454774b288882520c8c9`; approved engineering baseline: `1e3fbd4fefce746599a01daf8f05da36a8228124`; original approved plan: `96ca23abf2041f3f399cff5704f09b2245487e7e`; plan approval: `857601429bd2b696bf8d396a817e696ce1fac7ca`. All historical review and approval records remain intact. The original implementation authorization (reported as `15c52b8`) is superseded by the renewed authorization. Preserve the partial implementation at `5395acf031689399ab8772d03ecaad1dbd1b9d69` in work history.

The [reduced portal contract](../architecture/m3-portal.md), current [requirements](../requirements/m3.yaml) and [acceptance cases](../../tests/acceptance/m3.yaml) replace the original M3 functional obligations for the approved reduced milestone. Earlier M3 decisions and detailed contracts are historical wherever inconsistent. The revised four-increment implementation plan is approved; the original plan and budgets remain historical. Implementation and verification are authorized only for the reduced scope. No implementation acceptance, release or official publication is authorized.
