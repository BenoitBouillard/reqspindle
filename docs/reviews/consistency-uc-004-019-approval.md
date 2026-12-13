# RSP-UC-004 / RSP-UC-019 consolidation — CD-01.3

On 2026-12-12, project owner Benoît Bouillard explicitly approved the consolidation proposal at reviewed revision `e8f478fd15daad374b3c962347b6fc47023bf037`.

Owner statement: “Je valide. Commit et passe au suivant”, in response to the proposed fusion and revised definition.

## Approved disposition

- Retain `RSP-UC-019` as the approved successor, titled “Explore engineering relationships, decomposition and allocation”.
- Approved description: “The reader explores relationships between engineering artifacts, reviews requirement decomposition and allocation to components or interfaces, and examines dependencies to understand the engineering structure and assess potential changes. The reader can navigate, expand and filter relationships and use textual navigation when visualization limits are reached.”
- Retain the four existing actor relationships and add `RSP-ACT-001` (requirements author). Preserve the complete historical `RSP-UC-004` record, mark it obsolete and identify its successor.
- Redirect addresses edges from approved `RSP-REQ-007`, `010`, `015`, `019`, `022`, `048` and draft `RSP-REQ-026`, `029`, `037` to UC-019. Preserve requirement wording and status. Leave UC-009 unchanged.

## Boundaries

The consolidation preserves human exploration of engineering dependencies and allocation without introducing automated change-impact assessment or accelerating future milestones. No source code, policies, waivers, historical baselines or other branches are changed. Expected warning count: 34 to 28 under v0.3.1, subject to subsequent validator execution. Codex will review coherence and any necessary code/test changes on this dedicated branch before separately authorized integration.
