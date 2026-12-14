# M8 scope reduction and lifecycle reconciliation approval

On 2026-12-14, Benoît Bouillard, project owner, explicitly approved the following change after reviewing the v0.5.0 baseline at `d7277debda5b7bc413e83999758ddf25ce7fffc7`:

“J’approuve la mise en obsolescence de RSP-REQ-039, RSP-REQ-040 et RSP-UC-010, la suppression de la relation RSP-REQ-030 vers RSP-UC-010 et la réduction correspondante du périmètre M8. J’autorise la mise à jour documentaire et sa validation.”

## Authorized changes

- Set RSP-REQ-039, RSP-REQ-040 and RSP-UC-010 to obsolete. Retain their full definitions, original IDs and historical relationships.
- Remove only the addresses edge from RSP-REQ-030 to RSP-UC-010. Keep RSP-REQ-030 approved, its normative description unchanged and its remaining relationships intact, notably the addresses edge to RSP-UC-006.
- Reduce M8 to impact analysis and suspect relationships (RSP-REQ-037 and RSP-REQ-038, still draft). Amend the current roadmap accordingly. Do not approve the remaining M8 specification or authorize its implementation.

Git remains responsible for revision history and selection. Users can regenerate a portal from the desired checkout; for multiple repositories, users must select the corresponding revisions through their existing Git or external release process. Existing provenance, generation and publication guarantees remain unchanged. The withdrawn scope includes ReqSpindle-managed released baseline definitions, pinned reconstruction gates and built-in navigation among historical portals. Comparison against a reviewed revision for suspect-link analysis remains in scope.

The review of the engineering inputs found no other incoming relationships to the three withdrawn artifacts from non-obsolete records after the authorized transition. Links among obsolete records remain for historical traceability. RSP-CMP-006 (draft) was allocated by REQ-039; its description also mentions M5. Its disposition is outside this authorization and is left unchanged for separate review. Do not introduce a waiver or change policy severity.

## Validation and limits

Validate the applied revision using released ReqSpindle v0.5.0 and compare against the release baseline by diagnostic identity. Expect 600 records, valid integrity, complete evaluation, zero errors and zero warnings, with exactly the previously dispositioned REQ-030 addresses UC-010 warning removed, no additional diagnostic identities and unchanged approved-definition coverage of 249/249. Record actual results separately; these expectations are not execution evidence.

No product change, release/tag modification, new release, official portal publication or unrelated artifact transition is authorized. Historical decisions and acceptance evidence remain bound to their original revisions.
