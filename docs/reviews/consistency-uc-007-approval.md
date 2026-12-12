# RSP-UC-007 lifecycle reconciliation — CD-01.4

On 2026-12-12, project owner Benoît Bouillard approved the revised proposal at `3950dae200335b9cc896c949c6abbbf9be7f23e7` with the statement “Je valide. On peut passer au suivant”. The owner explicitly preferred separating engineering validation from portal publication.

## Approved disposition

- Retain UC-007, rename it “Validate engineering artifacts through CI”, and set its status to approved.
- Approved description: “The release engineer integrates ReqSpindle validation into a CI workflow, uses exit codes and machine-readable diagnostics to enforce engineering gates, and retains validation results for review.”
- Retain ACT-005 and ACT-007. Keep approved UC-021 unchanged as the separate portal publication scenario.
- Preserve UC-007 addresses edges for REQ-001, 002, 009, 012, 043, 013, 055, 056 and 060–063. Redirect the UC-007 edge of REQ-016 to UC-021. Add UC-021 addresses edges to REQ-023 and draft REQ-031 while preserving their existing edges, wording and status.

No other normative content, implementation, policy, waiver or historical baseline changes are authorized. Expected warnings: 28 to 14 under v0.3.1, subject to validator execution by Codex. Validation and publication can share a workflow but are distinct user goals; publication is not mandatory for CI validation.
