# ReqSpindle M4 draft for independent specification review

Status **draft**. Starting branch `work-m4`, baseline `44406c14f060d50afcb96c7efcb757a710c2e7c8`. The [functional decision record](../planning/m4-decisions.md) is authoritative. All new structured artifacts are draft. RSP-REQ-024–027 remain the high-level draft requirements. The detailed obligations derive from these records using typed links. There are no lifecycle changes, policy configuration edits or waivers.

The [Round 1 resolution](m4-specification-review-round-1-resolution.md) records the first correction. The [Round 2 resolution](m4-specification-review-round-2-resolution.md) records the current dispositions and validation delta.

## Inventory and affected engineering baseline

| Artifact | Scope |
| --- | --- |
| [Detailed requirements](../requirements/m4.yaml) | RSP-REQ-228–254, 27 draft requirements with typed derivation, use-case, allocation and mitigation links |
| [Acceptance definitions](../../tests/acceptance/m4.yaml) | RSP-TST-214–243, 30 draft tests, including three proposed successors covering historical assertions |
| [Traceability contracts](../architecture/m4-traceability.md) and [ADR-012](../decisions/adr-012-authoritative-traceability.md) | Draft functional and architectural interfaces and [scoped compatibility proposal](../architecture/m4-compatibility.md) |
| [Acceptance oracles](../verification/m4-acceptance-oracles.md) | Representative synthetic graph, path, boundary, availability and security cases |
| [Historical review and coverage gate](../verification/m4-transition-draft.md) | Applicability and transition review plus identity-level self-hosting gate |
| [Guide examples](../verification/m4-engineering-guide-draft.md) | Draft authoring, V-model, test-replacement and scoped consultation material |

Inventory at the requested revision used configured artifact sources and Git history to check allocated ranges. Existing maxima were ACT-008, UC-028, REQ-227, CMP-010, IFC-005, TST-213, RSK-009, ADR-011 and REL-001, with no EXE declarations. History reachable in the checkout showed no prior assignment in the allocated bands. Concurrent branch reservations require owner coordination.

| Existing artifacts | Review disposition |
| --- | --- |
| RSP-UC-005 | Draft title and description now explicitly cover planned coverage, structural gaps, policy dispositions and matrix consultation. |
| RSP-UC-008 | Draft execution workflow remains deferred. M4 has no addresses edges to this deferred evidence workflow; import and assessment stay M7. |
| RSP-UC-018 and RSP-UC-019 | Existing approved consultation and relationship goals accommodate the new catalogue, detail and matrix views. Preserve routes, related navigation, textual fallback for bounded cross-matrices and precise unavailable states. No reapproval of existing use cases is implied. |
| RSP-UC-001/007/020 | Existing validation, CI and evaluation views remain applicable to compatibility, configured failure and coverage diagnostics. |
| RSP-CMP-001/002/003/004/007/008/010 and RSP-IFC-001/002/003/005 | Reviewed command, collection, evaluation, report, portal and publication boundaries in the contract. Reuse existing components. Contract additions remain drafts. RSP-CMP-005/006/009 and RSP-IFC-004 gain no scope. |
| RSP-ADR-001/002/003/004/005/006/007/008/009/010/011 | Plaintext, typed edges, static hosting, CLI, graph validity, policies, report semantics and generation/publication remain in force subject to their recorded lifecycles. Reuse the planned/evidence distinction in draft ADR-004; leave evidence design deferred. Draft ADR-012 proposes scoped interface supersessions for owner approval. |
| RSP-RSK-001/002/003/004/005/006/007/008/009 | Use canonical IDs and review allocations; prevent execution claims, unsafe processing and falsely complete exports; check deterministic bytes and portal parity; preserve existing authorization and confinement. No new workspace disclosure path or publication authority. Draft evidence risk RSK-002 remains deferred for evidence applicability, with M4 independence limiting misleading claims. Mitigation links do not establish effectiveness or residual risk acceptance. |

Cross-cutting obligations include RSP-REQ-003/005–011/015/042/043 for collection, integrity, public validation, input boundaries and inert evidence; existing M3/M3.1 consultation, generation and publication contracts; and M3.2 installed command, empty-graph, next-id and guide contracts. Historical successors carry typed links to the original verification obligations. For report 0.1 and success-only graph wording in REQ-008/010, apply the recorded M2 supersession and the proposed M4 transition on its own approved baseline.

## Decision to requirement to test traceability

Each test below has an explicit typed `verifies` link to the listed requirements. The product requirements derive from RSP-REQ-024–027. The native Windows acceptance gate RSP-REQ-254 derives from RSP-REQ-041 and RSP-REQ-247, with the original RSP-TST-011 safety mapping preserved. Direct tests of the parents are separately linked; descendant coverage alone never creates direct parent coverage.

