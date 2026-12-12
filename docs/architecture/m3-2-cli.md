# M3.2 CLI and presentation

Draft M3.2 normative proposal; effective only after explicit owner approval. Accepted v0.3.1 contracts remain unchanged except for the explicit successor obligations in [transition](m3-2-transition.md).

## Commands

```text
reqspindle --version
reqspindle init [--project PATH] --name NAME --namespace NAMESPACE [--artifacts-dir PATH]
reqspindle next-id [--project PATH] --type TYPE [--namespace NAMESPACE] [--format text|json]
reqspindle docs [--output-dir PATH] [--check | --update [--force]]
reqspindle validate [--project PATH] [--format text|json] [--verbose]
```

Project defaults to current directory, text default. Guide destination default docs/reqspindle relative to current directory. --version emits installed product version and newline only; no project/Git access. Help succeeds without project access. Reject invalid option combinations, including --force without --update, --check with --update, and --verbose with JSON. Preserve prior rules, policies, build syntax and exits. New commands are noninteractive and offline. No Git mutations.

| Command | Git required | HEAD required |
|---|---|---|
| --version, rules, docs (all modes) | no | no |
| policies | no; valid configuration required | no |
| init, next-id | ordinary worktree | no (unborn allowed) |
| validate, build | ordinary worktree | yes |

## Exit and output

For new operations: 0 successful, 1 refused/action required, 2 operational failure or invalid invocation/input. Usage errors stderr only, no stdout; help 0. Init existing generated-file conflict or disallowed destination: 1; invalid arguments/configuration or failed writes: 2. next-id incomplete required snapshot scope (missing required object, limit, changed observed state, invalid selected-snapshot or indexed configuration, unresolved index conflicts, unreliable declaration extraction): 1, no candidate; invalid arguments/current configuration or unsafe/unavailable Git operation: 2, no candidate. Shallow ancestry or missing unselected ancestors alone do not prevent next-id success. Operational failure takes precedence over action required. docs export conflict: 1; check missing/outdated/modified with valid manifest: 1; update preserving edits: 1; invalid/missing manifest, unsafe destination, detected concurrent managed-state conflict or failed write: 2; all successfully current: 0. Refusals report actionable reasons. Init/docs human-readable operation summaries stdout, warnings/errors stderr; no JSON contract for them.

next-id text stdout exactly candidate plus newline on success, empty otherwise; scope, diagnostics and advisory caveat on stderr, explicitly stating that ancestor history is not inspected and historical non-reuse is not guaranteed. JSON stdout exactly one deterministic versioned report for recoverable parsed invocations; no progress/logs. Same transport/catastrophic exception as M2. Proposed exact fields:
- report_version: "0.1"; status: success, incomplete or failure; namespace and artifact_type: selected values or null if unavailable.
- candidate_id: string on success, null otherwise; max_observed: exact nonnegative decimal integer represented as a canonical unpadded JSON string ("0" if none), null unless inspection is complete. candidate_id is the authoritative exact identifier; do not rely on floating-point numeric precision.
- inspection: scope: "selected_commit_snapshots"; complete, working_tree, index, selected_commit_snapshots booleans (true only when completed); head: full commit or null, with head_state distinguishing resolved, unborn and unavailable; refs: sorted array of observed required named refs (refs/heads/*, refs/remotes/*, refs/tags/*) as objects {name, commit}, with null commit for reported non-commit tags, or null if enumeration did not establish any reliable population. Detached HEAD is represented by head/head_state; excluded ref namespaces are not inventoried. Include ref_inventory_complete and omitted_ref_count (exact when known, null otherwise), independently of selected-snapshot inspection completeness. limits: object of documented trusted bounds and observed consumption, with unknown values null; diagnostic reason on exhaustion. Report the selected-snapshot configuration exclusion rule and count of distinct configuration-free selected snapshots skipped when known; otherwise null.
- diagnostics: ordered array of {code, message} with stable command-local codes for incomplete required snapshot inspection, limits, changed state, invalid declarations/configuration, unsafe or unavailable Git and other failures. advisory: string stating no reservation or historical/global non-reuse guarantee, no ancestor traversal, and the scope limitations specified in m3-2-next-id.md.
Status success corresponds to exit 0 and requires every required inspection stage completed and a successful observed-state recheck (inspection.complete true), a non-null candidate and exact max_observed. Incomplete corresponds to exit 1 and failure to exit 2; neither may contain a candidate. inspection.complete is false unless all required stages and recheck succeed; stage flags mean completed, not merely attempted. If report construction fails after completed inspection, return failure with no candidate (retain known inspection facts only if reliable). Unknown populations must not be presented as authoritative empty ones; a failure before enumeration uses null refs and incomplete inventory. Bound report bytes and ref/diagnostic restitution deterministically, distinguish omitted known items from unknown populations, report exact omission counts when known and never equate output clipping with inspection completion. Retain the essential outcome, completeness and refusal reason; if they cannot be reliably delivered, return exit 2 and no candidate, attempting a minimal valid failure envelope under the M2 recovery boundary. Determinism for identical observed inputs, options, tool and limits; no absolute checkout paths in output. Define stable diagnostic ordering, exact schema, numeric and output bounds and diagnostic code inventory in design before implementation authorization.

## Validation presentation (REQ-205, 206, 213)

Concise default omits full effective-policy table; verbose adds detailed policy settings/results. Both use identical authoritative evaluation and selected diagnostics. Preserve outcome, integrity/evaluation/diagnostic completeness, exact counts, original severity, waiver distinction, diagnostic codes, logical locations and omission information, and access to detailed policies via verbose/policies. Color optional, never sole signal. Preserve JSON 0.2 and validation exit semantics except explicit empty-success transition. Text wording is not a byte API. Correct reported English grammar without changing rule semantics; diagnostic producers own message correctness, report component owns presentation.
