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
| init | ordinary worktree | no (unborn allowed) |
| next-id | no; valid configuration required | no |
| validate, build | ordinary worktree | yes |

## Exit and output

For new operations: 0 successful, 1 refused/action required, 2 operational failure or invalid invocation/input. Usage errors stderr only, no stdout; help 0. Init existing generated-file conflict or disallowed destination: 1; invalid arguments/configuration or failed writes: 2. next-id incomplete filesystem inspection (unsafe selected path, unreliable declaration extraction, exceeded limit or detected state change) uses exit 1. Invalid arguments/current configuration, unsafe project root, required I/O failure or report failure uses exit 2. Both suppress the candidate. Operational failure takes precedence over action required. docs export conflict: 1; check missing/outdated/modified with valid manifest: 1; update preserving edits: 1; invalid/missing manifest, unsafe destination, detected concurrent managed-state conflict or failed write: 2; all successfully current: 0. Refusals report actionable reasons. Init/docs human-readable operation summaries stdout, warnings/errors stderr; no JSON contract for them.

next-id text stdout is exactly the candidate plus LF on success and empty on refusal or failure before delivery. Report scope, diagnostics and the advisory on stderr. JSON stdout is exactly one deterministic versioned report for recoverable parsed invocations. Usage failures follow the stderr-only rule. The [report schema](../planning/m3-2/next-id-report-0.1.schema.json) defines the exact fields.

- `report_version` is "0.1". `status` is success, incomplete or failure for exit 0, 1 or 2 respectively. `namespace` and `artifact_type` are validated selections or null when unavailable.
- `candidate_id` is a canonical ID on success and null otherwise. `max_observed` is an unpadded exact decimal string ("0" for a completed empty matching population) or null without an authoritative representable maximum.
- `inspection` contains `scope` ("configured_project_files") and `complete` (boolean). Complete means all required filesystem inspection and the observed-state recheck succeeded. Success requires complete inspection and the exact maximum. Incomplete results have a null maximum. Failure after complete inspection may retain reliable representable facts.
- `diagnostics` is an ordered array of closed code/message objects. Retain the primary refusal reason. `advisory` is the fixed scope and governance caveat in the schema.

Use the [outcome matrix](../planning/m3-2/candidate-outcomes.md) for diagnostic ordering, bounded output and the M2 recovery boundary. Consumers require exit 0 and a complete valid result. Output is deterministic for identical observed inputs, options, tool and limits. Use project-relative logical locations in diagnostics.

## Validation presentation (REQ-205, 206, 213)

Concise default omits full effective-policy table; verbose adds detailed policy settings/results. Both use identical authoritative evaluation and selected diagnostics. Preserve outcome, integrity/evaluation/diagnostic completeness, exact counts, original severity, waiver distinction, diagnostic codes, logical locations and omission information, and access to detailed policies via verbose/policies. Color optional, never sole signal. Preserve JSON 0.2 and validation exit semantics except explicit empty-success transition. Text wording is not a byte API. Correct reported English grammar without changing rule semantics; diagnostic producers own message correctness, report component owns presentation.
