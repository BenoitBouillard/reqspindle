# Independent reduced M3 implementation review

**M3_IMPLEMENTATION_CORRECTIONS_REQUIRED**

The decomposition view presents a stale population after branch collapse and sends the user to a catalogue selection containing a hidden artifact. The data in the portal matches the evaluator. The correction belongs in the hierarchy presentation and its navigation.

I reviewed implementation `1a37d56828c7460176dcc8d003bbceec9e9a5b55` (tree `bf68a7cb5e9749cc88bd752ce9a2327c0ecd10f4`) and verification `9fb53d54dda65a7064b548962a969e8242a8ce79`. The latter adds only the implementation verification record. The governing baseline is `b7a04ff74b57f87fcefb24d9b0a18a335590b8cb`, integrating the owner-approved reduced specification and plan. I audited the 23 approved cases and verified all 66 typed links against the 66 approved M3 requirements. [Owner approval](m3-reduced-approval.md) · [Contract](../architecture/m3-portal.md) · [Plan](../planning/m3-implementation-plan.md) · [Acceptance catalogue](../../tests/acceptance/m3.yaml) · [Trace audit](m3-implementation-independent-evidence/trace.txt) · [Implementation verification](../verification/m3/reduced-implementation.md)

## Blocking finding

**B1. Decomposition collapse leaves the status, edge list and catalogue jump out of sync.** On the execution-bearing fixture, open Decomposition with root `ALL-REQ-001`, incoming direction and depth 2. Initially the tree shows four unique artifacts and both occurrences of `ALL-REQ-004`. Collapse `ALL-REQ-002` and the alternate occurrence remains. Collapse `ALL-REQ-003` and the tree has three unique IDs and two visible parent-child links. The status continues to report four artifacts and four edges, the edge list still includes both collapsed edges, and “Open the visible related artifacts in the catalogue” still includes `ALL-REQ-004`. The implementation draws the hierarchy using occurrence state, but composes the count and navigation from the traversal before collapse. This fails the exact reachable population in RSP-TST-043 and the hierarchy's exact visible selection. Derive the hierarchy's count and catalogue selection from the displayed occurrences and make the scope of the accompanying edge list explicit. Recheck the diamond with either branch open, both collapsed, and both expanded again. [Browser observations](m3-implementation-independent-evidence/hierarchy.json) · [Probe](m3-implementation-independent-evidence/browser-probe.mjs) · [Graph view](../../frontend/src/app.ts)

## Nonblocking findings

- **N1. The installed configuration schema still describes excluded options.** The bundled 0.3 portal subschema accepts `presentation.theme` and `resources.include`, while the build resolver correctly returns `PORTAL_CONFIG_INVALID` for both. The active runtime controls are confined to the reduced scope. Align the shipped schema with the resolver so schema-valid configuration predicts what the installed CLI accepts. Historical plan schemas can remain for reference. [Observed validation](m3-implementation-independent-evidence/schema-contract.txt) · [Shipped schema](../../schemas/project-config-0.3.schema.json) · [Resolver](../../src/reqspindle/portal/options.py)
- **N2. Historical fixture determinism remains sensitive to Git auto-maintenance.** The candidate test passed 15 isolated runs. Six of 12 runs passed in an initial four-worker batch. One failure directly captured `shutil.copytree` racing with removal of `.git/objects/maintenance.lock`; the other failures were clean report byte assertions without captured report payloads. An additional uncontrolled batch passed 8/8. With fixture auto-maintenance disabled, the four-worker check passed 12/12. Released M1 also failed its clean-report equality assertion on an uncontrolled full run and passed 79 tests with one platform skip in the controlled run. The observed Git race is reproducible and predates M3; it does not explain every mismatch with certainty. Disable background maintenance for deterministic fixtures and retain the differing reports if a subsequent run fails. Candidate `validate`, `policies` and `rules` matched released M2 byte for byte on the approved baseline. [Regression observations](m3-implementation-independent-evidence/regressions.txt) · [M2 comparisons](m3-implementation-independent-evidence/compat.log)
- **N3. Earlier Safari failure has no confirmed root cause.** The latest attempt for `86d425746020870513c3bd0ec722966f4ff9dc12` succeeded. The candidate's Safari job checked out the exact requested SHA and logged Safari 27.2, a focused skip link and successful script-blocked detail consultation. The later harness adds a narrow window, skip-link activation and a script-blocked consultation assertion; those changes do not diagnose the earlier failure. The first-attempt failure details were unavailable through the latest-attempt jobs endpoint. I reviewed hosted Safari evidence and ran Chromium locally. [Hosted job observations](m3-implementation-independent-evidence/hosted-jobs.json)

## Acceptance evidence by case

“Reviewed” below indicates inspection of the named candidate evidence and implementation or test. “Reran” covers the installed-wheel suite and named targeted checks. It does not imply a fresh execution of every historical platform or workload.

