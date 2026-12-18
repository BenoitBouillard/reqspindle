# Software architecture

One installable Python package coordinates the local, provider-neutral engineering data pipeline. The portability and verification policies below govern current design and execution. Git supplies checkout identity. JSON Schema validates document structure. The normalized collection and typed-edge model are independent of any renderer.

1. The **command interface** reads options and invokes the requested workflow. Validation and generation share a collection pipeline. The interface maps structured outcomes to CLI exit codes.
2. **Source collection** reads project configuration, discovers selected files inside each checkout, and parses YAML or Markdown metadata. It annotates records with source keys and logical paths and the collection with Git provenance.
3. **Artifact validation and graph** checks schema versions, records and relationship semantics. It indexes each unique ID and builds outgoing and incoming adjacency. Consumers operate on validated records and receive diagnostics with locations.
4. **Engineering report generation (CMP-004)** owns the existing M1/M2 machine-readable reports and bounded restitution. M3 uses committed facts from that stage; it does not add a public engineering graph report or render through CMP-004.
5. **Verification assessment (CMP-005)** is a future M7 capability. M4 owns test traceability and coverage. Neither is required or computed by M3.
6. **Baseline resolution (CMP-006)** is a future M8 capability; M5 owns multi-repository collection. M3 uses the single local checkout and its observed provenance.
7. **Static portal generator (CMP-007)** consumes the immutable single-run handoff, creates explicit safe projections, generates static HTML and local assets into a safe new, empty or verified managed portal destination.
8. **Portal client (CMP-008)** provides interactive consultation over compatible generated projections, not evaluation.
9. **Personal workspace (CMP-009)** is deferred beyond reduced M3; no browser-local personal state or exchange in the current portal.
10. **Publication and verification integration (CMP-010)** owns simple reference CI, external publication conditions and acceptance evidence. It does not grant authorization or deploy from the core.

The [component catalogue](components.yaml) gives stable IDs and the [requirement catalogue](../requirements/requirements.yaml) records allocation. M1 uses one in-process collection and can use ordinary Python mappings and adjacency indexes. Keep the normalized model independent of YAML and Markdown loaders so future test adapters can yield equivalent records and remain the sole author of their verification links. Reduced M3 added static generation and interactive read-only portal consultation. M3.2 added command-specific initialization, managed guide operations, advisory ID discovery and support for complete empty collections. The [M3.2 transition](m3-2-transition.md) defines the compatibility boundaries. Authoritative test traceability/coverage belong to M4, multiple repositories to M5, ApiScale application to M6, evidence applicability to M7, suspect links, impact analysis and release reconstruction to M8. None is a prerequisite or implied outcome of M3. No generalized or executable plugin infrastructure is needed. Keep parsing, schema validation and graph semantics independently testable. Use pathlib and invoke Git with an argument list. Keep runtime dependencies lean.

The [reduced M3 portal contract](m3-portal.md) defines the accepted portal architecture and interfaces. The [scope reduction](../planning/m3-scope-reduction.md) supersedes the earlier detailed contracts.

## Historical dependency evaluation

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

## Python portability policy (2026-12-11)

Design for Python 3.11 through 3.14 using portable language features, standard library and portable third-party APIs. Inspect dependency support on the supported runtime platforms, macOS and Linux. This is a design constraint, not a product compatibility guarantee or a multi-platform test obligation. Follow the [verification execution policy](../verification-execution-policy.md).
