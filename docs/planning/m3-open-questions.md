# M3 open technical questions

Human functional decisions D01–D51 approved in discussion on 2026-12-10; formal specification remains draft. See [decision register](m3-decisions.md) and [review resolution tracker](../reviews/m3-specification-resolution.md). The following are remaining contract-definition and technical choices, not a reopening of approved functional orientations.

- Build CLI syntax, logical result schema/state matrix, reason codes and configuration 0.3 command-specific validation are proposed in [build](../architecture/m3-build.md) and [configuration](../architecture/m3-configuration.md). Remaining: independently review and derive machine-readable schemas and fixtures, reconcile rendering/resource options in lot 3 and activation/fingerprint semantics in lot 5.
- Stable project ID format/location proposed as portal.project_id (canonical UUID v4); complete browser origin trust and workspace behavior in lot 7 (D41).
- Single-run authoritative handoff and independent status/completeness specified in lots 1–2; complete safe projection details in lot 3 and trace acceptance criteria in lot 9.
- Output ownership, inventory, overlap-aware locking, recovery algorithms, default output and exclusion checks on supported OSs (D44).
- Portable canonical artifact routes for long IDs, canonical serialization, hash domains, manifest/generation identity, cache compatibility and asset reproducibility (D46, SR-010, SR-015).
- Markdown profile, permitted formats, safe SVG treatment if supported, sanitizer, CSP, authorized local resources, path resolution and bounds (D45).
- Exact static consultation section and pagination contract, hosting/browser assumptions and late resource compatibility checks (D46).
- Search tokenization, Unicode normalization, ranking, sorting, URL state, bounded traversal and independent expected results (D47).
- Workspace schemas, identity/revision equivalence, restore/merge, deletion references, response linkage, transaction concurrency and migration (D49–D51).
- Target selectors, comparable diagnostic identities, fingerprint profiles/vectors, comparison precedence and snapshot limits (D50).
- Benchmark environments, numerical budgets, graph/import limits, accessibility criteria and browser/device versions; calibrate, independently review and approve before implementation authorization (D48).
- GitHub Pages permissions, exact release content authorization, package/payload identity and trusted CI workflow (D40, D43); no deployment attempted.
- Requirement atomicity, independent acceptance oracles, component ownership and complete traceability against all 51 decisions; resolve all 25 review findings. Preserve M1/M2 approved obligations and M4–M8 scope.

No implementation authorized; no technical tests, benchmarks or review closure claimed by this record.
