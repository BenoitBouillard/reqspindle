> **Historical original M3 contract — not an active requirement for reduced M3.** See the [reduced portal contract](m3-portal.md) and [scope decision](../planning/m3-scope-reduction.md). The following original content is retained for reference.

# M3 personal workspace architecture — normative draft

See D02, D35–D39, D41, D48–D51 in the [decision register](../planning/m3-decisions.md). CMP-009 owns separate versioned personal state; IFC-004 supplies canonical references and bounded context, never writes authoritative engineering data.

The [workspace identity and exchange contract](m3-workspace-identity.md) defines trust, identity, data model, restore/merge, immutable exchanged revisions, conflict handling and transactions. The [context and feedback contract](m3-context-feedback.md) defines target-specific comparison profiles, immutable context, response correlation and engineering authority boundaries. The [quality contract](../verification/m3-quality.md) defines safe bounded ingestion and degraded persistence. The [rendering contract](m3-rendering.md) applies to all workspace content and exports.

Received feedback view shall support search/filter/sort by contributor, package, target, type, priority, personal review progress and comparison state; group selected contributions without merging identities. Annotation view supports contextual access, search/filter, edit/archive/restore/delete and explicit export selection. Favorites, saved views and explicit review lists remain personal; preferences cannot hide mandatory engineering information. Handoff groups are independently managed personal selections, not authoritative artifacts; retain group identity/name and exact selected revision references. No accounts, central service, binary attachments or automatic transmission.

These contracts supersede the initial conceptual document. Storage mechanism, machine-readable schema production and numerical limits remain planning deliverables; no implementation authorized.
