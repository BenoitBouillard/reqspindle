# RSP-TST-009 lifecycle reconciliation — CD-03.9

On 2026-12-12, project owner Benoît Bouillard explicitly approved the historical definition of RSP-TST-009 at reviewed revision `bf424627835ccecc1be1c885aa1d3158b577421a` (owner statement: “Oui”).

Retain the complete definition and existing verifies links to REQ-001, REQ-008, REQ-009 and REQ-010. The approved M2 transition supersedes the M1 report 0.1 envelope and historical normative examples with report 0.2 (TST-030/032), extends exit semantics (TST-028/031), and replaces the general success-only graph gate with the integrity-based gate (TST-024/028). A blocking policy error may retain a complete graph. These successor obligations are already approved; do not treat historical assertions as current obligations where superseded.

The concrete minimal, duplicate-ID and unborn-repository validate scenarios, usage error behavior and warning-only exit mapping remain applicable subject to the current report contract. Duplicate-ID and unborn-repository failures still produce no graph. M3.2 unborn exceptions for init and next-id do not apply to validate/build. Current normative examples and version-aware fixtures must be used for current verification.

Keep TST-009 approved for now. Codex shall verify complete successor coverage, including unaffected concrete assertions, before proposing any obsolescence. This approval neither establishes current execution evidence nor authorizes obsolescence. Historical M1 evidence remains tied to its tested revision.

Authorized change: status from draft to approved only. No procedure, expected result, relationship, implementation, policy or historical baseline changes. No tests were rerun. Full baseline validation remains assigned to Codex on this dedicated branch.
