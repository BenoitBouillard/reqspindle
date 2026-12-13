# Revised M3 implementation plan — read-only Engineering Portal

**Status** Approved; implementation authorized under the reduced scope. See [renewed approval](../reviews/m3-reduced-approval.md).

## Inputs and boundaries

| Input | Git identity |
| --- | --- |
| Revised specification | `893eac15d9de1cd151ecd72bbd5d7747ccea2831` |
| Revised specification tree | `c5bfab60be5ffd4ac6dcf2ed2216a99030307219` |
| Preserved partial implementation on `work` | `5395acf031689399ab8772d03ecaad1dbd1b9d69` |
| Original approved plan, historical | `96ca23abf2041f3f399cff5704f09b2245487e7e` |

The [scope decision](m3-scope-reduction.md), [reduced portal contract](../architecture/m3-portal.md), 66 active requirements and [23 active acceptance cases](../../tests/acceptance/m3.yaml) govern this plan. The released-M2 [baseline evidence](../verification/m3/reduced-baseline-893eac1/) records the exact input and results. The historical budgets, receipt registry and old work-package definitions remain in Git for review of the earlier scope.

The shipped product is an offline, read-only static engineering portal. Workspace and exchange code, media collection, managed replacement, activation journals, recovery, five-state filters and coverage or execution assessment are outside the revised feature set. Keep their history available in Git. Exclude their runtime paths, assets and controls from the revised product. Preserve released M1/M2 behaviors and limits.

## Public build interface

```text
reqspindle build [--project PATH] [--output-dir PATH] [--format text|json]
                 [--publication-policy validated|integrity_valid|diagnostic_allowed]
                 [--require-clean | --allow-dirty] [--require-publishable]
```

The current directory is the default project, `build/portal` is the project-relative default destination, and text is the default format. Accept an absolute destination or resolve a relative one from the selected project root. Retain the engineering meanings of config `0.1` and `0.2`. Config `0.3` reuses the `0.2` engineering keys and accepts an optional closed `portal` mapping:

| Portal key | Values and defaults |
| --- | --- |
| `output_dir` | Nonempty path, defaults to `build/portal` |
| `publication.policy` | `validated`, `integrity_valid` or `diagnostic_allowed`, defaults to `validated` |
| `publication.require_clean` | Boolean, defaults to `true` |
| `source_links.file_url` | Optional absolute HTTP(S) template requiring `{revision}` and `{path}`, optional `{source}` |
| `source_links.revision_url` | Optional absolute HTTP(S) template requiring `{revision}`, optional `{source}` |

Portal settings only apply to build. Reject unknown keys, invalid present values and malformed templates, including an invalid authored value shadowed by a CLI override. Plan precedence is CLI, config, then default. Reject conflicting or repeated options and report invocation failure at exit 2. Preserve released outputs for supported M1/M2 inputs and keep `rules` independent of project configuration. Portal settings neither rewrite configuration nor alter engineering evaluation.

Parse the common config envelope, validate portal settings, then resolve engineering config. A failure at any of these steps stops generation. Invoke the existing M2 evaluation and restitution once on a valid configuration. Pass an immutable detached handoff with the available graph, same-run provenance, exact selected diagnostics and completeness, installed catalogue, effective settings and available aggregates, and committed waiver usage with unknown distinct from unused. The renderer consumes this handoff only. A complete integrity-valid graph yields an engineering portal even if policy blocks validation. A normal invalid input after valid configuration may yield a diagnostic-only portal with an unavailable graph. Operational failures end the build.

Re-use canonical UTF-8 LF JSON and the bounded single-result transport path. The revised `build_version: "0.1"` object has these keys. Enumerated nullable fields are present with JSON `null` when unavailable.

| Key | Shape |
| --- | --- |
| `build_version`, `tool_version`, `status`, `exit_code` | Format version, installed package version, `success` / `gate_rejected` / `failure`, and matching process exit |
| `validation` | `status` (`not_run`, or exact M2 status), `exit_code`, `integrity`, `policy_compliance`, `evaluation_complete`, `graph_available`, `summary`, `diagnostic_counts`, `diagnostics_complete`, `workspace` (same-run cleanliness, or `unknown`) |
| `generation` | `status` (`not_run`, `failed`, `verified`), `mode` (`engineering` / `diagnostic_only`), `manifest_digest` and `content_fingerprint` (SHA-256 hex) |
| `publication` | Effective `policy`, `require_clean`, `gate_requested`, `eligible`, sorted unique `reasons` |
| `diagnostics` | `engineering` (exact selected M2 records when available) and `portal` (safe records with `code`, `severity`, `message`) |

Text exposes status, eligibility, and relevant diagnostics. Exit 0 means verified generation without a failed requested gate, exit 1 means a requested gate rejected verified output that remains local, and exit 2 means invocation, config, operational, generation or transport failure. Eligibility requires verified generation and the selected policy: successful validation for `validated`, valid integrity for `integrity_valid`, or either verified mode for `diagnostic_allowed`. If cleanliness is required only known clean qualifies. Use `BUILD_FAILURE`, `NO_VERIFIED_GENERATION`, `POLICY_NOT_ESTABLISHED`, `VALIDATION_NOT_SUCCESS`, `INTEGRITY_NOT_VALID`, `MODE_NOT_ALLOWED`, `CLEAN_REQUIRED_DIRTY` and `CLEAN_REQUIRED_UNKNOWN` for their corresponding failures. A partial write or failed result delivery precludes deployment even if verified files remain. The consumer requires one valid JSON result, actual process exit 0, eligibility and matching verified inventory before authority can be considered.

