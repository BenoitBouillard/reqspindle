# RSP-TST-015 lifecycle reconciliation — CD-03.15

On 2026-12-12, project owner Benoît Bouillard explicitly approved the historical definition of RSP-TST-015 at reviewed revision `11f40ecafddcc30940ac70c2c240c52ee5e13436` (owner statement: “Oui”).

Retain the complete historical procedure and verifies relationships to REQ-009 and REQ-042. The approved M2 transition supersedes the M1 999-diagnostics-plus-DIAGNOSTIC_LIMIT marker and emitted-only summary assertions. The current contract requires exact detected and omitted counts, independent outcome classification, and inclusive diagnostic count and byte budgets, without a DIAGNOSTIC_LIMIT marker. Approved TST-029, TST-031 and TST-032 cover successor obligations.

Preserve all applicable input-limit assertions, including exact boundary acceptance, one-past-boundary rejection, exclusion of the root configuration from the artifact-file count, inclusion of configuration bytes in the cumulative count, and rejection of configuration attempts to override fixed limits. M3.2 changes empty collection handling, not these input bounds.

Keep TST-015 approved for now. Codex shall verify complete successor and regression coverage, including the concrete input-limit and configuration assertions, before proposing obsolescence. Do not treat superseded M1 assertions as current obligations. The owner-approved principle requires replacement coverage before obsolescence; no obsolescence or successor modification is authorized here.

Authorized change: status from draft to approved only. No procedure, expected result, relationship, implementation, policy or historical baseline changes. Historical M1 evidence remains tied to its tested revision. No tests were rerun. Full baseline validation remains assigned to Codex on this dedicated branch.
