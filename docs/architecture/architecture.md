# Proposed software architecture

One installable Python package, targeting Python 3.11 or later on Windows, macOS and Linux, coordinates a local, provider-neutral engineering data pipeline. Git supplies checkout identity. JSON Schema validates document structure. The normalized collection and typed-edge model are independent of any renderer.

1. The **command interface** reads options and invokes the requested workflow. Validation and generation share a collection pipeline. The interface maps structured outcomes to CLI exit codes.
2. **Source collection** reads project configuration, discovers selected files inside each checkout, and parses YAML or Markdown metadata. It annotates records with source keys and logical paths and the collection with Git provenance.
3. **Artifact validation and graph** checks schema versions, records and relationship semantics. It indexes each unique ID and builds outgoing and incoming adjacency. Consumers operate on validated records and receive diagnostics with locations.
4. **Report and portal generation** writes stable JSON, prepares dashboard and matrix data, and renders HTML and assets. The browser handles navigation, search and focused exploration. The generated portal uses relative asset links so it can be served under a static host's project path.
5. **Verification assessment** maps execution records to cases, checks configuration and revision applicability, and derives requirement status. It contributes evidence views to the report and portal independently of coverage.
6. **Baseline resolution** checks requested sources and revision policies before collection and passes selected revision metadata to generated outputs. Release manifests and source revisions have independent provenance.

The [component catalogue](components.yaml) gives stable IDs and the [requirement catalogue](../requirements/requirements.yaml) records allocation. M1 uses one in-process collection and can use ordinary Python mappings and adjacency indexes. Keep the normalized model independent of YAML and Markdown loaders so future test adapters can yield equivalent records and remain the sole author of their verification links. Keep source annotations, manual test management, result import, evidence applicability, cross-repository collection, suspect links, release reconstruction and portal generation behind later milestones. No generalized or executable plugin infrastructure is needed. Keep parsing, schema validation and graph semantics independently testable. Use pathlib and invoke Git with an argument list. Keep runtime dependencies lean.

## Initial dependency evaluation

| Candidate | Proposed use and decision criteria |
| --- | --- |
| PyYAML | M1 candidate. Its safe loader handles YAML front matter and bundles. Verify a strict loader implements the documented scalar rules, rejects duplicate keys, tags and merges, and enforces the depth bound before materialization. |
| jsonschema | M1 candidate. Supports Draft 2020-12 and per-version dispatch. Enable the required format checks explicitly, supply implementations for `date-time` and `uri`, and test that both reject malformed values. The base install can omit these checkers. Test error location fidelity. |
| Pydantic | Defer. It may add useful typed models after contracts stabilize. Evaluate the cost of maintaining two validation sources and avoid implicit coercion of artifact fields. |
| NetworkX | Defer until impact-analysis needs are measured. In-memory adjacency indexes cover M1 and simple traversal. |
| Jinja2 and Python-Markdown | M3 candidates. Assess escaping, sanitization, path and link handling, and offline asset support with hostile input fixtures. |
| Pytest | Candidate test runner. Use temporary Git fixtures and process-level tests for path behavior, diagnostics and exit codes. |
| Cytoscape.js, Tabulator, Mermaid, Chart.js | Evaluate for M3 or later. Compare keyboard accessibility, local asset bundling, performance and maintenance. Start with standard HTML and a focused graph. Mermaid can document architecture sketches but authored edges remain the portal's graph source. |

Keep external dependencies subject to license and maintenance review. Escape or sanitize author-supplied content in rendered pages, avoid opening paths outside source roots, and make hosted output usable without external asset downloads. CI packaging and static hosting can be documented without coupling the core to a Git provider or host.

M1 behavior is specified by the [local input and Git contract](m1-local-input.md), the [report contract](m1-report.md) and the [versioned endpoint table](traceability.md). The package bundles all schemas and uses an offline local registry. It leaves project code and data inert during validation.
