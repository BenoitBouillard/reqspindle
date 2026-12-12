# RSP-UC-003 / RSP-UC-018 consolidation — CD-02

On 2026-12-12, project owner Benoît Bouillard explicitly approved the consolidation proposal based on reviewed revision `4157cdc59b754128b23c4fd05388b4586887a685` on `work-engineering-consistency`.

Owner statement: “Oui, j’approuve cela. Nous mettons à jour les exigences dans cette branche dédiée. Ensuite nous demanderons à Codex de faire les valider la cohérence et faire modifications de code si besoin, toujours dans cette branche avant intégration dans main.”

## Approved disposition

- Retain `RSP-UC-018` (Consult and search engineering information) as the approved successor. Its revised description is: “The reader opens the generated engineering portal, inspects the dashboard, searches and filters catalogues, opens artifact detail pages, navigates related artifacts and follows source provenance. Absent or incomplete engineering information is explicitly identified.” Its six actor relationships remain unchanged.
- Retain the complete historical `RSP-UC-003` record, mark it `obsolete`, and document the successor and rationale. Do not reuse the identifier.
- Redirect the existing `addresses` relationships from approved `RSP-REQ-016–022`, `RSP-REQ-217` and `RSP-REQ-227` to UC-018. REQ-020 already addresses UC-018; remove only its redundant UC-003 edge.
- The dependency inventory additionally identified draft `RSP-REQ-027` and `RSP-REQ-040`. Redirect their UC-003 edges to the same successor as a necessary consequence of consolidation. Their draft status and requirement wording remain unchanged; this is not approval of these future requirements.

## Rationale and boundaries

UC-003 and UC-018 describe overlapping portal consultation goals. UC-018 is the more detailed approved scenario; the consolidated wording explicitly preserves relationship navigation and supports consultation of generated portals. AI coding agents ordinarily consume authored Git artifacts and machine-readable reports directly; incidental portal verification does not require adding ACT-007 to the nominal consultation scenario. The obsolete UC-003 record preserves historical actor relationships.

No requirement wording, identifiers, acceptance definitions, policy settings, waiver declarations, source code or historical baselines are changed by this consolidation. The expected warning count is 43 to 34 under v0.3.1, conditional on unchanged inputs; this is a static projection, not a validator run. Two draft references are redirected to prevent new obsolete-target warnings.

Codex shall subsequently review semantic and structural consistency, validate the resulting engineering baseline, and assess and implement any necessary code/test changes on this dedicated branch before separately authorized integration into main. M3.2 planning remains independent; no merge or release is authorized by this decision.
