> **Historical original M3 contract — not an active requirement for reduced M3.** See the [reduced portal contract](m3-portal.md) and [scope decision](../planning/m3-scope-reduction.md). The following original content is retained for reference.

# M3 build command and result — normative draft

D16–D18, D26, D31, D42–D44. This is the proposed public build 0.1 contract; existing validate, rules and policies contracts retain their output versions and semantics, with the explicit configuration version extension in [configuration](m3-configuration.md).

## BLD-01 — Invocation

    reqspindle build [--project PATH] [--output-dir PATH] [--format text|json]
                     [--publication-policy validated|integrity_valid|diagnostic_allowed]
                     [--require-clean | --allow-dirty] [--require-publishable]

Default project is current directory, format text. Other defaults and precedence are CFG-03/04. No positional arguments, repeated options, unknown switches or simultaneous clean flags. Help exit 0 stdout; usage error exit 2 stderr with empty stdout and no project access. Parsed invocations are offline, noninteractive and never deploy, modify source/config/Git, or execute project code. CLI invokes the existing evaluation pipeline once if applicable. Stages in order: common configuration, portal options, engineering configuration resolution, destination authorization (including explicitly classified prior transaction recovery), engineering evaluation and restitution, authorized resources, staging/verification, activation/cleanup, eligibility, result transport. Stop dependent stages on failed prerequisites; normal engineering configuration rejection under D52 skips dependent evaluation and resource reads but still performs qualified restitution and safe diagnostic generation. Destination authorization does not modify existing output except verified recovery of a previously interrupted transaction before any new transaction. No generation from invalid common configuration or invalid portal options.

## BLD-02 — Outcome matrix

Validation facts use exactly the M2 report matrix. Build status and validation status are independent. This table assumes verified activation whenever mode is shown, and ignores clean requirement temporarily.

| Established evaluation | M2 status/exit | Integrity | Evaluation complete | Mode | validated | integrity_valid | diagnostic_allowed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Complete, no unwaived error (including warning-only noncompliance) | success/0 | valid | true | engineering | yes | yes | yes |
| Complete, blocking policy | invalid/1 | valid | true | engineering | no | yes | yes |
| Input rejection after valid common/engineering and portal settings, no established integrity violation | invalid/1 | not_evaluated | false | diagnostic_only | no | no | yes |
| Established structural or SCC violation | invalid/1 | invalid | false | diagnostic_only | no | no | yes |
| Normal engineering configuration rejection with trusted common envelope and valid portal options | invalid/1 | not_evaluated | false | diagnostic_only | no | no | yes |
| Common configuration rejected | invalid/1 | not_evaluated | false | none | no | no | no |
| Operational failure before integrity established | failure/2 | not_evaluated | false | none | no | no | no |
| Operational failure after violation | failure/2 | invalid | false | none | no | no | no |
| Operational failure after integrity, before all policies | failure/2 | valid | false | none | no | no | no |
| Restitution failure after complete evaluation | failure/2 | valid | true | none | no | no | no |
| Portal options or destination rejected before evaluation | not_run/null | unknown | null | none | no | no | no |
| Resource, staging, verification or activation failure | retained established facts | retained | retained | none newly verified | no | no | no |

For common configuration rejection or operational loading failure the shared configuration adapter shall produce the corresponding M2 terminal facts and normal bounded restitution when possible (invalid/1 or failure/2 respectively). For independently valid portal settings and normal engineering rejection, retain invalid/1, not_evaluated integrity/compliance, evaluation_complete=false, graph_available=false, project/settings/waivers unavailable, sources=[] and exact selected diagnostic facts; no Git inspection, no resource reads. A portal option rejection before engineering resolution yields not_run with all validation fields null except status. Destination rejection retains any already-established engineering rejection, otherwise not_run. Never invent facts. Input limits and unsafe discovery do not themselves establish invalid integrity. Operational failure takes precedence over invalid data. No graph on incomplete evaluation or restitution failure. No successful generation from operational evaluation failure, even if policy results are retained. The retained validation exit is the outcome of the engineering pipeline, not the build exit.

After verified activation, policy eligibility is computed from the applicable column AND, when require_clean=true, established cleanliness=clean. Unknown cleanliness fails the clean condition. No activated verified generation means eligible=false for every policy. Any terminal build failure, including cleanup or result construction failure after verified activation, is ineligible regardless of active bytes. A policy violation at severity warning does not block validated; waived outcomes are not unwaived errors. No extra compliance criterion. Technical eligibility never grants disclosure or deployment authority.

