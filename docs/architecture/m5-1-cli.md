# M5.1 — CLI and trusted selection design (0.1)

Status: draft design under owner-agreed A33–A40. Governing [MCP contract](m5-1-mcp.md), [change-set contract](m5-1-change-sets.md), [identity contract](m5-1-identities.md) and existing [CLI conventions](m3-2-cli.md). Applies to REQ-302–304, 315, 317–334 and 336; TST-291–293, 302, 304–315 and 317. The companion [CLI schema catalogue](m5-1-cli-contracts.json) defines the draft documents, selection and apply report shapes. No changes to released commands or configuration.

## Invocation

```text
reqspindle mcp --project PATH [--documents FILE]
reqspindle changeset preview --project PATH --file FILE --selection FILE
    [--documents FILE] [--format text|json]
reqspindle changeset apply --project PATH --file FILE --selection FILE
    [--documents FILE] --preview-id DIGEST [--format text|json]
```

All shown non-bracketed options are required; each may occur once. Text is the default report format. Explicit project selection is required for these new commands, unlike legacy commands that default to the current directory. Resolve CLI paths relative to the invocation working directory, not the proposal or selection file. --project follows existing M5 context/root admission and resolved HEAD rules. Help does not access project data or require the optional SDK. Reject unknown arguments, duplicate options, invalid formats, malformed digest, or missing required arguments before project mutation. No --force, implicit apply, auto-refresh of proposal, Git operation or interactive authorization. No additional operational recovery command is introduced by this design; safe recovery procedures are specified in m5-1-writing-recovery.md. The existing --version, validate, build, traceability, rules, policies, next-id, init and docs interfaces retain their contracts.

MCP supports standalone, federated-source and federated-project under the approved scope restrictions. Changeset preview/apply require a complete, structurally valid closed standalone or federated-project reference with complete applicable evaluation; source-local context is not eligible. The optional MCP SDK is needed only for mcp. Its absence produces a concise stderr diagnostic and exit 2, including installation guidance; no protocol stdout. Normal MCP stdout is reserved for protocol messages and stderr for sanitized operational diagnostics. Normal orderly shutdown exits 0; startup invocation/operational failure exits 2, scope refusal exits 1 if established before protocol service. After initialization report request-level outcomes through MCP, not as command exit codes. A protocol delivery failure cannot be reported as a successful consultation. No network listener.

## Independent input selection

--file identifies the untrusted proposal described by the existing [Change Set schema](m5-1-change-set-0.1.schema.json). --selection identifies a user-selected trusted local document, not a document chosen by the proposal. --documents identifies a separate user-selected authorization document. A path or claim embedded in authored text is never authority. Independent explicit selection is not authentication of the user or evidence of personal review.

Read each selection document as a single bounded UTF-8 YAML or JSON mapping with released strict parsing controls: no duplicate keys, aliases/anchors, unknown tags, multiple documents or non-JSON values; exact version, closed objects, no coercion. Proposed maximum 1 MiB per selection/authorization file, nesting depth 50, with maximum 500 destination entries and 100 document entries. Do not follow unsafe or substituted input file identities. Store proposal, selection and document-authorization files outside the selected checkouts and selected engineering inputs; reject overlap with protected paths and selected project inputs. This is a conservative initial operational design under A07, not a new engineering configuration field. Resolve selected input paths in the caller's context; internal paths are logical, root-relative portable paths using existing no-redirection and safe-segment predicates. Do not discover other selection files or inherit document grants from the proposal. Preview and apply read the same independently selected authority; compare normalized authorization, not merely a filename. Re-establish at apply. No selection file may grant authority outside admitted roots.

### Document selection 0.1

```yaml
documents_version: "0.1"
documents:
  - source: reqspindle
    path: docs/architecture/m5-1-mcp.md
  - source: reqspindle
    path: docs/planning/m5-1-decisions.md
```

Each entry specifies an admitted logical source and exact root-relative regular .md path. Reject duplicates, unsafe paths, unknown sources and attempts to authorize Git metadata, nested roots, sensitive/excluded paths or redirects under the functional contract. Sort the normalized selection by source/path. Enforce 100 entries, 1 MiB per document and 20 MiB aggregate captured document bytes. Omission of --documents is the empty associated-document selection; installed version-matched guides and schemas remain available. On refresh the selected authority may not expand or change; reselect/restart if it changes. Preview/apply must establish the same document selection and observed contents as the reference snapshot. Do not use the CLI path spelling of the external selection file in the portable snapshot ID.

