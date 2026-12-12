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

For new operations: 0 successful, 1 refused/action required, 2 operational failure or invalid invocation/input. Usage errors stderr only, no stdout; help 0. Init existing generated-file conflict or disallowed destination: 1; invalid arguments/configuration or failed writes: 2. next-id incomplete scope (shallow, missing object, limit, changed refs, unreliable declaration extraction): 1, no candidate; invalid arguments/configuration or unsafe/unavailable Git operation: 2, no candidate. Operational failure takes precedence over action required. docs export conflict: 1; check missing/outdated/modified with valid manifest: 1; update preserving edits: 1; invalid/missing manifest, unsafe destination or failed write: 2; all successfully current: 0. Refusals report actionable reasons. Init/docs human-readable operation summaries stdout, warnings/errors stderr; no JSON contract for them.

next-id text stdout exactly candidate plus newline on success, empty otherwise; scope, diagnostics and advisory caveat on stderr. JSON stdout exactly one deterministic versioned report for recoverable parsed invocations; no progress/logs. Same transport/catastrophic exception as M2. Proposed exact fields:
- report_version: "0.1"; status: success, incomplete or failure; namespace and artifact_type: selected values or null if unavailable.
- candidate_id: string on success, null otherwise; max_observed: nonnegative integer (0 if none), null unless complete.
- inspection: complete, working_tree, index, local_ref_history booleans (true only when completed); head: full commit or null; refs: sorted array of objects {name, commit} with null commit for reported non-commit refs; include only observed refs, identify completed traversal via completeness flags. limits: object of documented trusted bounds and observed consumption; diagnostic reason on exhaustion.
- diagnostics: ordered array of {code, message} with stable command-local codes for incomplete history, limits, changed state, invalid declarations/configuration, unsafe or unavailable Git and other failures. advisory: string stating no reservation/global guarantee.
Determinism for identical observed inputs, options, tool and limits; no absolute checkout paths in output. Exact numeric bounds and diagnostic code inventory to be fixed in design review before implementation authorization.

## Validation presentation (REQ-205, 206, 213)

Concise default omits full effective-policy table; verbose adds detailed policy settings/results. Both use identical authoritative evaluation and selected diagnostics. Preserve outcome, integrity/evaluation/diagnostic completeness, exact counts, original severity, waiver distinction, diagnostic codes, logical locations and omission information, and access to detailed policies via verbose/policies. Color optional, never sole signal. Preserve JSON 0.2 and validation exit semantics except explicit empty-success transition. Text wording is not a byte API. Correct reported English grammar without changing rule semantics; diagnostic producers own message correctness, report component owns presentation.