| Build terminal outcome | status | exit | Output |
| --- | --- | --- | --- |
| Verified activation, gate absent or eligible | success | 0 | New verified portal |
| Verified activation, gate requested and ineligible | gate_rejected | 1 | Same new verified portal retained |
| Parsed invocation fails any required stage | failure | 2 | Destination state independently recorded |
| Transport failure after activation | failure if deliverable | 2 if possible | Verified active portal need not be removed |

## BLD-03 — Build JSON envelope 0.1

After parsing, stdout contains one UTF-8 compact JSON document with recursively sorted keys and trailing LF. Logs, progress, tracebacks and raw subprocess output are excluded. Text mode presents equivalent semantic facts; wording is not an API. All root keys below are required, additional keys forbidden in version 0.1. Null means not established/not applicable as defined below, never an empty evaluated population. No timestamps or incidental host details in published portal files. Build result is operational, not a file automatically placed in the portal.

| Key | Type / meaning |
| --- | --- |
| build_version | string constant "0.1" |
| tool_version | installed package version string |
| status | success, gate_rejected, failure |
| exit_code | integer 0,1,2; agrees with process on delivered result |
| stages | object with every fixed stage key from BLD-04 |
| validation | object: status (not_run, success, invalid, failure), exit_code (null or 0/1/2), integrity (null or valid/invalid/not_evaluated), evaluation_complete (boolean or null), policy_compliance (null or compliant/compliant_with_waivers/non_compliant/not_evaluated), graph_available (boolean or null), summary (M2 summary object or null), restitution (object with diagnostic_counts (released detected/exported/omitted object) and separate diagnostics_complete boolean, or null) |
| provenance | object: project (string or null), project_id (valid ID or null), sources (M2 provenance array or null), cleanliness (clean, dirty, unknown); no invented source |
| settings | object keyed by CFG-03 leaf paths with each value and origin, or null until validated; gate_requested boolean is in publication |
| generation | object: status (not_run, failed, verified), mode (engineering, diagnostic_only or null), content_fingerprint (lowercase 64 hex SHA-256 or null), manifest_digest (lowercase 64 hex SHA-256 or null) |
| destination | object: state (unchanged, activated, restored, recovery_required, unknown), active_generation_verified (boolean or null); no destructive recovery implied by unknown |
| publication | object: policy (supported policy or null), require_clean (boolean or null), gate_requested (boolean), eligible (boolean), reasons (sorted unique reason code strings) |
| diagnostics | object: engineering (M2 selected diagnostic array or null), portal (array of structured portal/build diagnostics) |

Nested objects have exactly the specified fields. Validation.summary retains the released M2 shape. The build-specific validation.restitution wrapper contains exactly diagnostic_counts (released detected/exported/omitted object) and diagnostics_complete (released boolean), or null when unavailable; it is not itself a released M2 root object. No graph or raw private policy ledger is embedded in the build result. Engineering selected diagnostics preserve M2 ordering, severity/outcome and detail semantics. Operational result paths, if shown in text, shall not be copied to generated projections; no raw secrets or untrusted executable content. Portal diagnostic records have code, severity (error/warning/info), stage, message (standard inert text) and optional logical source/path (null when unavailable); they are never added to M2 counts. Detailed resource omission codes belong to lot 3. Fingerprint and manifest digest encoding and validation belong to lot 5; these two identities shall be separate, noncircular and verifiable against actual output. Verified generation means staging was complete and verified; successful activation additionally requires destination.state=activated and active_generation_verified=true. If staging failed mode and fingerprints are null; if staging verified but activation failed retain staged facts without claiming active identity. No successful result without all required identities.

## BLD-04 — Stages and reasons

Fixed stage keys: configuration, portal_options, engineering_configuration, destination_authorization, evaluation, restitution, resources, staging, activation, eligibility. Each value is not_run, completed, rejected, failed. Completed means the stage's contract finished normally, not necessarily engineering success: normal invalid evaluation and normal diagnostic-only qualification can be completed. Configuration/destination/portal option rejection uses rejected; operational error uses failed. Recovery is part of activation or destination authorization for prior interruption. Eligibility completed can yield false. No transport-completed flag can be asserted by a document before its own delivery; process exit and document validity are jointly required.

Publication reason codes (sorted lexically): NO_VERIFIED_ACTIVATION, BUILD_FAILURE, POLICY_NOT_ESTABLISHED, VALIDATION_NOT_SUCCESS, INTEGRITY_NOT_VALID, MODE_NOT_ALLOWED, CLEAN_REQUIRED_DIRTY, CLEAN_REQUIRED_UNKNOWN. Independently add BUILD_FAILURE for every failure status; add NO_VERIFIED_ACTIVATION unless the current new active generation is verified (a cleanup failure may leave it verified even with recovery_required destination state); add POLICY_NOT_ESTABLISHED if settings unavailable. Evaluate policy and cleanliness only when settings and verified new activation exist; add applicable failing policy reason (validated requires exit0, integrity_valid requires complete valid engineering mode, diagnostic_allowed either mode), and independent cleanliness reason. Eligible iff no reasons and status is not failure. Gate rejection is not BUILD_FAILURE. A recoverable result-construction failure recomputes reasons with BUILD_FAILURE and returns failure/2; if delivery cannot complete there is no trustworthy deployable decision regardless of retained bytes. CI rejects all failure statuses even if a forged envelope claims eligibility.