### Writable source and destination selection 0.1

```yaml
selection_version: "0.1"
source: reqspindle
destinations:
  "@new-use-case":
    path: docs/use-cases/new-feature.yaml
    mode: create
    schema_version: "0.1"
  "@new-requirement":
    path: docs/requirements/new-feature.yaml
    mode: create
    schema_version: "0.1"
```

The source must be one independently admitted owning logical source, not a physical path. Destination keys are exact temporary IDs, one per creation, no extras; empty mapping is valid for update/relationship-only proposals. Each entry supplies path, mode create/append and optional schema_version (0.1 or 0.2). Create defaults to 0.1 if omitted, requires a nonexistent eligible .yaml or .md path. Append requires an existing eligible YAML bundle and preserves its actual envelope version; if schema_version supplied it must match. Never append to Markdown or unrelated files. Multiple creations may target one YAML bundle only with consistent normalized mode/version; at most one artifact per new Markdown file. Existing edited artifacts stay in their authorized original file, with original schema version. A create destination may not coincide with any existing file or another protected input. Apply existing path restrictions, namespace ownership, tracked/unignored eligibility and configured selection. No symlink, nested root, new ignored untracked artifact, destination substitution or writes to other sources. Require existing authorized destination parent directories in the candidate design (operator prepares missing directories separately before a fresh reference/preview); no implicit destination mkdir. Review this refinement against approved scope. Confined temporary staging directories follow the writing/recovery contract. Refuse before mutation where safe creation cannot be established. Exact native identity checks and handling of any required new directories are subsequent recovery design items.

Normalize mappings by temporary ID and source/path for the plan; bind actual independently resolved authority, destination pre-state, effective schema version and resolved IDs to preview identity. Proposal metadata cannot override any selection. Existing configuration format is unchanged.

## Preview output

Use [preview result 0.1](m5-1-preview-0.1.schema.json). Text must show full preview ID when eligible, reference and source, complete reviewable authored and lifecycle differences, affected logical paths, ID mapping, no-ops, diagnostic/coverage comparison and explicit eligibility/reasons. A concise summary alone is not sufficient. JSON renders the same complete reviewable facts. Full required differences cannot be silently clipped; refuse eligibility if not representable. Released bounded diagnostic details are permitted with explicit omissions and full blocking identity comparison established. A preview performs no project writes or Git mutations and does not reserve candidate IDs. Reports go to stdout; the command does not create preview files in the project. Users storing redirected output must choose a safe external path before running the command: shell redirection occurs before ReqSpindle starts and cannot be made safe by the CLI itself.

## Apply output

Use apply_version "0.1" in JSON, independently of preview/proposal versions. The report includes status, tool version, project/source, supplied preview ID, matched preview ID (only if independently established), change_set_id, reference_snapshot_id, actual_snapshot_id when established, candidate/resolved ID mapping, affected logical paths with per-path disposition, final evaluation facts, restoration/recovery status and actionable reasons. Report reliable facts only, distinguish null (unavailable) from known empty arrays. Never expose recovery preimages, raw native root identities or secrets in normal reports. A recovery-required result includes the user-locatable recovery record location (local operational output only) when available and unresolved paths; the private recovery schema and writing design define format/location and discovery after interruption. Text carries equivalent material outcomes. An applied outcome requires all intended effects and final validation matching the reviewed plan, not merely completed file writes. No_changes requires a matched eligible no-op and no project mutation. A restored outcome requires confirmed restoration of affected state, not just attempted rollback. A rejected outcome has no project writes. Do not describe a partial/uncertain result as success.

## Status, exit and output matrix