| RSP-TST | Independent disposition |
| --- | --- |
| 034 | Reran installed builds and inspected the runtime entry points. Both portals are read-only with no personal storage, feedback, assessment or media collection path. |
| 036 | Reran Chromium root and nested navigation with scripts on and off and the installed mixed/minimal catalogue tests. |
| 037 | Reran the policy/cleanliness and result tests. Fixture and self-hosted dashboard summaries matched public validation. Reviewed the five candidate dashboard scenarios. |
| 038 | Independently compared the published graph with validation on both engineering projects. Reran catalogue filters, ordering and reset on the execution fixture. |
| 039 | Reran the browser acceptance workflow for full-width input, case folding, authored fields and facets. Reviewed the candidate's capped search evidence. |
| 040 | Reran move/rename and static detail tests. Compared complete records with the same project evaluated by the public CLI. |
| 042 | Reran direction, exact endpoint, type, sort and catalogue jump on artifact detail. The separate hierarchy jump defect is B1. |
| 043 | **Failed in part.** The alternate diamond occurrence survives one collapse, but collapse of both branches leaves stale visible-scope information and navigation. Reran graph algorithm bound tests. |
| 045 | Compared all 1,000 clipped records to released M2. Reran diagnostic dimensions and selected export in Chromium. |
| 046 | Reran browser waiver usage/links and compared rules settings, waivers and aggregates with validation. Reviewed unknown usage and hygiene evidence. |
| 048 | Reran committed provenance and path tests. Source lists and full HEAD match public validation for both projects. |
| 049 | Reran invalid settings/configuration and generation-failure cases. Clipped input produced diagnostic-only output with a valid configuration. |
| 050 | Reran eligibility, policy and failed-delivery cases. The clipped gate returned 1 and preserved verified output. Both engineering builds returned 0 with eligible verified output. |
| 052 | Reran the instrumented evaluator/renderer invocation and immutable handoff tests. Compared published records and provenance to public validation. |
| 053 | Reran root/nested Chromium with JS enabled and disabled. Reviewed the candidate's offline installation without Node/npm and hosted Safari evidence. |
| 056 | Independently reproduced exact released-M2 baseline outputs and reran applicable portal config/precedence tests. Bundled schema mismatch is N1. |
| 057 | Reran rendering and digest-bound loader tests and monitored Chromium page requests. The Markdown renderer escapes HTML, permits controlled markup and links, and the build emits inert media placeholders. |
| 059 | Reran destination, partial-write and concurrent-writer cases. Inspected no-follow handle-relative directories, overlap checks, locking, exclusive creation and final inventory verification. |
| 060 | Reran Chromium at 390 and 1,120 pixels, keyboard focus and textual alternatives, and frontend bound tests. Reviewed the candidate's real Safari and partial search evidence. B1 affects hierarchy feedback. |
| 062 | Compared two complete fixture trees and result JSON byte for byte. The independent ReqSpindle manifest digest also matches the candidate evidence. |
| 064 | Confirmed the candidate hosted read-only rehearsal succeeded. Reviewed the workflow's read-only token, process exit/eligibility and verified inventory checks. |
| 067 | Verified identities, active traceability, candidate jobs and review records. Human acceptance is pending. |
| 120 | Built and served both projects from the installed candidate wheel. The execution fixture preserved the exact execution record and its `executes` relationship. |

## Independent run and measurements

The independent wheel was built from the implementation archive and installed in a temporary environment. Its build hash was `a78aa2dd998ddff6c4dbf110f416f349fc5554821e74c0fd4e05a51d4306041e`. Linux x86-64, CPython 3.12.14, Git 2.56.1, Chromium 156.0.8078.79, Node 24.22.3 and npm 11.19.1. The installed suite passed 1,055 tests with one Windows junction skip. The six frontend tests and type checking passed, and the esbuild bundle reproduced the tracked bytes. Initial sandboxed invocations lacked loopback sockets; the full suites and browser tests used loopback-enabled runs. Hosted candidate job metadata confirms Linux/macOS/Windows installed-wheel checks, pinned Chromium, read-only hosting and Safari succeeded. [Installed suite](m3-implementation-independent-evidence/suite-loopback.log) · [Frontend suite](m3-implementation-independent-evidence/frontend-loopback.log) · [Hosted jobs](m3-implementation-independent-evidence/hosted-jobs.json)

| Project | Build wall time | Output |
| --- | --- | --- |
| ReqSpindle at the implementation SHA | 50.506 s | 390 files, 4,614,542 bytes. 339 artifacts. |
| Execution-bearing fixture | 3.538 s and 2.526 s | 41 files, 379,996 bytes. 13 artifacts across ten types. |
| Clipped diagnostic fixture | 134.375 s | Exit 1 for the requested gate. Verified diagnostic-only output retained, with 1,000 exported of 1,004 detected. |

The custom 390-pixel Chromium sample on ReqSpindle took 629 ms from catalogue navigation through search entry and 333 ms from graph navigation through selecting the root. Those measurements include page loading and are single observations. The execution-fixture smoke flows took 0.603–1.965 s across the root/nested and JS on/off combinations. Local browser evidence showed zero external requests. The clipped build was substantially slower than the engineering fixture, consistent with the earlier recorded clipped run. The reduced plan sets no latency threshold. [Fidelity and inventory](m3-implementation-independent-evidence/fidelity.txt) · [Self-hosted browser sample](m3-implementation-independent-evidence/self-browser.json) · [Fixture browser](m3-implementation-independent-evidence/chromium.log) · [ReqSpindle browser matrix](m3-implementation-independent-evidence/chromium-self.log) · [Clipped browser matrix](m3-implementation-independent-evidence/chromium-clipped.log) · [Clipped evidence](m3-implementation-independent-evidence/clipped.txt)

The review used targeted Linux re-execution and hosted platform evidence. Native Safari and Windows were not rerun independently, and the full synthetic search-cap experiment was reviewed using the candidate evidence. The archive contains review records and small evidence files only. It does not record human acceptance or release/publication authorization.
