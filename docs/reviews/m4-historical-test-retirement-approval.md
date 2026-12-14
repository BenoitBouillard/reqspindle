# M4 historical test retirement approval

On 2026-12-14, Benoît Bouillard, project owner, explicitly approved: “J'approuve le passage de RSP-TST-009, RSP-TST-013 et RSP-TST-015 au statut obsolete.”

This is a distinct lifecycle authorization following the independent assertion-level successor adequacy and incoming-link assessment in the [Round 1 implementation review](m4-implementation-review-round-1.md) at `9fa268694817149cbe185fe2e0cdda053f340966`. The [Round 3 final review](m4-implementation-review-round-3.md) at `8a83c0e96f8d825f74b407f936e72690dffaf8bd` retains that assessment. The accepted executable is pinned at `b5b96907b11fb2dc5dc8e8e4148abc4059146923`, with implementation acceptance recorded at `81c114c73522dfdec5371efd4b912522c50515cd`.

## Authorized lifecycle changes

| Historical test | Approved principal successor | Authorized status transition |
| --- | --- | --- |
| RSP-TST-009 | RSP-TST-238 | approved → obsolete |
| RSP-TST-013 | RSP-TST-239 | approved → obsolete |
| RSP-TST-015 | RSP-TST-240 | approved → obsolete |

The independent review verified the successor assertions and retained applicable regression obligations, found no incoming typed edges to the predecessors and simulated their combined retirement without losing direct coverage. RSP-REQ-042 must retain the approved RSP-TST-240 link. Preserve complete historical definitions, all existing relationships, relevant historical prose references and evidence at their original applicability. Keep the TST-002/203 transition closed.

Before applying the approved changes, confirm that the actual branch still matches the reviewed engineering baseline and that the successor and incoming-link dispositions remain applicable. Change only the three authorized status fields; any additional normative or lifecycle change requires separate authorization.

Validate the resulting baseline using the accepted executable in an ordinary committed checkout. Compare complete before/after graph, lifecycle, diagnostics, effective configuration and unfiltered coverage by exact ID and eligible links, including every changed eligible test list. The expected result is 503 artifacts, 1,490 typed edges, 120 approved tests, 199/199 directly covered approved requirements, zero diagnostics and zero waivers, with no change to other lifecycle states or effective policies. These are expected results, not executed observations. Preserve D11 approved-status error severity and record actual results and revision. If a material discrepancy occurs, report it and obtain the appropriate disposition rather than weakening a criterion.

This approval authorizes only the specified transition and its verification. It does not authorize integration, release or portal publication.
