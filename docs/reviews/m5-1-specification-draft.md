# M5.1 — Independent specification review packet

## Status and revision binding

Candidate for independent specification review, not an approval or implementation authorization. Review the exact Git commit containing this packet and its artifact files; report its full commit and tree IDs. The input revision before this packet is `c83a71c76a82dae74b78d468f08e59832725cfed`. The milestone starting baseline is `5149830dc4805e049505a82f93b9ae05eaaa914d` (main at branch creation). Use a separate reviewer context, not the drafting assistant.

## Review inputs

- [Roadmap](../planning/roadmap.md) and [owner-approved functional decisions D01–D29 and scope confirmations](../planning/m5-1-decisions.md).
- [Actor](../actors/m5-1.yaml), [use cases](../use-cases/m5-1.yaml), [requirements](../requirements/m5-1.yaml), [acceptance cases](../../tests/acceptance/m5-1.yaml).
- [Engineering conventions](../architecture/conventions.md), [data model](../architecture/data-model.md), [relationship contract](../architecture/traceability.md), [M5 federation contracts](../architecture/m5-federation.md), [AI execution policy](../ai-execution-policy.md).
- Existing M1–M5 schemas, requirements and acceptance definitions as applicable. Preserve their approved semantics and distinguish structural coverage from execution evidence.

## Candidate inventory

1 new draft actor (009), 4 new draft use cases (029–032), 36 new draft requirements (302–337) and 28 new draft acceptance cases (291–318). 25 automated and 3 manual cases. All existing actors, use cases, requirements and test definitions are intended to remain unchanged; verify against the milestone starting baseline. The new requirements are tagged M5.1 rather than using the integer-only milestone field. Component allocations remain open until architecture; evaluate whether that timing is consistent with the approval gate and project policies. No schema, code or generated output changes are proposed.

## Direct proposed verification mapping

| Requirement | Draft acceptance case(s) |
| --- | --- |
| RSP-REQ-302 | RSP-TST-291 |
| RSP-REQ-303 | RSP-TST-292 |
| RSP-REQ-304 | RSP-TST-293 |
| RSP-REQ-305 | RSP-TST-294 |
| RSP-REQ-306 | RSP-TST-295 |
| RSP-REQ-307 | RSP-TST-295, RSP-TST-303 |
| RSP-REQ-308 | RSP-TST-296 |
| RSP-REQ-309 | RSP-TST-297 |
| RSP-REQ-310 | RSP-TST-298 |
| RSP-REQ-311 | RSP-TST-299 |
| RSP-REQ-312 | RSP-TST-299 |
| RSP-REQ-313 | RSP-TST-300 |
| RSP-REQ-314 | RSP-TST-301 |
| RSP-REQ-315 | RSP-TST-302 |
| RSP-REQ-316 | RSP-TST-303 |
| RSP-REQ-317 | RSP-TST-304 |
| RSP-REQ-318 | RSP-TST-305 |
| RSP-REQ-319 | RSP-TST-305 |
| RSP-REQ-320 | RSP-TST-306 |
| RSP-REQ-321 | RSP-TST-307 |
| RSP-REQ-322 | RSP-TST-308 |
| RSP-REQ-323 | RSP-TST-309 |
| RSP-REQ-324 | RSP-TST-310 |
| RSP-REQ-325 | RSP-TST-311 |
| RSP-REQ-326 | RSP-TST-312 |
| RSP-REQ-327 | RSP-TST-311 |
| RSP-REQ-328 | RSP-TST-313 |
| RSP-REQ-329 | RSP-TST-310, RSP-TST-313 |
| RSP-REQ-330 | RSP-TST-307, RSP-TST-314 |
| RSP-REQ-331 | RSP-TST-314 |
| RSP-REQ-332 | RSP-TST-313, RSP-TST-314 |
| RSP-REQ-333 | RSP-TST-313 |
| RSP-REQ-334 | RSP-TST-315 |
| RSP-REQ-335 | RSP-TST-291, RSP-TST-316 |
| RSP-REQ-336 | RSP-TST-317 |
| RSP-REQ-337 | RSP-TST-318 |

The mapping contains 41 authored verifies links across 36 distinct requirements. This is proposed direct definition coverage only; it is not approved M4 coverage and is not execution evidence.

