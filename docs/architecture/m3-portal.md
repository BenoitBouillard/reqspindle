# M3 — Engineering Portal (approved reduced specification)

See the [owner's scope reduction](../planning/m3-scope-reduction.md), [requirements](../requirements/m3.yaml) and [acceptance catalogue](../../tests/acceptance/m3.yaml). This contract replaces the original detailed M3 architecture contracts for the revised milestone. M1/M2 public behavior and limits remain unchanged.

## Build and configuration

Use one existing evaluation and restitution run. The generator receives an immutable, detached view of the same authoritative graph (when available), selected diagnostics and exact fields, rule/policy definitions and effective settings, aggregate outcomes, waiver usage and provenance. No second evaluation, independent collection, raw repository copy or browser-side evaluation.

`reqspindle build` supports a project and output destination, optional versioned portal configuration, defaults and CLI overrides without writes. Config 0.1/0.2 remains accepted. Invalid common, engineering or applicable portal configuration prevents generation; reject invalid portal options before engineering resolution. Complete integrity-valid graphs produce full portals even when policy errors block validation. Normal invalid data with valid configuration may produce diagnostic-only portals with authoritative available facts, never partial graph. Operational failures are not successful builds.

Use a new or empty destination only. Reject occupied, unsafe or source-overlapping paths, Git metadata and unsafe symlinks. Use ordinary exclusive creation or equivalent to prevent overlapping writers. Never overwrite/delete unrelated files; incomplete output may remain on failure and must not qualify as complete. No managed replacement, journal or recovery protocol. If inside the project, output must not enter configured source collection.

Expose independent validation, generation and publication eligibility in text/JSON results. Exit 0 means successful generation without a failed requested gate; 1 means explicit publication gate rejected after successful generation; 2 means invocation/configuration/operational/generation/transport failure. Preserve local successful output after gate rejection. Default publication policy validated plus known clean; integrity_valid and diagnostic_allowed remain available, with configurable clean requirement. Unknown cleanliness cannot satisfy required clean. Failed or incomplete result delivery cannot authorize deployment. Exact field names and configuration options are defined in the revised implementation plan, reusing existing compatible work where practical.

## Presentation

Generate addressable relative HTML pages, CSS and locally bundled TypeScript using Python. JavaScript is required for consultation. Core engineering content, direct edges, provenance and available diagnostics must be accessible with JavaScript enabled; no no-script fallback is required. No backend, runtime Node/npm, CDN, telemetry, personal storage or remote retrieval. Serve unchanged output at root or nested HTTP(S) paths. Route by canonical artifact ID; preserve route across title, content and source moves.

Show independent integrity, compliance, blocking validation, evaluation and diagnostic completeness, plus descriptive counts. All ten types and authored fields are consultable, with type-specific catalogues, normalized copy and direct incoming/outgoing edge navigation. Use deterministic full-text search over IDs, titles, descriptions, Markdown, tags and applicable text metadata; positive filters use OR within a facet, AND across facets and search terms. Reset restores the unfiltered set. Show absent, unavailable and inapplicable facts distinctly; no inferred negatives, semantic query language or personal persistence. URL sharing is optional.

M3.6 supersession: the statements above excluding personal storage and personal persistence no longer apply to the presentation preferences permitted by [RSP-REQ-355](../requirements/m3-6.yaml). Every other exclusion remains.

Graphs explore exact directed authored edges, with roots, direction/type/depth controls, expansion/collapse, recentering, canonical navigation and explicit bounds. Decomposition uses derives_from only, unique identity counts and independent hierarchy occurrences. Shared canonical nodes remain reachable through other enabled branches. Textual alternatives are required; no inferred impact, coverage or satisfaction.

Show every selected M2 diagnostic with every released field, clipping/completeness, artifactless records, search/filter/group/sort and selected export. Keep installed rule/policy catalogue, exact available outcomes and waiver used/unused/unknown independent of diagnostic absence. Provenance exposes source key, full HEAD, cleanliness, logical paths/locations and optional explicitly configured committed links, with dirty checkout caveat. No incidental host data, discovered remotes or credentials.

## Safety and quality

Escape untrusted content in all sinks; controlled Markdown, safe links, no arbitrary executable HTML, scripts, styles or active embeds. Render image references as inert text or placeholders, with the authorized I4 local raster exception described in the [M3.1 portal design](../planning/m3-1-portal-ux.md). Preserve authored values in normalized inspection, even when they resemble operational secrets or paths; exclude incidental technical data. Disclosure responsibility remains with the project owner. No personal data in generated engineering output.

Repeat generation with identical inputs and fixed toolchain/environment produces identical paths and bytes. Use practical resource and interaction bounds, visible omission states and controlled failure; no added engineering validity ceilings. Keep basic keyboard access, semantic markup, visible focus, contrasts, readable responsive layouts and non-color-only status, subject only to the explicit user-choice exception in RSP-REQ-091 (M3.6 F-04). Use the selected environment and Chrome under the verification execution policy. Measure real representative workloads; no contractual latency thresholds or cross-platform byte-parity campaign.

## Distribution and verification

Distribute local assets in the Python wheel. Document ordinary local HTTP serving and a simple provider-neutral CI contract with GitHub Actions/Pages examples. Verify ReqSpindle and an independent execution-bearing fixture, historical M1/M2 regressions, safety and core workflows. Preserve review output separately; official publication remains a separate explicit decision for an accepted release. Never publish from failed or untrusted workflows.

The [active acceptance cases](../../tests/acceptance/m3.yaml) define the grouped checks. Record actual candidate revision, package, environment and outcomes; no inference from skipped or unexecuted tests. One combined baseline/plan review precedes renewed authorization; independent implementation review and human acceptance precede release.
