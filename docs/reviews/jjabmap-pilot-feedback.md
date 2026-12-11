# External pilot feedback — JJAB Maps (M2)

**Recorded:** 2026-12-11  
**Status:** Informative feedback for owner review; not a specification, acceptance record or approved roadmap change.  
**Tool baseline:** ReqSpindle v0.2.0 (M1 and M2), tag commit `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3`.

## Purpose and evidence limits

The owner introduced ReqSpindle into an existing, independently developed web application (JJAB Maps, namespace `JJABMAP`) rather than creating a synthetic example or retrofitting ReqSpindle's own repository. The pilot focuses on preparing and consulting offline maps. It tests onboarding, incremental specification recovery, structural validation and AI-assisted engineering review.

This record summarizes the owner-supplied onboarding plan, implementation report, project guidance files and subsequent read-only agent review. The project guidance was inspected during the discussion; the application repository, raw validation reports and test logs were not independently inspected for this record. The observations below are reported outcomes, not independent product verification or formal ReqSpindle acceptance evidence. The precise provenance of the later agent session (including whether it had no previous context) remains to be confirmed by the owner. No application source, local filesystem paths, credentials or logs are reproduced here.

## Experiment chronology

1. **Discovery and planning.** A coding agent was directed to a local checkout of the released ReqSpindle source and an installed CLI. Without a dedicated customer guide or agent skill, it identified the schemas, conventions, canonical relation directions, lifecycle rules, available commands and limits of M2. It proposed a small offline-map pilot rather than documenting the entire existing product.
2. **Authoring and validation.** The agent created a single-source configuration (format 0.2, artifact format 0.1, default M2 policies), a guide and a review note. The collection contained 15 French-language draft artifacts: 1 actor, 2 use cases, 2 components, 5 requirements and 5 test definitions, with 18 typed links. Validation returned exit 0 and zero diagnostics; the JSON report was reported schema-conformant. An isolated negative check with an unresolved relation target returned exit 1 and `RELATION_TARGET_MISSING`. Six pre-existing application modifications were reportedly preserved; no application code or executable tests were modified.
3. **Runtime environment.** The initial pipx installation used Python 3.15.3, outside M2's documented Python 3.11–3.14 range. A separately built v0.2.0 wheel was exercised under Python 3.11.7; the reported pilot output was byte-identical to the 3.15.3 output. A later review used Python 3.11.18. This is not qualification of Python 3.15. The agent also encountered sandbox restrictions on pipx logging and noted that linked Git worktrees are outside the current input contract. These are onboarding friction, not evidence of validator defects.
4. **Project-local guidance.** A short root `AGENTS.md` established discovery of affected requirements, French authoring, draft status, provenance, human approval and separate product tests. The frontend guidance referred to it. An engineering README described the project layout, versioned CLI, exit codes and primary relations. Review identified missing installation instructions and version-pinned contract discovery, temporary pilot-specific wording and the need for explicit rules for untracked functional areas and pre-implementation approval. Generic tool guidance should ultimately be maintained by ReqSpindle, while project-specific governance stays local.
5. **Read-only engineering review.** The subsequent agent reported a clean checkout, discovered the collection, validated the 15 artifacts with zero diagnostics under v0.2.0 and examined actual assertions, source changes and specification gaps. All five requirements remained draft. The reviewer did not rerun product tests. A follow-up maintenance experiment (adding eligible test links, clarifying partial verification and proposing draft refinements) has been requested; its outcome is not yet available.

## Representative verification observations

The reported 71 Vitest tests and 5 Chromium Playwright tests passed on application baseline `5785461`, not necessarily on the later reviewed revision. A later change (`e766187`) adjusted a map source's maximum zoom. The reviewer judged the normative commitment unchanged but identified the need to reconsider the applicability of the earlier tests. The manual end-to-end acceptance case was not executed.

