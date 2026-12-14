# M5.1 — Round 1 specification correction response

Reviewed candidate: `d8722f1a84009e82f9c1ac14730ce98d29908156`, tree `f3f49a2a0a2d370eaf7183f43fe69732b21cb922`. Reviewer verdict CORRECTIONS_REQUIRED (3 high, 4 medium blockers; 2 low recommendations). This is an author-side proposed correction, not independent closure or approval.

| Finding | Draft response | Main acceptance extensions |
| --- | --- | --- |
| HIGH-01 | MCP authorization, logical identity, whole-context bounded observation/recheck, immutable documents, freshness and failed refresh; same reference for writes | 294, 295, 302, 310 |
| HIGH-02 | Independent startup, document and destination authority; physical preview binding; independent CLI eligibility check; REQ-328 scoped to change sets | 293, 302, 305–307, 310–313 |
| HIGH-03 | Conditional restoration, durable preimages and expected state, concurrent edits and interruption recovery, post-write validation | 307, 310, 313, 314 |
| MEDIUM-01 | Exact draft/proposed transitions, no-op and obsolete rules, coverage-policy consequences; rejected/superseded refusal confirmed by owner under D30 | 305, 309, 312 |
| MEDIUM-02 | Complete reliable evaluation on both sides; B1 subset B0, stable M2 identities, clipping distinction | 310, 312, 314 |
| MEDIUM-03 | Explicit field replace/remove/omit and edge semantics, schema/version and body handling, current-file IDs versus actual collection eligibility, destination collisions | 304–308, 311 |
| MEDIUM-04 | Literal search, filter combinations, canonical traversal/context, scope and coverage, continuation and oversized details | 296–303 |
| LOW-01 | Remove illustrative reuse-only derivations and analogous write-safety/collection links that do not refine the parent; retained dependencies are documented in the contracts | Review semantic traceability |
| LOW-02 | Keep allocation deferred; disposition actual allocation warnings before baseline approval, do not manufacture allocations | Approval-stage validation |

The new contracts are [MCP](../architecture/m5-1-mcp.md) and [Change Sets](../architecture/m5-1-change-sets.md). Existing D01–D29 and scope remain controlling. Detailed format spelling, numerical limits and mechanisms are design choices; no production implementation or extra feature is authorized.

Owner decision D30 = C was explicitly approved on 2026-12-14; see the decision register. The contract, REQ-323 and TST-309 now require refusal of effective revisions of rejected/superseded ADRs. No open owner choice remains from round one. The seven blockers remain subject to independent review; no formal specification approval or implementation authorization is inferred.

Checks by author: readback of correction commit c5d88a94c8802fc87ff77d46abf617275e43c74b confirmed all 36 requirement and 28 test IDs, draft statuses, test methods and 41 verifies links unchanged. D30 finalization is limited to the decision record, contract, affected requirement/test and review records. No ReqSpindle v0.5.0 execution, diagnostic comparison, MCP connection experiment or product acceptance evidence is claimed. Before formal approval obtain revision-bound deterministic validation against baseline `5149830dc4805e049505a82f93b9ae05eaaa914d`; compare complete diagnostic identity populations and disclose clipping or unavailable facts. Targeted independent review should assess the seven blockers, disposition of low findings, and material regressions, without repeating the full initial review.
