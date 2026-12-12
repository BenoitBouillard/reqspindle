# RSP-CMP-002 lifecycle reconciliation — CD-05.2

On 2026-12-12, project owner Benoît Bouillard approved the revised definition at reviewed revision `8f9dc93e9c52575aecc3417fa9644e343eaa771f` (owner statement: “Ok”, in response to the explicit approval proposal).

## Approved description

Owns confined project configuration loading, input version dispatch, source discovery, safe content retrieval and normalization of engineering records. Records authoritative source identity, Git provenance, collection completeness and input diagnostics. Enforces applicable input limits and command-specific source access boundaries. Provides collected data to downstream components without evaluating engineering relationships or policies.

The definition removes the obsolete validate-only collection restriction and clarifies the source collection boundary without prescribing milestone-specific mechanisms. CMP-003 retains engineering relationship and policy evaluation. Approval does not authorize multi-repository collection, prescribe candidate identifier inspection strategy or settle the detailed component decomposition of M3.2 write operations. Deferred requirements remain draft. Any remaining allocation ambiguities shall be reviewed by Codex against the approved design before integration.

Authorized changes: replace the CMP-002 description and change its status from draft to approved. Preserve identifiers, titles, requirement allocations, interfaces, all other artifacts, historical baselines and implementation. Full baseline validation remains assigned to Codex on this dedicated branch. No tests were executed.