| Pilot example | What the review established or reported | Implication |
| --- | --- | --- |
| REQ-001 / TST-001 | A unit case checks that route geometry, layer selection and requested zoom reach a mocked planner. Other existing planner tests cover zoom limits but are not linked. | A valid `verifies` link is not proof of complete semantic coverage. |
| REQ-002 / TST-002 | A mocked cache test checks reuse of a cached tile. A real-worker test may strengthen the case; two complete successive downloads remain unverified. | Test level, mocks and scope affect what a case can establish. |
| REQ-003 / TST-003 | An injected cached image can be retrieved offline; it was neither downloaded through the application flow nor rendered through its map component. | A component-level success must not be presented as end-to-end verification. |
| REQ-004 / TST-004 | An end-to-end browser test with a simulated worker checks the displayed failure count. The reviewer judged this the only requirement whose stated obligation was fully addressed by a linked case. | Semantic scope is a reviewer judgment, not a validator result or a current-revision pass claim. |
| REQ-005 | A proposed offline-incomplete-map indicator has no allocation or case; its desired signal is unresolved. | A zero-diagnostic draft collection can legitimately contain incomplete proposals. |
| TST-005 | The proposed manual case links download through the user interface to offline map display; no execution is reported. | A defined test is not an executed test, and a linked case is not passing evidence. |

The reviewer also found untracked observable behavior (visible-area download, cache management, confirmation, retention across application updates) and unresolved product decisions (download extent, cache lifetime and refresh, origin restrictions, wording of success, incomplete-map indication). The lesson is to distinguish intended obligations, implementation-derived candidates and design parameters, not to turn every observed code detail into an approved requirement.

## Feedback register

Identifiers here are stable informal feedback references scoped to this record; they are not ReqSpindle artifact IDs. The priorities and milestone destinations are suggestions for owner review. Existing approved requirements and architecture decisions remain unchanged.

| Feedback | Observation / candidate improvement | Proposed destination | Priority |
| --- | --- | --- | --- |
| REX-001 | Agent discovery from existing source and CLI was feasible; repeat with a fresh agent and a minimal task that does not name ReqSpindle. | Onboarding / agent integration | High |
| REX-002 | Short project guidance worked with an engineering README. Provide reusable, versioned agent instructions (potential skill) and an AGENTS template; avoid duplicating tool contracts in consumers. | Onboarding / agent integration | High |
| REX-003 | Documented, implementation-inferred and newly proposed requirements need source provenance; currently recorded in body prose with path/section/revision. Evaluate a structured model without conflating provenance and approval. | Future data-model review | High |
| REX-004 | Executable scenario names and paths are currently prose. Evaluate versioned source references (including manual cases, stable test selectors, and source revision semantics). | M4, requirements 024–027 | High |
| REX-005 | A linked case can cover only part of the obligation. Separate structural link coverage from reviewed semantic sufficiency; consider decomposition or explicit reviewed partial/complete/unknown scope. Do not invent numerical semantic coverage percentages. | M4, requirements 024–027 | High |
| REX-006 | Test definition, execution, result and applicability must remain independent. Proposed manual TST-005 must not count as executed or passed. | M7, requirements 032–036 | High |
| REX-007 | The tested commit differs from the later reviewed commit. Preserve revision, environment and test identity, and define applicability without automatically carrying passing results forward. Retain durable evidence rather than relying on temporary directories. | M7, requirements 032–036 | High |
| REX-008 | An implementation-only change may affect a linked test or its evidence even if the requirement text is unchanged. Explore source-reference-based impact as a candidate extension; existing M8 scope does not promise automatic code-change inference. | M8, requirements 037–040; dependent on source-reference decision | High |
| REX-009 | Existing-product onboarding works best by bounded functional slices, with draft candidates, explicit provenance, separate product tests and human review. Provide a worked example and incremental adoption guide. | Onboarding / guide | High |
| REX-010 | The agent found gaps by comparing help, code and assertions; document how to surface contradictions and decide which observable behaviors merit normative commitments. | Agent guide / authoring guidance | High |
| REX-011 | CLI version was discoverable via `rules --format json`, but no global `--version`; Python runtime compatibility was easy to miss. Consider a version/environment command and explicit supported-runtime installation guidance. | CLI ergonomics / onboarding | High |
| REX-012 | Minimal and all-types examples require separate ordinary Git checkouts; future multi-source example fails under M2 as designed. Mark executable versus illustrative examples and provide reproducible quick-start steps. | Versioned user documentation | High |
| REX-013 | Linked Git worktrees are deliberately unsupported; assess demand, trust boundaries, provenance and temporary projection constraints before proposing support. Document the present limit clearly. | Collection architecture review | Medium |
| REX-014 | Initialization was manual. Consider a safe, non-destructive `init` workflow, templates, pinned installation/update instructions and reusable CI guidance. | Onboarding / CLI proposal | Medium |
| REX-015 | M2 exact waivers may apply again when the same violation reappears; consider expiry/review needs and historical ID non-reuse controls separately from current-collection integrity. | Future governance review / M8 candidate | Low–medium |
| REX-016 | French content was accepted by the validator; the external portal has not yet been exercised in this pilot. Verify Unicode display, search and navigation after M3 publication. | M3 external demonstration, not a change to accepted M3 | Medium |