## Output, presentation and bounds

Authorize the destination before any output writes. Walk beneath filesystem handles without following symlinks, reject ambiguous aliases, Git metadata, project root or ancestors, configured or collected source overlap, and occupied directories. Check possible source matches under any in-project destination even when the path is new. Use shared ancestor and exclusive destination or nearest existing parent locks on Linux/macOS, rechecking ancestry and emptiness while locked. Hold exclusion through generation. Create missing components and each generated entry exclusively. An interrupted or failed write may leave files in place. A subsequent build rejects that occupied destination and preserves its contents. Generate volatile lock identity only in filesystem handles. Emit a sorted manifest with relative paths, lengths and SHA-256 and verify the full output through readback; use the manifest as the final completion marker, with the result as a separate success condition.

Reuse the Python Jinja2 templates with escaped fields, allowlisted markdown-it-py rendering, canonical artifact-ID SHA-256 routes, versioned static data, and TypeScript bundled with esbuild. Preserve all ten artifact types and released field values, selected diagnostic records, and exact directed relationships in no-script HTML. Provide relative paths and textual graph alternatives, plus desktop keyboard focus, readable responsive layouts, and independently labeled integrity, compliance and completeness. Render image and active embed references inertly. Validate source-link scheme and authority before and after placeholder substitution, encode UTF-8 path segments separately, and show the dirty-worktree caveat. Use only bundled assets and same-origin local data. Browser behavior reuses authoritative facts and performs presentation only.

Search the canonical ID, title, description, Markdown, tags and applicable authored text metadata, including authored execution fields; exclude edge targets from text search and expose exact edge filters separately. Normalize with NFKC and locale-independent full case folding using a pinned Unicode table; exact normalized IDs rank first, then the best per-term field weights (ID 8, title 4, tags 2, other 1), then canonical ID order. Match all normalized whitespace-separated terms. Use OR within each positive facet and AND across facets and search terms. Reset restores the full catalogue. Absent, unavailable and inapplicable states stay distinct. Selected diagnostic export contains the selected exact records and scope/completeness metadata only.

Retain CPython 3.11–3.14 and the released engineering dependencies. Pin Jinja2 3.1.6 and markdown-it-py 4.0.0 for rendering, and TypeScript 5.9.3 and esbuild 0.27.3 under Node 24.22.3/npm 11.19.1 for build-time tooling. Record locked transitive inputs and notices with the built assets. The installed wheel serves local assets without the build toolchain.

Start with 50 rows per static listing page, graph depth at most 8, and at most 200 shown nodes and 500 shown edges per interactive view. Bound graph traversal to 50,000 edge examinations and browser search to 64 MiB of indexed text per query, with visible partial or unavailable status on limits. Retain complete static consultation and direct edges under these limits. Use bounded chunks for local data, count generated bytes against a 1 GiB output ceiling, and fail generation visibly on overflow. These proposed implementation bounds do not alter engineering validity. Measure data size, build time and query/graph response on ReqSpindle and the independent execution-bearing fixture, with no contractual latency threshold.

## Delivery sequence and acceptance

| Increment | Reuse from `work` | Active cases (RSP-TST-) |
| --- | --- | --- |
| 1. Public build and authoritative handoff | Common configuration, same-run evaluator and waiver tracking, staged result and transport. Remove the invalid-config diagnostic lane and simplify the portal schema and result shape. | 049, 050, 052, 056 |
| 2. Exclusive new output, deterministic static portal | Handle-relative writes, independent manifest/projection checks, canonical routes, source links, safe renderer, static catalogue and detail pages. Preserve prior recovery code in history and replace its runtime entry with exclusive new output. | 034, 036, 037, 038, 040, 048, 057, 059, 062 |
| 3. Read-only browser enhancement | Digest-bound same-origin loader and static data; add deterministic search, positive filters, diagnostics/rule/waiver drill-down, direct-edge navigation and bounded graph/hierarchy views. | 039, 042, 043, 045, 046, 060 |
| 4. Installed distribution, CI and acceptance | Reuse wheel build, hosted smoke jobs and historical fixtures. Bundle local assets, verify offline install and static hosting, then record the complete current evidence. | 053, 064, 067, 120 |

The acceptance catalogue owns the detailed assertions and typed `verifies` edges. All 23 cases start unexecuted for the revised candidate. Run installed-wheel tests on Linux/macOS, representative desktop Chrome/Safari workflows with keyboard and JS-off checks, the historical M1/M2 runs, and a simple unprivileged CI rehearsal. Store separately the exact candidate commit/tree, wheel hash, fixture and environment, observed results and unexecuted cases. Record manual usability, security, dependency and publication-authority checks apart from automated results. Rehearse GitHub Actions/Pages from verified artifacts in a restricted workflow while keeping review artifacts distinct. Official publication now requires an immutable accepted engineering baseline and separate exact-payload authorization under the [revised REQ-096](../reviews/portal-baseline-publication-approval.md). The verification instructions above describe the historical M3 plan.

## Combined review gate

Review the complete reduced specification at the pinned input and this revised plan together. Check the 66 requirement identities and 23 acceptance links, review lifecycle differences against the released-M2 warnings, and challenge the CLI status matrix, output exclusion and concurrency, no-script fidelity, bounded positive search, offline wheel and publication gate. Confirm that proposed limits and evidence are proportionate and that reuse excludes deferred behaviors. Resolve findings in a new review candidate if needed. Record human approval of exact reviewed artifacts and renewed implementation authorization before implementing. Independent implementation review and human acceptance follow execution.
