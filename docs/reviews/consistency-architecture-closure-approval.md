# Architecture lifecycle reconciliation — CD-05 closure

On 2026-12-13, project owner Benoît Bouillard explicitly approved the grouped architecture disposition at reviewed branch revision `b887a4f86685dba66e8d419320e9ba8614126d5e` (owner statement: “Je valide”). The review also considered the integrated M3.2 requirements and architecture contracts on main at `a683191e45ec4ff4c92a9fc6d36dd1ecd337afa4`.

Approve CMP-007 (Static portal generator), CMP-008 (Portal client runtime) and CMP-010 (Publication and verification integration) without changing their definitions. Their existing boundaries cover static generation, read-only client consultation, and provider-neutral CI/deployment integration, including the M3.2 empty-graph transition. Publication eligibility does not grant disclosure authority.

Approve IFC-002 (Normalized portal input), IFC-003 (Static presentation contract) and IFC-005 (Build automation contract) without changing their definitions.

Approve IFC-001 (Collection and diagnostic exchange) with the following explicitly accepted description:

Exchanges authoritative collection and evaluation facts, normalized records, canonical authored edges, derived incoming references, source provenance, effective settings, declared waivers, diagnostic identities, counts and completeness information. Distinguishes complete available graphs, including empty graphs, from unavailable graphs according to the applicable integrity, evaluation and restitution contracts. Consumers shall not recompute engineering semantics or infer unavailable information.

Retain CMP-009 and IFC-004 in draft, unchanged, because personal workspace capabilities remain deferred. CMP-005 and CMP-006 remain draft as recorded in CD-05.5. CMP-001–004 retain their previously approved definitions.

Result: seven approved components and four approved interfaces; three components and one interface intentionally deferred. Preserve all IDs, titles, requirement allocations and interface relationships. This decision does not approve deferred functionality, authorize new implementation scope or settle detailed M3.2 implementation allocation questions.

Authorized changes: seven status fields from draft to approved and precisely the IFC-001 description above. No other artifact or runtime changes. Codex shall verify detailed semantic and structural coherence against integrated M3.2 on this dedicated branch before integration into main. No tests were executed.
