# Compatible M1 test lifecycle reconciliation

On 2026-12-12, project owner Benoît Bouillard approved TST-005 and authorized approval of coherent remaining test definitions without individual confirmation: “Oui. Tu peux valider automatiquement les TST qui sont cohérents”. Reviewed revision: `8c2f586df357729533edbefabe7709f32268ff63`.

This is scoped human authorization applied after individual compatibility review, not autonomous approval authority or a general change to lifecycle governance. All selected definitions match the historical accepted M1 records; no new execution is claimed.

| Test | Review disposition |
| --- | --- |
| TST-005 | Approve small duplicate fixtures; exhaustive diagnostic restitution outside budgets is superseded by M2 TST-031/032; preserve complete locations under budget. |
| TST-006 | Approve structural edge precedence/cardinality; M2 SCC checking adds a separate invariant, not a replacement of these assertions. |
| TST-007 | Approve normalized reverse edges; M2 graph gate changes do not alter reverse-edge structure. |
| TST-008 | Approve Git provenance and clean/dirty semantics; validate/build retain Git requirements in M3.2. |
| TST-010 | Approve version-neutral deterministic report assertions; M2 TST-033 covers report 0.2 specifically. Historical byte fixtures must not be interpreted as current report 0.2 evidence. |
| TST-012 | Approve strict encoding and parser assertions; explicit empty YAML sequences are distinct from implicit empty scalars and require complementary M3.2 verification. |
| TST-014 | Approve canonical IDs and namespace checks; advisory next-id does not change validation grammar. |
| TST-016 | Approve unchanged invalid-config assertions; unsupported version means unsupported by the tested executable. M2 TST-021/030 cover version dispatch and successor project-null semantics not asserted by this definition. |
| TST-017 | Approve operational Git/read errors for validate; M3.2 init/next-id exceptions do not apply to validate/build. |
| TST-018 | Approve offline, inert, read-only validation; new commands have separate contracts. |

## Held for owner arbitration

- TST-009: historical report examples/envelope and graph gate transition, mapped to TST-028/030/032 and related successor obligations. Preserve concrete duplicate/unborn/usage assertions.
- TST-011: technical safety assertions remain valid, but explicit Windows junction and Unix special-file execution obligations require disposition against the newer single-environment policy; do not silently relax them.
- TST-013: positive cycle acceptance is superseded by M2 TST-024; preserve all-types and security assertions.
- TST-015: historical 999+DIAGNOSTIC_LIMIT and emitted summary assertions are superseded by M2 TST-029/031/032; preserve input limits and configuration rejection.

These four remain draft pending explicit decisions. TST-002 remains approved with its documented M3.2 successor obligation (CD-03.2).

Only status fields of the ten selected tests change. No test procedures, expected outcomes, relationships, source code, policies, waivers or historical baselines change. Historical acceptance evidence is not current execution evidence. Codex will inspect applicable executable fixtures and validate the final baseline on this branch.
