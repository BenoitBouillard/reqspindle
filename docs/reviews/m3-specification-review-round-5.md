# ReqSpindle — M3 Fifth Independent Specification Review

## Executive conclusion

**The exact candidate is suitable for formal human specification approval.** SR-012, SR-002 and SR-024 are resolved at specification level. Both previous Major blockers are closed, all 27 existing findings are resolved, and no new finding or owner decision is needed. This review establishes readiness for a human decision on the named revision. Implementation planning, implementation authorization, acceptance and deployment remain separate gates.

## Reviewed revision and actual delta

| Reference | Commit | Tree |
| --- | --- | --- |
| Candidate and remote `spec/m3` head | `f923f8579c185fb8707a454774b288882520c8c9` | `ea4259a2556dad71f1e9546dbba83b2cf0c5bc66` |
| Fourth independently reviewed specification | `58fbf01004027c4e67a869c969200481729d951f` | `4f42e798d4c8faf741f67acdc6aac7c873f19dc8` |
| Released M2, `v0.2.0` | `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` | `20130531896c00fc6a56fb0d85d5b87fa0fa315e` |
| Prior remote review archive | `606f369ac8792c2a94de9543c3805995f8b9bacb` | `158436a00aebacac203e0b1a43d399a853742c14` |

Verified remote refs with `git ls-remote`, resolved Git objects with `git rev-parse`, read the candidate's `AGENTS.md` and reviewed the complete candidate-to-parent delta against the fourth review. The M2 annotated tag object is `e29ac480eff7893b9b030b57395f0d87419b67ec`. The candidate is a single direct, non-merge child of the fourth reviewed specification. Exactly **ten existing files changed, with 36 insertions and 20 deletions**. Four architecture contracts clarify destination admission, facet state, diagnostic outcomes and review selection. The planning/roadmap/status and traceability records document the targeted correction and its gates. The acceptance index and YAML revise R2-19, R2-28 and R2-44; YAML also corrects the manual TST-067 procedure. Only those four draft test records differ in the normalized graph. The 53-decision register is byte-identical to the fourth candidate.

The review was targeted to the three open findings and the affected boundaries. It uses the technical choices and human decisions as recorded in Git. It did not exercise an M3 runtime. The detached specification checkout remained clean. [Fourth independent review](m3-specification-review-round-4.md) · [Fourth review evidence](m3-review-evidence/round-4/)

## Released validation and historical compatibility

Used the previously isolated wheel built from the pinned M2 source, after verifying the source SHA/tree, installed version and wheel digest. Linux 6.18.64 x86-64, CPython 3.12.14, Git 2.56.1, reqspindle 0.2.0, PyYAML 6.0.4, jsonschema 4.26.0. The installed M2 wheel source is the approved release and its locally built digest is `86a4383656e7524b6809f2f5f553f07f55095c725f4ad893f03a47e8ea767639`.

| Newly executed check | Actual result |
| --- | --- |
| Released `reqspindle validate --project PATH --format json` on clean released M2, fourth-reviewed and fifth-candidate checkouts | All 0. All report 0.2 envelopes verified against the released schema. |
| Repeat `validate` against the same candidate and compare with `cmp` | Both 0. Exact SHA-256 `8584080109991e7cb1eb8dd2672b58166e7165e691c6a21df0eba0514f6302d0`. |
| Released `reqspindle policies --project PATH --format json` for M2 and candidate | Both 0, byte-identical, report 0.1, 15 effective rows, no waivers. |
| Released `reqspindle rules --format json` | 0, report 0.1, 43 installed definitions. |
| Independent schema, graph, delta and criterion audit; finite case derivations | Both 0. All 94 older and 46 revised-series criterion IDs have reciprocal trace. The two legacy YAML-only references found in round four are now absent. |
| M2 regression, pinned released checkout and installed wheel | 0, **990 passed, 1 skipped**, 18.91 s. |
| M1 regression, pinned v0.1.0 checkout and installed wheel | 0, **79 passed, 1 skipped**, 8.02 s. |

The regression command for each release was `PYTHONDONTWRITEBYTECODE=1 <release-python> -m pytest -q -p no:cacheprovider --junitxml=<evidence-file>`. Both skips were the Windows-only junction fixture. The fourth review's suite logs are historical, distinct from these newly executed runs. Its preserved round-three copied-lock incident was not observed on these runs.

