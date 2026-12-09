# M1 command and report contract

```text
reqspindle validate [--project PATH] [--format text|json]
```

`PATH` is a directory and defaults to the current working directory. `text` is the default. No command, an unknown subcommand or option, an invalid format, repeated option, extra positional argument or missing option value is a usage error. Usage errors exit 2, write usage to stderr and leave stdout empty. Explicit help exits 0 and prints help to stdout without validation. Text validation prints the status, counts and diagnostics in readable form to stdout. Exit status has the same meaning in both formats.

In JSON mode, after successful parsing of a validation invocation, emit exactly one UTF-8 JSON document on stdout on every completed run. JSON stdout is reserved for that document. No progress, logs, stack traces or raw subprocess errors are emitted. Normal validation diagnostics belong in the report. Report text that names failures uses standard messages without raw input snippets, host paths or command output. Structured user-authored artifact data on success is carried as data. It does not become a location or diagnostic message.

| Exit | Report status | Meaning and examples |
| --- | --- | --- |
| 0 | `success` | Validation finished with zero errors. Warning-only reports also succeed. M1 defines no warning-producing rule. |
| 1 | `invalid` | Invalid project data. Missing, malformed or unsupported root configuration, unsupported artifact version, malformed or structurally invalid records, unsafe selected paths, unsupported source count, invalid edges and limit violations. |
| 2 | `failure` | A parsed invocation could not complete operationally. Project directory unavailable, permission or I/O errors, Git unavailable, unsupported Git layout/root, unresolved HEAD, unsafe Git inspection or an unexpected internal failure. An unreadable existing config is an I/O failure; an absent config in an accessible project is invalid data. |

If any detected operational error precludes completion, return 2 even if invalid data was already detected. Process stages in this order: authorize root, load config, safely inspect Git, discover inputs, parse and validate structurally, index declarations, then validate relationships. A fatal failure stops dependent stages. Treat a malformed envelope or missing/non-string version as invalid structure. Once the version is available as a string, reject an unsupported value before validating the remaining fields. Determine source count and root policy only after the configuration passes structural validation. Map root and artifact I/O failure to `PROJECT_UNAVAILABLE` and `INPUT_UNREADABLE` respectively, after checking whether a path is disallowed by policy. Independent invalid artifact documents may be diagnosed together.

## Report structure

The bundled [report schema](../../schemas/report-0.1.schema.json) specifies all fields. `report_version` is `"0.1"` and is independent of the product and input schema versions. `tool_version` is the installed package version. `project` is the logical project name or null when no valid configuration identity is available. `sources` contains zero or one complete source provenance entry. It stays empty until Git state is available. These keys always occur.

`summary.files` counts artifact files decoded or attempted for decode after a complete discovery and under the byte limits. An oversized file or a file that cannot be read is not counted. `summary.artifacts` counts structurally valid artifact records processed, including duplicate declarations. `summary.errors` and `summary.warnings` count diagnostics actually emitted. Zero means no such items were counted in the completed stages. When a run finishes early, counts are partial and no graph is published. `diagnostics` is an array, empty when there are no diagnostics.

Diagnostics contain `code`, `severity`, `message`, nullable `artifact_id`, nullable `location` and `related_locations` (an array). Locations carry `source` and `path`, each known or null, with at least one known. For an invalid config with no trustworthy key use the fixed `reqspindle.yaml` path and null source. A source-wide issue can omit the path. Usage and source-unavailable issues may have no location. Source paths are logical, never checkout paths. Artifact identity is emitted only when its spelling is canonical. Duplicate IDs produce one diagnostic per ID: the first declaration in logical path and bundle order supplies the primary location and all other declarations supply related locations. Repeated locations are permitted to identify separate declarations in one bundle.

`graph` is null for `invalid` and `failure`. On success, `graph.artifacts` contains normalized records and locations. A record's sorted `relationships` array owns each edge exactly once. `graph.incoming` maps every collected ID to an array of references with the edge owner `source` and zero-based `edge_index` into that owner's normalized relationship array. Isolated artifacts have empty incoming lists. A missing authored `relationships` field has no outgoing edges. Reverse entries contain no second edge type or target. The schema validates shape. Consumers can verify references, normalized record uniqueness, summary counts, and other cross-field invariants using these rules.

## Codes and ordering

| Codes | Meaning |
| --- | --- |
| `CONFIG_MISSING`, `CONFIG_INVALID`, `CONFIG_VERSION_UNSUPPORTED`, `SOURCE_COUNT_UNSUPPORTED` | Missing config, invalid config (including foreign source paths or invalid includes), unrecognized version, or a valid-shaped source list with more than one entry. |
| `PATH_UNSAFE`, `NO_ARTIFACTS` | Unsafe config or artifact selection, or no eligible files. |
| `INPUT_ENCODING_INVALID`, `YAML_INVALID`, `MARKDOWN_INVALID` | Invalid UTF-8, strict YAML profile violation, or Markdown envelope violation. |
| `ARTIFACT_VERSION_UNSUPPORTED`, `ARTIFACT_SCHEMA_INVALID`, `ARTIFACT_TYPE_UNKNOWN`, `ARTIFACT_ID_INVALID`, `NAMESPACE_NOT_ALLOWED` | Artifact version, general structure, type, ID or namespace errors. |
| `DUPLICATE_ID`, `RELATION_TYPE_UNKNOWN`, `RELATION_ENDPOINT_INVALID`, `RELATION_TARGET_MISSING`, `RELATION_TARGET_AMBIGUOUS`, `RELATION_TARGET_INVALID`, `RELATION_SELF_LINK`, `RELATION_DUPLICATE`, `RELATION_CARDINALITY_INVALID` | Collection and relationship errors. |
| `INPUT_FILE_LIMIT`, `INPUT_COUNT_LIMIT`, `INPUT_TOTAL_LIMIT`, `INPUT_DEPTH_LIMIT`, `DIAGNOSTIC_LIMIT` | Trusted limits exceeded. |
| `PROJECT_UNAVAILABLE`, `INPUT_UNREADABLE`, `GIT_UNAVAILABLE`, `GIT_ROOT_INVALID`, `GIT_HEAD_UNRESOLVED`, `GIT_INSPECTION_FAILED`, `INTERNAL_FAILURE` | Operational failures. |

Order locations by source then path and identical locations by declaration order. Sort diagnostics by primary source, path, artifact ID, code, severity, message and the ordered related-location sequence. Sort nulls before strings. Identical diagnostics have identical bytes. Apply the report cap after sorting, with the truncation marker last. Sort artifacts and incoming map keys by artifact ID, outgoing edges by type then target, and incoming references by source ID then numeric index. Sort other arrays only where their semantics call for sorting. Preserve authored procedure order.

Use Unicode code-point ordering and object keys sorted recursively. Encode JSON as UTF-8 without a BOM, using compact separators, literal Unicode except characters requiring JSON escaping, and one trailing LF. Use JSON numbers only, with finite floating-point values serialized by the supported Python standard JSON encoder and integers in decimal. Generated metadata excludes timestamps, host paths and incidental environment values. Authored timestamps remain in normalized artifact data. The [normative examples](../../examples/reports/) use exactly this serialization and illustrate both failure outcomes and successful reverse lookup.

Validators for the report schema resolve its artifact references through the bundled local registry. Schema IDs identify contracts and must never trigger network retrieval.