## Recommended inputs to subsequent work

- **Onboarding and agent integration:** evaluate a cross-cutting work package for versioned installation, first-project and existing-project guides, authoritative contract discovery, agent skill/template and examples. A CLI init/version change requires its own reviewed requirements and scope; neither is authorized by this record.
- **M4:** preserve the existing structural coverage contract. Decide whether and how to represent reviewed scope and reference executable tests; no automatic semantic adequacy claim from link counts, and no implication of passed execution. Include a partial case, several complementary cases and an unexecuted manual case in candidate scenarios.
- **M5–M6:** preserve namespace ownership across repositories. The separate `JJABMAP` namespace is intended to coexist later with the wider platform namespace. This pilot is single-source and is not evidence that cross-repository collection works.
- **M7:** evaluate durable evidence and revision applicability, including a passed test at a previous revision, an unexecuted manual procedure, simulated versus real components and stale results.
- **M8:** consider how approved requirement changes and implementation/test changes can invalidate confidence in a relation; source references and evidence identity must precede any credible automated impact policy.

These inputs complement the [existing roadmap](../planning/roadmap.md) and [engineering conventions](../architecture/conventions.md). They do not replace them.

## Candidate repeatable external checks

| Check | Expected observation | Current evidence |
| --- | --- | --- |
| Discover and review | A fresh agent finds project guidance, the pinned tool and relevant artifacts without an explicit ReqSpindle hint; reports real gaps and makes no changes. | Later read-only review reported; clean-session precondition not independently confirmed. |
| Maintain draft artifacts | Agent adds or refines only eligible links and draft obligations, preserves IDs and unrelated changes, reruns validation, and reports unresolved decisions. | Requested; not yet observed. |
| Human review via M3 | Generate a portal from the same collection and navigate French artifacts, statuses and both relation directions; approval remains a Git governance step. | Not yet observed. |
| Functional change lifecycle | Propose a new obligation, obtain attributable human approval, implement, update test cases, execute checks and retain evidence for the tested revision. | Not yet observed. |
| Coverage and evidence regression | Compare structural coverage with partial/complete/unknown reviewed scope, unexecuted cases and results from different revisions as supported by future milestones. | Proposed for M4/M7/M8; not current capability. |

## Disposition

Record the pilot as encouraging external usability evidence for M2, not formal release or verification acceptance. Keep the feedback register independent of normative artifacts until the owner reviews individual proposals. Do not infer any requirement approval or M3 publication authorization from this record. The owner may choose to repeat the pilot across later milestones and add dated follow-ups as evidence becomes available.