| Fact | Released M2 | Fourth M3 | Candidate M3 |
| --- | ---: | ---: | ---: |
| Collected files | 16 | 23 | **23** |
| Unique artifacts | 141 | 339 | **339** |
| Resolved typed relationships | 349 | 797 | **797** |
| Errors / warnings / infos / waived | 0 / 57 / 0 / 0 | 0 / 57 / 0 / 0 | **0 / 57 / 0 / 0** |
| Diagnostics detected / exported / omitted | 57 / 57 / 0 | 57 / 57 / 0 | **57 / 57 / 0** |
| Integrity / policy compliance | valid / non_compliant | valid / non_compliant | valid / non_compliant |
| Evaluation / restitution completeness | true / true | true / true | true / true |
| Validation exit | 0 | 0 | **0** |

All 57 selected diagnostics were exactly equal as structured records across the three reports, including severity, identity, locations and details. All are `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`. Warning-only noncompliance remains observable despite successful validation. All existing artifact IDs, relationship tuples and reverse joins match the fourth review. The decomposition graph is acyclic. The audit verified released artifact envelope schemas, typed endpoints, **93 draft M3 requirements**, **88 draft acceptance cases** (81 automated, seven manual), **140 distinct criterion IDs**, and exact Markdown/YAML fixture and expected-result text for all 46 R2 rows. There were no new decision, requirement, case, criterion or engineering IDs or lifecycle promotions.

The candidate delta contains only documentation and draft acceptance text. Released runtime, schemas, CI, packaging inputs, historical approval/acceptance artifacts and previously approved normalized records remain unchanged. The independent oracles below are specification analyses, not evidence that a future M3 implementation passes its tests.

[Candidate report](m3-review-evidence/round-5/revised-validation.json) · [Repeat](m3-review-evidence/round-5/revised-repeat.json) · [Validation reproduction](m3-review-evidence/round-5/reproduce-validation.sh) · [Audit results](m3-review-evidence/round-5/audit-results.txt) · [Independent oracle derivations](m3-review-evidence/round-5/oracle-results.txt) · [M2 JUnit](m3-review-evidence/round-5/m2-regressions.xml) · [M1 JUnit](m3-review-evidence/round-5/m1-regressions.xml)

## SR-012 — D52 destination admission

**RESOLVED.** The controlling paragraph at `docs/architecture/m3-output-publication.md:7–11` now explicitly permits a verified occupied destination when the independently established valid D52 portal project UUID equals the destination's explicit UUID and all other safeguards pass. Engineering project identity is unavailable after the normal D52 engineering rejection and is expressly unnecessary for this case. Without that matching portal UUID, D52 uses an authorized empty/nonexistent destination only. REQ-109 and R2-06F/TST-081 agree with the corrected admission rule.

| Independently evaluated D52 case | Result |
| --- | --- |
| Matching valid UUID, occupied verified managed tree, engineering identity unavailable, all other checks pass | Allow replacement. |
| Missing UUID, occupied tree | Deny replacement. |
| Missing UUID, authorized empty/nonexistent destination | Allow generation; no unidentified replacement entitlement. |
| Different UUID, occupied tree | Deny replacement. |
| Matching UUID plus invalid inventory, unauthorized physical destination, or unsafe/unresolved recovery | Deny in each case. |

These cases follow from distinct predicates, as recorded in the finite derivation. Identity equality never substitutes for confinement, manifest/inventory, overlap exclusion or prior recovery. The legacy verified physical-root/destination/active-manifest association rules remain for ordinary no-ID builds. There is still no implicit adoption or force. A D52 rejection does not supply authority for Git/engineering reads, and D43 technical eligibility still uses the established validation, generation and clean-status facts independently. Filesystem implementation and persistence mechanics are plan work.

## SR-002 — acceptance oracle alignment

**RESOLVED.** The three corrected Markdown rows exactly match their YAML counterparts. The typed allocations remain REQ-122 → UC-018/CMP-008 (TST-094), REQ-131 → UC-020/CMP-004/007/008 (TST-103), and REQ-147 → UC-024/CMP-009 (TST-119). Evidence disposition remains per criterion/subcase/observation, under the existing acceptance matrix and refinement index. No new query capability or engineering authority is needed.

### R2-19 — units and admitted product state

`m3-consultation.md:15–32` and `docs/verification/m3-second-correction-criteria.md:25` now distinguish the technical operator unit boundary from the product facet state. Evaluating all 25 ordered pairs for each of OR/AND gives these rows, in column order M/N/U/X/A:

| Operand | OR | AND |
| --- | --- | --- |
| M | MMMMM | MNUXA |
| N | MNUXN | NNNNN |
| U | MUUXU | UNUXU |
| X | MXXXX | XNXXX |
| A | MNUXA | ANUXA |

Unary NOT maps M/N/U/X/A to N/M/U/X/A. NOT(OR(A,N))=M, while AND(NOT(A),NOT(N))=A. These are isolated unit expressions. The external test only saves, restores and shares an admitted requirement-catalogue state with query Motor, tags motor OR power, status approved and ID descending. A1 and A2 match; A3 fails status, A4 fails the query, and A5 fails the tag facet. The exact ordered result is **A2, A1** before save, after restore and after following the shared URL. No arbitrary grouped query or private data is part of the shared state. The facet semantics and negative-operator control can fail independently.

