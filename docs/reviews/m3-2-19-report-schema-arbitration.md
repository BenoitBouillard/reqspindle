# M3.2-19 — I1 report 0.2 empty-graph schema arbitration

On 2026-12-12, the project owner explicitly approved the proposed M3.2-19 arbitration and continuation of I1, responding "Oui" to the recommendation to approve the narrowly scoped schema relaxation. The approved plan and implementation authorization are recorded at 50d1c1b83985c98ec050d888d8133b24f2115b57.

## Conflict and decision

REQ-203 requires a complete available graph with zero artifacts, nodes and edges. The accepted report 0.2 schema contains minItems: 1 at #/$defs/graph/properties/artifacts; this constraint was directly verified in the repository at the authorization revision. A null graph would mean unavailable, not empty.

The owner authorizes removing only that constraint from the candidate report schema and packaged counterpart, retaining report_version 0.2 and all other constraints. Preserve semantic graph/count, policy and waiver invariants. Previously schema-valid reports remain valid with the relaxed candidate schemas. New available empty graphs are rejected by the pinned v0.3.1 report schema; consumers must update their schema. Historical released versions remain unchanged. Document this asymmetry alongside the already approved YAML input relaxation.

## Impact and verification

REQ-203 and REQ-227 retain their approved identities and descriptions; this decision explicitly clarifies the necessary successor schema obligation and renews approval of that narrow contract change. Update the transition, technical plan and existing TST-203/213 oracles. No new test ID or lifecycle promotion. Verify exact source/packaged schema delta, old valid reports against candidate schema, complete empty reports against both schemas, nonempty and unavailable controls, unchanged other constraints and both asymmetries in release notes. Preserve all unrelated specification, plan and implementation gates.

Codex reported 91 passed, three empty-graph schema failures and one Windows-only skip with the unchanged schema; a temporary relaxation experiment passed nine targeted I1 cases. These are author-reported experimental results, not final candidate verification. The local I1 draft was uncommitted at the time of arbitration. No runtime code or schema is modified in this approval commit. Codex shall preserve its local work, implement the approved delta, execute affected I1 checks and proceed only after the approved increment exit criteria are met.