| Decision | Requirements | Test definition | Observable obligation |
| --- | --- | --- | --- |
| M4-D01, M4-D02 | RSP-REQ-228, RSP-REQ-024 | RSP-TST-214 | Direct eligible test links |
| M4-D01, M4-D02, M4-D05 | RSP-REQ-229, RSP-REQ-027 | RSP-TST-215 | Execution independence |
| M4-D03 | RSP-REQ-230 | RSP-TST-216 | Descendant coverage |
| M4-D04 | RSP-REQ-231 | RSP-TST-217 | Reviewable definitions |
| M4-D05, M4-D10 | RSP-REQ-232 | RSP-TST-218 | Structured implementation references |
| M4-D06 | RSP-REQ-233, RSP-REQ-025 | RSP-TST-219 | Coverage policy activation |
| M4-D06, M4-D07 | RSP-REQ-234 | RSP-TST-220 | Coverage waiver independence |
| M4-D07 | RSP-REQ-235, RSP-REQ-027 | RSP-TST-221 | Coverage populations |
| M4-D07 | RSP-REQ-236 | RSP-TST-222 | Filtered requirement coverage |
| M4-D08 | RSP-REQ-237 | RSP-TST-223 | Requirement-to-test matrix |
| M4-D08 | RSP-REQ-238 | RSP-TST-224 | Requirement-to-allocation matrix |
| M4-D08, M4-D10 | RSP-REQ-239, RSP-REQ-026 | RSP-TST-225 | Deterministic matrix exports |
| M4-D08, M4-D09 | RSP-REQ-240 | RSP-TST-226 | Bounded matrix consultation |
| M4-D09 | RSP-REQ-241 | RSP-TST-227 | Coverage on portal surfaces |
| M4-D05, M4-D09 | RSP-REQ-242 | RSP-TST-228 | Implementation reference provenance |
| M4-D06, M4-D09 | RSP-REQ-243 | RSP-TST-229 | Coverage policy health views |
| M4-D09, M4-D10 | RSP-REQ-244 | RSP-TST-230 | Artifact-centred selection |
| M4-D10 | RSP-REQ-245 | RSP-TST-231 | Traceability command outcomes |
| M4-D05, M4-D10 | RSP-REQ-246 | RSP-TST-232 | Mixed artifact versions |
| M4-D10, M4-D12 | RSP-REQ-247 | RSP-TST-233 | Existing public command compatibility |
| M4-D10 | RSP-REQ-248 | RSP-TST-234 | Secure bounded consultation |
| M4-D03, M4-D04, M4-D11 | RSP-REQ-249 | RSP-TST-235 | Engineering examples |
| M4-D11 | RSP-REQ-250 | RSP-TST-236 | Self-hosting closure gate |
| M4-D12 | RSP-REQ-251 | RSP-TST-237 | Independent engineering gates |
| M4-D10, M4-D11 | RSP-REQ-001, RSP-REQ-008, RSP-REQ-009, RSP-REQ-010, RSP-REQ-056, RSP-REQ-057, RSP-REQ-059, RSP-REQ-061 | RSP-TST-238 | Historical validate outcomes |
| M4-D11 | RSP-REQ-005, RSP-REQ-007, RSP-REQ-010, RSP-REQ-043, RSP-REQ-015 | RSP-TST-239 | Retained vocabulary and inert evidence |
| M4-D11 | RSP-REQ-009, RSP-REQ-042, RSP-REQ-053, RSP-REQ-056, RSP-REQ-060, RSP-REQ-061 | RSP-TST-240 | Fixed validation limits and diagnostic bounds |
| M4-D03, M4-D10 | RSP-REQ-252 | RSP-TST-241 | Artifact scope descendant expansion |
| M4-D09, M4-D10 | RSP-REQ-253 | RSP-TST-242 | Portal detail traceability entry |
| M4-D10, M4-D11, M4-D12 | RSP-REQ-254 | RSP-TST-243 | Native Windows validate confinement gate |

## Review and approval

Review the scoped contract supersessions, draft interface choices and verification gates in the [Round 2 resolution](m4-specification-review-round-2-resolution.md). The next gate is targeted independent Round 3 specification review, followed by any corrections and separate attributable human baseline approval. Implementation authorization, implementation acceptance and release authorization are separate decisions.

## Original draft validation at 3cc3351

Installed ReqSpindle 0.3.2 from the tagged release source at `a683191e45ec4ff4c92a9fc6d36dd1ecd337afa4` in an isolated temporary virtual environment on Codex Cloud Linux with Python 3.12. Ran `reqspindle --version` and `reqspindle validate --project <ordinary-clone> --format json` on the requested clean baseline and the same clone with the draft artifact additions. Direct validation in the managed checkout returned `GIT_INSPECTION_FAILED`. The ordinary clone resolved that environment limitation.

| Snapshot | Exit | Files | Artifacts | Integrity and evaluation | Diagnostic identities |
| --- | ---: | ---: | ---: | --- | --- |
| Original 44406c1 | 0 | 28 | 445 | Valid and complete, compliant | Empty |
| Original plus M4 draft artifacts | 0 | 31 | 497 | Valid and complete, compliant | Empty |

Compared diagnostic identities as canonical objects, using the rule/artifact/typed-target identity where emitted and the code, artifact and logical locations otherwise. No identities were introduced, removed or retained, and no diagnostics were omitted. Effective policies and waivers matched. All 445 existing records matched by ID and record content. Structural audit checked all 24 derivation links, 27 test mappings, all 12 decision IDs, case targets and draft statuses. An independent D02 calculation over the released graph found the same 169 approved requirement IDs directly covered in both snapshots and zero current uncovered IDs. This is a structural reconstruction, not an M4 gate result or an assessment of semantic adequacy.

v0.3.2 validates the authored 0.1 artifact shapes, relationship vocabulary and baseline policies. It does not validate the proposed 0.2 inputs, new policy, traceability CLI, coverage or portal/export semantics. Those have draft acceptance oracles for the future tool. No software or browser tests were run in this specification phase.
