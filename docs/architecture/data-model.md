# Proposed engineering artifact model

M1 accepts exact input versions `config_version: "0.1"` and `schema_version: "0.1"`. Use the bundled schemas and explicit format validation for `date-time` and `uri`. Format checks establish syntax only. A validation run never opens an evidence reference. Artifact, configuration, report and product version numbers have independent meanings. Input support extends to explicitly listed versions.

## Strict input profile

Decode UTF-8 strictly without a BOM. Normalize CRLF and bare CR to LF before parsing and preserve other text. A YAML input contains exactly one document. Allow mappings and sequences and use string-only mapping keys, rejecting duplicate decoded keys at every depth. A key named `<<` is reserved and rejected. Reject anchors, aliases, merge keys and explicit tags, including custom tags. Scalars support quoted and block strings. For plain scalars, the exact JSON lexical forms for lowercase booleans, `null` and numbers yield the corresponding JSON values. Other plain scalar spellings are strings, except non-finite YAML spellings such as `.inf` and `.nan` (with optional sign and any case), which are errors. An implicit empty scalar is invalid. Allow integers with at most 1,000 digits, excluding a leading minus sign. Parse fractional or exponent forms to finite binary64 values using the standard Python conversion. Reject a result that is not finite. Apply the [trusted input limits](m1-local-input.md#trusted-limits) before or during parsing.

YAML files contain an envelope with `schema_version` and a nonempty `artifacts` list. A Markdown file starts on its first line with exactly `---` and ends its front matter at the next line exactly equal to `---`. The YAML envelope inside has exactly one record and omits the `body` field. The text after the closing delimiter's newline becomes the normalized record's `body`, including any trailing LF. Use an empty string when there is no body. A YAML record may carry Markdown text directly in `body`. The two formats normalize to the same [artifact schema](../../schemas/artifacts-0.1.schema.json).

After parsing, validate the envelope and dispatch on the exact artifact schema version before evaluating records. A well-formed version string outside the supported list yields an unsupported-version diagnostic. Within a recognized envelope, validate records individually so a malformed sibling does not suppress diagnostics for the rest. The structural schema checks shape and type-specific metadata. M1 validates the [versioned relationship rules](traceability.md) separately, including edge cardinality. The normalized model is independent of the loader; future adapters may supply the same records without creating intermediary YAML or Markdown.

## Common fields

| Field | Meaning |
| --- | --- |
| `id`, `type`, `title`, `status` | Stable project-wide identity, semantic type, short readable label and lifecycle state. |
| `description`, `body` | Required summary and optional detail in Markdown. |
| `tags` | Optional reusable labels. |
| `relationships` | Optional outgoing typed links with `type` and `target`. |
| `milestone` | Optional planning assignment for requirements and test cases. |

| Artifact type | ID code | Additional fields |
| --- | --- | --- |
| `actor` | ACT | Common fields. |
| `use_case` | UC | Links to participating actors. |
| `requirement` | REQ | Optional milestone. Links to behavioral intent, allocation and decomposition. |
| `component` | CMP | Common fields. |
| `interface` | IFC | Links to connected components. Protocol and direction belong in the interface description or body. |
| `test_case` | TST | Method, level, ordered steps and expected outcomes. Optional milestone. |
| `test_execution` | EXE | Outcome, date-time, tested configuration, test-definition commit, evidence reference and exactly one `executes` relationship. |
| `risk` | RSK | Severity. Mitigating requirements can link to the risk. |
| `decision` | ADR | Decision disposition. Markdown is recommended for rationale. |
| `release` | REL | Kind and source revision policies. A released baseline also declares a product version and full Git commits. |

The JSON Schemas specify the draft structural contracts. M1 semantic checks cover identifier namespaces, duplicate IDs, relationships and path safety. Release source membership and Semantic Versioning checks for released product versions belong to M8 release processing. Test execution assessment also uses context beyond the schema, including the selected baseline and evidence provenance.

## Configuration and provenance

The [configuration schema](../../schemas/config-0.1.schema.json) describes a project and one or more source entries. The [M1 local input contract](m1-local-input.md) narrows that shape to one authorized source and specifies include patterns, path rules, Git provenance and limits. [ApiScale](../../examples/apiscale/) remains an illustrative multi-source configuration for M5/M6.

The development baseline uses checkout state. Future release processing will require explicit full commits for every configured source and clean checkouts matching them. A release manifest may be committed after the source revisions it pins. This allows a repository to describe an earlier revision of itself without a self-referential commit. Record the manifest's own source separately from the input revisions when building that baseline.

Each test execution records a software configuration as source-key and commit pairs, an optional hardware identity and revisions, the Git commit of the test definition in its owning source, and an evidence URI reference. A use of `file:` refers to an evidence file relative to the evidence record's source root. An application must apply path confinement before opening local evidence. Automated adapters may retain input reports as local or externally retained evidence. Evidence availability and trust remain verification policy decisions.