### R2-28 — known absent field, ordinary A result and unavailable data

`m3-status.md:47` and the criterion at line 34 now define No outcome as a presentation-only selection/group for **known absence** of the released outcome field. The independent control checks the actual archived released `CONFIG_INVALID` record with no outcome and its catalogue category. Known outcome `violated` or `waived` never matches `no_outcome`. d1 and d2 give N for the selector; d3 gives M and appears in No outcome. Ordinary `outcome=violated` on d3 gives A, which confirms neither a match nor a negative. Unknown and unavailable field evidence retain their uncertainty and do not match. There is no new released outcome field or policy aggregate and no false claim of absence from a clipped population. The mixed d1/d2/d3 list is explicitly a validated unit presentation fixture, while integration uses separate valid released report populations. The exact query, order and grouping expectations remain independently checkable.

### R2-44 — explicit personal review selection

`m3-context-feedback.md:63` and the criterion at line 50 scope progress/disposition to the selected applicable personal review record per exact revision. Actor labels, original metadata and comparison state stay separate. Independently deriving the fixture gives:

| R1 selection, X2/X3 unchanged | Pending | Reviewed | In review | Recommend acceptance | Recommend rejection |
| --- | --- | --- | --- | --- | --- |
| X1 | {R1} | {R2} | {R3} | {R1} | ∅ |
| Y1 | ∅ | {R1,R2} | {R3} | ∅ | {R1} |
| Cleared | ∅ | {R2} | {R3} | ∅ | ∅ |

The last row enumerates only confirmed matches. R1 is unavailable for both review fields and does not become a confirmed negative. Selected record and declared reviewer are visible. X1 and Y1 are unchanged, and original identity, original-field filters, ordering and group membership stay revision-scoped. The enum values are already normative. No newest-record inference, aggregation or authoritative resolution has been added.

## SR-024 — manual governance evidence

**RESOLVED.** TST-067 remains manual in `tests/acceptance/m3.yaml:590–605`. Its procedure consumes separately executed CI-03 and QA-01 automated results and mandatory independent BASE-04/05 manual evidence. Its expected criteria no longer directly claim CI-03 or QA-01 execution. The acceptance matrix retains the separate automated and manual references at lines 66–67 and 111–113. Exact reciprocal index comparison found zero mismatches; missing, skipped or failed mandatory evidence still cannot be promoted to an umbrella pass.

## Targeted non-regression and all existing dispositions

The D52 change affects admission only, with normalized evaluation and build outcome rules retained (**SR-005**). No outcome remains a presentation classification, with exact released record projection (**SR-006/SR-007**). Technical operator controls preserve the previously accepted nonclassical and bounded product semantics (**SR-013**). Review selection neither enables durable access before activation (**SR-017**) nor modifies immutable review, original, group or receipt data (**SR-019/SR2-001**). The new selected-record view cannot override D53 explicit disclosure (**SR-021**). The manual governance case consumes separately attributed evidence under the same phase gates (**SR-022**). Other architecture responsibilities, compatibility, historical warning behavior and publication controls are outside the changed clauses and preserved in the inspected diff.

| Findings | Fifth disposition | Blocks |
| --- | --- | --- |
| SR-001; SR-003–011; SR-013–023; SR-025; SR2-001; SR2-002 (24 previously resolved findings) | RESOLVED, retained | No |
| SR-002 | RESOLVED | No |
| SR-012 | RESOLVED | No |
| SR-024 | RESOLVED | No |

**27 of 27 existing findings resolved. Two of two previous blockers resolved.** No new Critical, Major, Minor or Observation findings. No remaining specification blocker or owner decision needed to request formal approval.

## Implementation planning gates

After explicit human specification approval of the named SHA, independently review an implementation plan covering exact machine-readable contracts, pinned dependencies, portable filesystem and storage mechanisms, canonical serialization/hash vectors and executable fixtures, resource/security budgets and performance limits, browser/device and accessibility matrices, and CI/provider rehearsal controls. All mandatory numerical budgets, protection limits and acceptance procedures need approval before human implementation authorization. Product verification and official publication require their own later evidence and decisions.

## Final readiness conclusion

**M3_SPECIFICATION_READY_FOR_HUMAN_APPROVAL**

Submit `f923f8579c185fb8707a454774b288882520c8c9`, tree `ea4259a2556dad71f1e9546dbba83b2cf0c5bc66`, for the explicit human specification approval decision. This independent disposition is not the approval itself.
