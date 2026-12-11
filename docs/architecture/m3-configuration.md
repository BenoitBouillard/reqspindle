> **Historical original M3 contract — not an active requirement for reduced M3.** See the [reduced portal contract](m3-portal.md) and [scope decision](../planning/m3-scope-reduction.md). The following original content is retained for reference.

# M3 configuration contract — normative draft

Implements the specification intent of D23, D41 and D42. This document proposes the exact configuration interface for independent review; it does not authorize implementation or replace the released M2 executable.

## CFG-01 — Version and dispatch

M3 shall accept configuration versions "0.1", "0.2" and "0.3". Artifact schema 0.1, validation report 0.2 and rules/policies reports 0.1 remain unchanged. The historical schemas and executables are not modified. M1 accepts only 0.1; M2 accepts 0.1/0.2. Neither historical executable is required to accept 0.3.

Read the fixed root-relative reqspindle.yaml using the existing M1/M2 confinement, strict UTF-8/YAML profile, 5 MiB file and depth-50 limits. Reject malformed root, duplicate keys, unsafe tags/aliases and missing/non-string version before interpretation. Dispatch a supported string version before remaining shape checks. Unknown version retains CONFIG_VERSION_UNSUPPORTED. Preserve the existing one-source, path ".", namespace, include, Git and input limits. The raw configuration bytes count towards the existing total input limit.

For 0.3 the common root contains exactly the required config_version, project and sources properties plus optional policies, waivers and portal. The engineering projection is the root without portal, with config_version replaced by the string "0.2" solely for validation against the existing 0.2 schema and engineering resolution. The observed input version remains 0.3. All other root fields retain the exact 0.2 definitions and semantics. Unknown root keys are invalid common configuration, not ignored portal settings. For 0.1/0.2 use their original schema/version and reject the portal key. Do not silently downgrade an invalid new configuration.

## CFG-02 — Command-specific validation

| Stage | rules | policies | validate | build |
| --- | --- | --- | --- | --- |
| Invocation parsing | yes | yes | yes | yes |
| Common confined configuration read and dispatch | no | yes | yes | yes |
| Engineering configuration resolution | no | yes | yes | yes |
| Portal semantic validation | no | no | no | yes |
| Git, collection, integrity, policy and restitution | no | no | yes | yes, once if prerequisites permit |
| Resource collection, destination authorization and generation | no | no | no | yes |

The common envelope is trustworthy exactly when the confined read and strict YAML parse succeed within released input limits, the root is a string-keyed mapping with supported version, required root keys project and sources present, no unknown root keys, project is a nonblank string, sources is an array, and portal (0.3 only, if present) is a string-keyed mapping. The engineering values inside sources, policies and waivers are checked separately against the released schema and resolution rules. For legacy configurations the same common-envelope boundary applies with their permitted root keys; portal defaults are independently established. No guessing missing required keys, unsupported versions or invalid common shapes. validate/policies retain released engineering rejection semantics and ignore only portal semantic errors. Build first establishes common envelope, then validates all portal values and overrides, then resolves engineering configuration through the shared M2 adapter. Normal engineering rejection with trustworthy common envelope and independently valid portal settings qualifies for diagnostic-only per D52. No dependent Git, source discovery, policy evaluation or resource reads; project/settings/waivers and source facts remain unavailable exactly as in M2; independently established portal ID remains available. Common rejection prevents generation and produces the corresponding released rejection report facts; operational load failure produces M2 failure facts. Invalid portal options stop before engineering resolution, validation not_run, build exit 2. Rules never reads project configuration.

## CFG-03 — Portal option vocabulary

All mappings below are closed for build; unknown keys, nulls and incorrect scalar types are invalid unless explicitly allowed. No authored executable options, templates, CSS, plugins, credentials or automatic remote discovery. Defaults are applied only for absent keys; explicit false and empty lists retain their meaning.

| Path under portal | Type / allowed values | Built-in default | CLI override |
| --- | --- | --- | --- |
| project_id | canonical lowercase non-nil UUID v4 string, exactly 36 ASCII characters | absent | none |
| output_dir | nonblank host filesystem path, no control characters | build/portal | --output-dir PATH |
| publication.policy | validated, integrity_valid, diagnostic_allowed | validated | --publication-policy VALUE |
| publication.require_clean | boolean | true | --require-clean or --allow-dirty |
| presentation.theme | system, light, dark | system | none |
| presentation.page_size | positive integer from approved supported presentation range | calibrated plan default | none |
| presentation.graph_nodes | positive integer from approved supported presentation range | calibrated plan default | none |
| presentation.graph_edges | positive integer from approved supported presentation range | calibrated plan default | none |
| source_links.file_url | validated explicit URL template | absent | none |
| source_links.revision_url | validated explicit URL template | absent | none |
| resources.include | list of unique source-relative authorized patterns | [] | none |

