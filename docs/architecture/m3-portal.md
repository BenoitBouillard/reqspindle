# M3 portal architecture — draft

Base: v0.2.0. See [decision register](../planning/m3-decisions.md). No runtime change authorized.

## Authority and flow

CLI (CMP-001) → confined collection (CMP-002) → existing M1/M2 evaluation (CMP-003) → qualified restitution (CMP-004) → immutable PortalInput → portal projections, staging, verification and activation (CMP-007) → structured build result (CMP-001). CMP-008 reads only compatible projections; CMP-009 owns separate personal information; CMP-010 owns external CI integration. No partial graph, no client evaluation, no Git writes. Existing report 0.2 and rules/policies 0.1 unchanged. The normative draft [normalized input contract](m3-normalized-input.md) defines committed facts, waiver usage and the sanctioned resource handoff.

## Build and configuration contracts

The normative draft [build command and result](m3-build.md) defines invocation, stage outcomes, mode qualification, exit codes, structured result and publication gating. The [configuration contract](m3-configuration.md) defines 0.3 dispatch, command-specific validation, defaults and precedence. The [engineering status contract](m3-status.md) defines independent integrity, compliance, blocking, evaluation, restitution and projection indicators. These documents supersede the earlier candidate build/configuration paragraphs in this draft; released M1/M2 contracts remain unchanged.

## Static layout and identity

Canonical artifact pages derived from exact IDs (candidate artifacts/ID.html), stable section fragments, relative URLs; no server routing. HTML fundamental fields/direct relations/provenance without JS; JS for search, graphs, personal functions. Data partitions and indexes generated from same projections, local assets in wheel, no Node at runtime. Content-addressed assets/data or equivalent generation consistency check; stale/missing resource explicit. HTTP(S) only, loopback local example. Multiple project origins/path relocation supported; origin storage is not security isolation.

## Publication and filesystem

Explicit allowlisted projections, no raw report copy. Preserve authored values and exact semantic results; operational exclusions must be indicated, never silently change facts. All generated files included in safety inspection. No arbitrary remote resources or source discovery. Validate managed destination and ownership inventory, reject unrelated files and protected paths, stage on compatible filesystem, verify completeness then controlled replacement, rollback where possible. No universal atomic directory swap guarantee. Handle symlinks/junctions, collisions, concurrent writers and interrupted recovery; exact mechanism pending ADR feasibility. Fingerprint candidate SHA-256 over canonical sorted relative paths and hashes excluding self-referential manifest; manifest deterministic, full bytes included in comparison. Not an authenticity proof.

## Rendering and presentation

Controlled Markdown with no arbitrary HTML, script, active embeds or unsafe links; output encoding and sanitizer plus CSP. Local resources explicit bounded collection through authorized mechanism; no direct renderer source reads. Full semantic search, bidirectional edges and derives_from DAG only, explicit partial views. No coverage or quality score. English interface, original authored language; responsive and textual alternatives, WCAG 2.2 AA target. Candidate libraries remain unselected. Benchmarks and limits require measured evidence before acceptance.
