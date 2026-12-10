# M3 portal architecture — draft

Base: v0.2.0. See [decision register](../planning/m3-decisions.md). No runtime change authorized.

## Authority and flow

CLI (CMP-001) → confined collection (CMP-002) → existing M1/M2 evaluation (CMP-003) → qualified restitution (CMP-004) → immutable PortalInput → portal projections, staging, verification and activation (CMP-007) → structured build result (CMP-001). CMP-008 reads only compatible projections; CMP-009 owns separate personal information; CMP-010 owns external CI integration. No partial graph, no client evaluation, no Git writes. Existing report 0.2 and rules/policies 0.1 unchanged. The normative draft [normalized input contract](m3-normalized-input.md) defines committed facts, waiver usage and the sanctioned resource handoff.

## Build and configuration contracts

The normative draft [build command and result](m3-build.md) defines invocation, stage outcomes, mode qualification, exit codes, structured result and publication gating. The [configuration contract](m3-configuration.md) defines 0.3 dispatch, command-specific validation, defaults and precedence. The [engineering status contract](m3-status.md) defines independent integrity, compliance, blocking, evaluation, restitution and projection indicators. These documents supersede the earlier candidate build/configuration paragraphs in this draft; released M1/M2 contracts remain unchanged.

## Consultation and generation contracts

The normative draft [consultation contract](m3-consultation.md) defines static exhaustive access, stable digest routes, hosting and interaction semantics. The [rendering contract](m3-rendering.md) defines D40/D45 disclosure precedence, Markdown, URL and authorized resource rules. The [output and publication contract](m3-output-publication.md) defines managed inventory, deterministic generation and trusted publication. The [quality contract](../verification/m3-quality.md) defines quality and resource acceptance gates. These supersede earlier candidate route, manifest and quality paragraphs. English interface; original authored language retained. No JS-only fundamental consultation; no external runtime dependencies, no new assessment. Python generator and bundled modular TypeScript; libraries selected in reviewed implementation plan.