Nested publication, presentation, source_links and resources mappings are optional. Exact supported numerical ranges and defaults for presentation are a pre-implementation authorization gate under D48; they shall not become engineering validity limits. Lot 3 defines exact source-link placeholders, allowed URI forms and resource pattern/format validation. Lot 5 defines destination authorization and staging, including safe exclusion from Git observation. A syntactically valid output path does not authorize filesystem mutation. A missing default destination that cannot be safely used shall fail explicitly, not cause automatic ignore edits or relocation. Relative configured and CLI output paths resolve against the authorized project root, not the invocation directory; explicit absolute output paths are allowed subject to physical destination checks. The output path is operational and is not published.

Project identity is explicit, never generated on build, inferred from name/path/HEAD or exposed as authentication. Create one UUID v4 once when a project owner adopts persistent workspace association; retain it across clone/rename/relocation, assign a new one to independent forks. Absent identity permits consultation but disables automatic persistent association and structured project-bound exchanges. An explicitly invalid identity is a build configuration error. Origin trust and workspace behavior are specified in the workspace contract. This format is a proposed technical choice for specification review.

## CFG-04 — Precedence and migration

Validate the declared applicable project options and explicit CLI values separately, including options overridden by CLI; invalid values never become valid through replacement. Resolve each individual leaf as CLI > project > built_in. Conflicting clean flags or repeated option are usage errors. Origins are exactly cli, project, built_in; absent optional leaves have null value and built_in origin. Retain the validated effective values and origins in the build result; portal projection excludes operational values and identifies intentional omissions. Personal preferences never alter engineering evaluation, generated bytes, effective project defaults or mandatory status/security indicators.

Migration is an explicit author edit: change the quoted version to "0.3", preserve all engineering fields, add optional portal keys. No rewriting, schema download or implicit migration. Example minimal addition:

    config_version: "0.3"
    project: Example
    sources:
      - key: example
        path: .
        namespaces: [EX]
        include: [docs/requirements/*.yaml]
    portal:
      project_id: "72a1e2a2-42d2-4c12-8d12-0a0a901c021a"
      publication:
        policy: validated
        require_clean: true

The UUID is illustrative only; never reuse it for independent projects. The project configuration of ReqSpindle remains 0.1 during specification correction so released M2 can validate it. Actual migration and schema packaging follow implementation authorization.

## Independent acceptance criteria (unexecuted)

| ID | Input / action | Expected oracle | Trace |
| --- | --- | --- | --- |
| CFG-A01 | Equivalent 0.1/0.2/0.3 minimal valid engineering fixture; no portal | validate/policies exit 0; identical engineering populations, settings, waivers and provenance for equivalent observed inputs; build uses defaults, ID absent | REQ-087/083, UC-017, TST-056 |
| CFG-A02 | M2 wheel reads 0.3; M3 reads 0.4; 0.2 with portal | M2 and M3 validate/policies unknown versions exit 1 CONFIG_VERSION_UNSUPPORTED; 0.2 extra key CONFIG_INVALID; build exit 2 with retained invalid/1 and no new portal | REQ-087, UC-017, TST-056 |
| CFG-A03 | 0.3 portal mapping with publication.policy=bogus and unknown key, engineering otherwise valid | validate/policies exit 0 with unchanged engineering result; build exit 2 PORTAL_CONFIG_INVALID, no evaluation or destination mutation | REQ-087/082, UC-017, TST-056/051 |
| CFG-A04 | portal is a sequence, root unknown key, duplicate nested YAML key, or unsupported version | common configuration rejection; validate/policies exit 1, build exit 2 with retained invalid/1 facts and no activation; rules still succeeds without project access | REQ-087, UC-017, TST-056 |
| CFG-A05 | project policy integrity_valid, CLI diagnostic_allowed; project require_clean=false, CLI --require-clean | effective values diagnostic_allowed/true, both origins cli; unchanged source bytes; omitted options retain documented origins | REQ-081/087, UC-017/021, TST-050/056 |
| CFG-A06 | project policy invalid, override validated; explicit invalid ID; repeat clean flag | first two build exit 2 PORTAL_CONFIG_INVALID without mutation; repeated flag usage exit 2 with empty stdout | REQ-087/082, UC-017, TST-056/051 |
| CFG-A07 | legacy config/no ID, valid explicit ID, renamed project with same ID | legacy consultation works without persistent association; valid ID persists across rename; no inferred ID or config writes | REQ-087/099, UC-017/022, TST-056/068 |
| CFG-A08 | policies in directory without Git and with valid 0.3; rules invoked with --project | policies exit 0 without Git invocation; rules usage exit 2, no project access | REQ-087/097, UC-017/025, TST-056/066 |
| CFG-A09 | config exactly 5 MiB and depth 50 versus each exceeded by one, using valid fixture with controlled filler | exact limits accepted if otherwise valid; exceeding yields existing input rejection; no portal bypass | REQ-087/097, UC-017, TST-056/066 |

Schema implementation and actual test execution remain unauthorized. This field table and semantic rules define the draft 0.3 contract; a machine-readable schema and independently reviewed fixtures shall be derived from it before implementation authorization.