## Mandatory independent review focus

1. Confirm consistency with D01–D29 and subsequent owner-approved scope: provider-neutral local stdio, optional dependency, one authorized project, immutable snapshot queries and explicit refresh, read-only MCP, structured single-repository change sets, user-controlled preview/application and Git.
2. Assess actor/use-case adequacy, requirement necessity, clarity, testability and traceability. Check every verifies link for semantic adequacy, not merely presence. Check regression and security obligations inherited from existing contracts.
3. Identify remaining normative decisions needed for specification approval versus design details that can be resolved later. In particular examine snapshot identity and staleness detection (including configuration, source changes and authorized documentation), query field/filter semantics and response bounds, pagination, unavailable graph facts, authorization of document reads, exact change-set operation and destination semantics, accepted ADR and lifecycle transitions, no-op behavior, and preview identity.
4. Examine the closed-graph prerequisite for preview/application: isolated federated-source contexts are read-only for change sets; complete federations can write one source. Check whether this meets the approved scope and test the interaction of draft downgrade, existing approved links and no-new-blocking-errors policy. Do not waive policies to permit a change.
5. Check full diagnostic identity comparison, severity escalation, incomplete evaluation, concurrency, preflight confinement, recovery and post-write validation. Identify material contract gaps that could permit stale changes, unauthorized reads/writes or silent loss. Do not assume filesystem transactions or automatic rollback across abrupt process termination.
6. Assess actual feasibility of a compatible general-purpose client on supported hosts. ChatGPT Desktop is a priority to investigate, not an established capability on the owner's account and not a provider-specific product dependency. Distinguish specification issues from later implementation evidence; flag any material feasibility blocker.
7. Assess realistic end-to-end and context-transfer acceptance. Require comparable payloads and a fixed task/context, not a fabricated percentage or a new standalone export feature. Preserve independent review and human approval gates.

## Author-side checks and limitations

The author generated all 28 acceptance cases and checked ID sequence and the requirement-to-test mapping programmatically during drafting. No ReqSpindle executable validation, MCP experiment, product acceptance execution or independent review is claimed. Repository readback and comparison should verify the candidate files, and the independent reviewer should obtain or request revision-bound deterministic validation using the released v0.5.0 validator. Compare diagnostic identities and completeness with the starting baseline, not just totals; disclose any limitations. All test cases remain draft and unexecuted.

The detailed wire contracts, query bounds, change-set schemas, destination and lifecycle behavior, preview binding and filesystem recovery specifications are not yet finalized. This packet is the first functional specification review candidate; do not conclude readiness for formal approval if a material behavior remains undecidable. No implementation authorization follows from review.

## Requested reviewer output

Provide a verdict (READY_FOR_SPECIFICATION_APPROVAL or CORRECTIONS_REQUIRED), exact reviewed commit/tree, findings by severity with artifact IDs and file/line evidence, requirements and tests needing change, coverage adequacy, validation/evidence limitations and a clear separation of approval blockers from design/implementation recommendations. Do not edit the reviewed branch or approve artifacts. The owner decides the next gate.

## Round 1 targeted correction

The first independent review of `d8722f1a84009e82f9c1ac14730ce98d29908156` returned CORRECTIONS_REQUIRED. See [correction response](m5-1-round-1-response.md), [MCP functional contract](../architecture/m5-1-mcp.md) and [change-set functional contract](../architecture/m5-1-change-sets.md). The owner explicitly approved D30 = C on 2026-12-14; effective revisions of rejected/superseded decisions are refused. The corrected functional contracts and affected draft requirement/test incorporate that choice. The original review packet is historical; review the finalized candidate revision and targeted delta once revision-bound executable validation evidence is available. Exact design details remain subject to later design review. No independent finding closure or formal specification approval is claimed.

## Deterministic validation evidence

The owner supplied successful revision-bound v0.5.0 validation results for the D30-corrected candidate `feae1dfa4f798ee921a272546b4435def4f0d921`. See [validation evidence](m5-1-specification-validation.md) for both revisions, outcome, artifact and traceability checks, and limitations. The evidence-recording successor changes review documentation only; check applicability before reuse. Targeted independent review is now requested; the earlier statements of unavailable execution evidence describe the historical drafting stage.