Minimum build-specific portal diagnostic codes: PORTAL_CONFIG_INVALID, OUTPUT_DESTINATION_REJECTED, OUTPUT_RECOVERY_REQUIRED, RESOURCE_COLLECTION_FAILED, PORTAL_INPUT_INVALID, GENERATION_FAILED, ACTIVATION_FAILED, BUILD_RESULT_FAILED, INTERNAL_BUILD_FAILURE. No new engineering rule codes. An ordinary gate rejection is represented by status/reasons, not an operational failure diagnostic. Pre-activation failure preserves previous active content (except explicit recovery of earlier interrupted operation); post-activation failure reports actual established destination state. Never claim restored without verification. Unresolved recovery reports recovery_required or unknown, preserves recoverable data. Exact filesystem contract in lot 5.

## BLD-05 — Transport and CI consumption

For recoverable failure before bytes committed, make at most one bounded recovery-envelope attempt retaining established facts and adding standardized failure diagnostics; do not rerun evaluation or activate again. If recovery cannot preserve required reliable facts, emit no contradictory envelope. Once any normal output bytes are committed do not append another document. Catastrophic exhaustion, termination or unavailable transport may prevent valid JSON or exit delivery. CI checks process exit, schema and semantic consistency, status/eligibility and actual verified payload identity. Missing, truncated, malformed, contradictory or unverified result blocks automated publication. Exit 0 alone is insufficient. Neither prior output nor stale CI artifact may be substituted for the current verified output. Publication requires separate explicit authorization per D40/D43.

## Independent acceptance criteria (unexecuted)

| ID | Fixture / action | Expected oracle | Trace |
| --- | --- | --- | --- |
| BLD-A01 | Run valid fixture, warning-only noncompliant fixture, waived-only fixture and blocking-error fixture | validation exits 0/0/0/1; all engineering, default build exit 0, validated gate 0/0/0/1 with clean provenance; gate failure retains identical output | REQ-080–082, UC-017/021, TST-049–051 |
| BLD-A02 | Structural invalid fixture, unsafe discovery, configuration rejected | first two diagnostic_only if safe settings, graph absent; default build 0, validated/integrity_valid gate 1, diagnostic_allowed gate 0 if clean; common config rejected exit 2 no activation; independently interpretable engineering rejection follows D52 | REQ-080–082, UC-017, TST-049–051 |
| BLD-A03 | Inject operational failure before integrity, after violation, after valid integrity and at restitution | validation exit 2 in each; retain applicable integrity and completeness as BLD-02; build exit 2, no newly activated portal | REQ-080/082/083, UC-017, TST-049/051/052 |
| BLD-A04 | Cross all three policies with engineering success/error, diagnostic_only (including D52 normal engineering configuration rejection), no activation, and clean/dirty/unknown | exact BLD-02 truth table AND cleanliness; dirty and unknown fail required clean; D52 unknown cleanliness with diagnostic_allowed and required-clean gate returns gate_rejected/1 after verified activation; same build without required clean may qualify; no activation always false; reasons match BLD-04 | REQ-081/082, UC-021, TST-050/051 |
| BLD-A05 | Reject destination, fail staging, inject activation failure with verified restoration and unresolved recovery | exit 2; validation not_run for pre-evaluation destination rejection unless engineering rejection already established; destination respectively unchanged/unchanged/restored/recovery_required or unknown; no eligible new portal | REQ-082/090, UC-017, TST-051/059 |
| BLD-A06 | Fail transport after verified activation, including after first byte | exit 2 if possible; no second JSON, no automatic removal of new verified portal; CI rejects invalid/missing transport | REQ-082/095, UC-017/021, TST-051/064 |
| BLD-A07 | Invalid option/repeated flag/help and text/json parity | usage exit 2 stderr empty stdout, help 0 no project reads; parsed text/json same outcome; exactly one JSON document | REQ-082, UC-017, TST-051 |
| BLD-A08 | Tamper valid build result status, exit, digest, extra keys or payload after generation | consumer rejects each inconsistency; no deployment or stale fallback | REQ-095/096, UC-021/025, TST-064/065 |

Schema and independent fixture examples shall be reviewed before implementation authorization. No code or test execution is claimed.
