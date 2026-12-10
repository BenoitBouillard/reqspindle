# M3 portal architecture — draft

Base: v0.2.0. See [decision register](../planning/m3-decisions.md). No runtime change authorized.

## Authority and flow

CLI → existing M1/M2 pipeline → immutable PortalInput → publication projection → staged static files → verification → managed replacement → structured build result. Browser reads projections and stores personal information separately. No partial graph, no client evaluation, no Git writes. Existing report 0.2 and rules/policies 0.1 unchanged. Internal adapters must capture authoritative facts before presentation, without bypassing M2 restitution or recomputing policy.

## Build contract candidate

`reqspindle build [--project PATH] [--output-dir PATH] [--format text|json] [--require-publishable]`. Exact spelling and integration with existing CLI parser require review. Default output candidate build/portal; resolve relative to project root. Proposed exit 0 successful generation, 1 explicit gate rejection, 2 operational failure. Validation result retained separately. Help 0, invalid invocation 2. Do not emit success for incomplete generation. Structured result candidate: schema_version, validation_status, validation_exit_code, evaluation_complete, integrity, compliance, generation_status, portal_mode, publication_policy, require_clean, eligible, blocking_reasons, content_fingerprint, effective_settings, setting_origins. Operational paths/timing only outside publishable tree. No remote deployment.

| Evaluation | Graph | Mode | validated | integrity_valid | diagnostic_allowed |
|---|---|---|---|---|---|
| completed success | available | engineering | yes | yes | yes |
| completed blocking policy | available | engineering | no | yes | yes |
| invalid input, no graph, not operational | unavailable | diagnostic-only | no | no | yes |
| operational failure | unavailable | none | no | no | no |
| generation failure | any | none newly activated | no | no | no |

All yes cells require successful generation and clean state when configured. Unknown cleanliness cannot satisfy clean requirement. Default validated + clean. Eligibility is not disclosure or deployment authorization. Exact invalid/incomplete M2 state mapping must be reviewed against report matrix; no operational result may be converted into a successful diagnostic portal.

## Configuration

Candidate config 0.3 optional portal section, built-ins < project settings < CLI overrides. Legacy 0.1/0.2 accepted with defaults. Portal option errors distinct from engineering evaluation; no modification to existing schema files until plan approval. Candidate fields: presentation defaults, output destination, publication policy and clean requirement, explicit source URL templates, bounded local resources. No executable config or arbitrary templates/styles/plugins. Need resolve how validate/policies accept new config while preserving existing behavior.

## Static layout and identity

Canonical artifact pages derived from exact IDs (candidate artifacts/ID.html), stable section fragments, relative URLs; no server routing. HTML fundamental fields/direct relations/provenance without JS; JS for search, graphs, personal functions. Data partitions and indexes generated from same projections, local assets in wheel, no Node at runtime. Content-addressed assets/data or equivalent generation consistency check; stale/missing resource explicit. HTTP(S) only, loopback local example. Multiple project origins/path relocation supported; origin storage is not security isolation.

## Publication and filesystem

Explicit allowlisted projections, no raw report copy. Preserve authored values and exact semantic results; operational exclusions must be indicated, never silently change facts. All generated files included in safety inspection. No arbitrary remote resources or source discovery. Validate managed destination and ownership inventory, reject unrelated files and protected paths, stage on compatible filesystem, verify completeness then controlled replacement, rollback where possible. No universal atomic directory swap guarantee. Handle symlinks/junctions, collisions, concurrent writers and interrupted recovery; exact mechanism pending ADR feasibility. Fingerprint candidate SHA-256 over canonical sorted relative paths and hashes excluding self-referential manifest; manifest deterministic, full bytes included in comparison. Not an authenticity proof.

## Rendering and presentation

Controlled Markdown with no arbitrary HTML, script, active embeds or unsafe links; output encoding and sanitizer plus CSP. Local resources explicit bounded collection through authorized mechanism; no direct renderer source reads. Full semantic search, bidirectional edges and derives_from DAG only, explicit partial views. No coverage or quality score. English interface, original authored language; responsive and textual alternatives, WCAG 2.2 AA target. Candidate libraries remain unselected. Benchmarks and limits require measured evidence before acceptance.
