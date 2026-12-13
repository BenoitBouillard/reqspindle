# RSP-UC-011 lifecycle reconciliation — CD-01.5

On 2026-12-12, project owner Benoît Bouillard explicitly approved the revised definition at reviewed revision `88f565a91243dd4dc34bad07f7fbf8f9fa555a66`.

Owner statement: “Je valide la proposition. Commit et passe au suivant”.

Retain `RSP-UC-011` (Consume engineering data in automation), its identifier, title and three actor relationships (ACT-003, ACT-005, ACT-007). Set its status to approved and replace its description with:

> A developer, release engineer or AI coding agent consumes ReqSpindle machine-readable outputs to integrate engineering information into external tools and automated workflows. The consumer uses versioned output contracts, stable artifact and diagnostic identifiers, typed relationships and source provenance where applicable. It distinguishes available, unavailable and incomplete information and does not interpret missing diagnostics as resolved issues when evaluation or reporting is incomplete.

The revision expresses the general interoperability goal rather than historical milestone-specific behavior, covers machine-readable outputs beyond validation reports, and retains the distinction between incomplete information and resolved diagnostics. The 14 existing approved requirements addressing this use case remain unchanged: REQ-008, 010, 011, 012, 044, 045, 053, 054, 057, 059, 061, 062, 064 and 207 (RSP namespace).

No requirement, relationship, implementation, policy, waiver or historical baseline changes are authorized by this decision. Expected initial lifecycle warning count: 14 to 0 under v0.3.1, subject to subsequent validator execution by Codex. Other engineering consistency debt remains in scope for separate review.