| Command | Status | Exit | Guarantee |
| --- | --- | --- | --- |
| preview | eligible | 0 | Complete eligible review, no project writes |
| preview | ineligible | 1 | Established evaluation or gate refusal, no project writes |
| preview | rejected | 1 | Invalid proposal/reference/selection semantics, no project writes |
| preview | failure | 2 | Operational failure, no project writes |
| apply | applied | 0 | Matched eligible plan, final actual result confirmed |
| apply | no_changes | 0 | Matched eligible no-op, no project mutation |
| apply | rejected | 1 | Refused before project mutation, including stale/mismatched preview |
| apply | restored | 2 | Application failed, affected state confirmed restored |
| apply | recovery_required | 2 | Mutation/restore uncertainty or unresolved affected paths |
| apply | failure | 2 | Operational failure with no project mutation established |

Invalid CLI invocation (as distinct from a well-formed invocation with rejected proposal or selection document) exits 2 with stderr only and no stdout. Help exits 0. For a parsed invocation with a reliably deliverable report, produce exactly one complete text rendition or UTF-8 canonical compact JSON document plus LF on stdout, no unrelated text; stderr empty except bounded operational/transport diagnostics as needed. Operational failure takes precedence over rejection. If mutation may have occurred, use restored or recovery_required as appropriate, not a pre-write failure claim. After interrupted/partial output, never append a second result or claim success; exit 2 if possible. Abrupt termination may prevent any report or reliable exit code; durable recovery information must be independently discoverable. Consumers require recognized schema, consistent outcome/exit, complete delivery and, for application, confirmed final validation. No report or digest grants authority.

## Review and verification

The CLI must re-establish independent authority and eligible reviewed plan before applying and cannot bypass the recovery contract. TST-291–293 cover startup/optional transport, TST-302 document scope, TST-304–314 proposal/destination/preview/apply/recovery and TST-315/317 guidance and real-client workflow. Design review shall check the explicit project option, external operational storage restriction, existing-parent refinement, input decoding, selection/version mapping, no-force and exit/shape consistency. Native write/recovery, durable storage and exact nested evaluation projection remain to be designed; schema catalogue is draft, not installed. No product implementation or acceptance evidence is claimed.

## A49–A52 integration (approved functional amendment)

Installed CLI help and guidance must explicitly state the operator quiescence precondition for apply and manual recovery, including all selected sources and associated documents; the lock coordinates cooperating ReqSpindle writers only. Do not add a force or confirmation bypass or claim automatic exclusivity. Detected pre-mutation conflict refuses with no project writes. An observed check-to-operation race can displace an unexpected version; the approved amended behavior is recovery_required / exit 2, stop automatic operations, retain all available versions, identify affected target and actual preserved location via the local recovery report and journal. The journal's recorded staging paths and per-file associations provide the exact recovery location; no new portable/MCP fields or new command. A pending unresolved transaction blocks apply with recovery_required even before a new mutation. A50 metadata support/refusal follows m5-1-writing-recovery.md. The amendment is approved and integrated; no implementation until executable gates and separate authorization are satisfied.

## Round-one reconciliation (H1–H3/M1)

Under the approved amendment the operator quiescence includes topology/mount changes; pre-operation observed substitution/relocation never followed. The first possible in-checkout operational staging effect is project mutation, even before artifact publication. After such an effect, return restored/2 only when all affected target and operational state is confirmed restored, otherwise recovery_required/2; no rejected or failure no-mutation claim. The apply recovery object records project_mutation (none/possible/occurred) for this invocation and unresolved_objects with stable private journal object IDs and verified/unknown/absent location state (null if unavailable). A pending unrelated-to-this-invocation mutation may cause recovery_required with project_mutation none. Journal path plus recorded object associations disclose verified preserved locations or explicit uncertainty, never guess relocated paths. The global and writable-root locks and deterministic pending discovery in writing design govern all apply invocations. No new command or override. Existing destination parent must exist. External proposal/selection and durable journal remain outside checkouts; confined transient operational staging is the explicit exception.

Round-two outcome invariants: applied => project_mutation occurred; no_changes/rejected/failure => none; restored => possible or occurred with confirmed final restoration; recovery_required => none/possible/occurred, including prior pending record. A prepared journal abandoned before any mutation intent/attempt is durably closed as private aborted_before_mutation before rejected/failure delivery; failure to close is unresolved and recovery_required. This is not a new public status. Target location/ownership and transferred-role details are private journal data; use affected paths and journal associations to report verified or unknown locations, never mislabel transferred objects as cleanup candidates.
