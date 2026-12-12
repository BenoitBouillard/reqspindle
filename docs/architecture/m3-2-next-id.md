# M3.2 candidate identifier discovery

Draft M3.2 normative proposal; effective only after explicit owner approval. Accepted v0.3.1 contracts remain unchanged except for the explicit successor obligations in [transition](m3-2-transition.md).

## Eligibility (REQ-207, 208, 220, 221)

Read current configured single-source project in an authorized ordinary Git worktree, including unborn HEAD. Select one supported artifact type using canonical type names and prefixes from data-model.md; select an authorized namespace explicitly unless exactly one is configured. Compute max numeric suffix plus one (001 if none), using canonical grammar including minimum three digits and no excess leading zeros. Never fill gaps.

Inspect the union of:
- current eligible tracked and unignored untracked working-tree files using current configuration and M1 discovery rules;
- staged index snapshot (including index-only declarations), using its configuration when present, otherwise current valid configuration for pending initial adoption; inspect both current and index scope where needed to prevent missing pending declarations;
- all commits reachable from locally available refs and HEAD, including detached HEAD, branches, remote-tracking refs, annotated/lightweight commit tags and other local commit refs. Snapshot ref names and resolved commit IDs, and inspect each historical tree with its own supported root configuration, namespace and include patterns. Include deleted files from earlier revisions. A historical declaration in the requested namespace/type counts even if that namespace has subsequently moved or been removed.

Use canonical YAML bundle or Markdown envelope declarations, not unrestricted text search. Include obsolete records, duplicate declarations and recoverable canonical IDs even if other fields or policies are invalid. Count canonical IDs matching the requested namespace and prefix independently of unrelated record errors. If relevant declarations cannot be reliably determined, refuse. Ignore ignored untracked files only; tracked files remain eligible. Git tree and index entries must satisfy applicable path and regular-file safety rules. Historical paths use exact stored names.

Revisions before adoption without configuration and without identifiable ReqSpindle artifacts need not contribute. A configuration missing in an otherwise adopted history, unsupported or malformed configuration, or malformed input preventing reliable declaration extraction makes inspection incomplete. To distinguish pre-adoption from an unexplained configuration gap, inspect ancestry and recognizable canonical artifact envelopes in safe supported files; if absence of relevant declarations cannot be established within bounds, refuse rather than guess. This conservative recognition rule is a proposed contract detail for independent review, not unrestricted ID text search.

## Completeness and safety

Use trusted local Git under M1 controlled environment, suppress optional writes and lazy fetching. Reject unsupported metadata, replacement refs or external object-store redirection when safe interpretation cannot be guaranteed; do not execute filters, helpers or repository commands. Dereference annotated tags; non-commit refs are reported and skipped. No HEAD is permitted only for genuinely unborn HEAD; other unresolved refs/objects fail. Shallow ancestry truncation, missing required objects, ambiguous index states that cannot be inspected, unsupported configuration, resource exhaustion or observed changes to refs/current inputs/index invalidating the snapshot prevent candidate issuance. Recheck the observed ref set and inputs before returning. No claim of atomic snapshot against undetectable concurrent changes.

Document deterministic trusted resource limits and test representative substantial history with layout changes and multiple refs before implementation-plan approval. In-memory deduplication is allowed only if eligibility in each historical configuration context is preserved. No persistent index, cache or network. If feasibility requires a smaller scope, seek explicit owner arbitration.

Report inspected scope, ref identities, completeness and reason for refusal per [CLI](m3-2-cli.md). No writes or reservation. A result is advisory, not a guarantee against concurrent allocation, unseen history, pruned objects or other repositories. Historical non-reuse and branch coordination remain governance responsibilities.
