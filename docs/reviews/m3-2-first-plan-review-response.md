# M3.2 first independent plan review response

Reviewed 16e223007b09cf8258a88439d020f9a68652dadd, tree 7126fce3f4075c5b78c4d872c696d82deb470ad5. Approved engineering baseline b46559127935af21b4a530c81282354bc5f2820b. Accepted implementation v0.3.1. The owner supplied REVISION_REQUIRED with one blocker, six major, three minor and one observation through the revision directive. This record responds to the supplied finding descriptions and coverage list. No separate reviewer assessment or original pre-suspension D-ID register was present in the checkout. The mapping below retains those obligation IDs and records the applicable reconstructed subjects for independent confirmation.

| Finding | Root cause | Corrective action and affected material | Supporting evidence and remaining limits | Proposed disposition |
| --- | --- | --- | --- | --- |
| F38 blocker | Prior plan deferred packed object confinement and relied on an unresolved object store projection. | [Object backend](../planning/m3-2/object-backend.md) selects source-handle loose object reads and minimal pack slices, with Git responsible for delta application and validation. | Four real pack variants, exact OID/bytes and controlled missing/unsafe inputs. A loose scratch control also checked exact bytes and local absence. Cross-pack integration, OS-specific handles and full adversarial storage validation remain. | Prototype-supported architecture for independent review. |
| F39 major | Logical read counts missed native child, index, delta and parser costs. | [Budgets](../planning/m3-2/object-backend.md#admission), schema counters and 207/208 boundary fixtures cover accumulation, repeats, cache and rechecks. | Three realistic dense parser shapes and four pack slices. Full backend overhead and worst-case load remain to verify. | Corrected for review. |
| F40 major | Linux primitive evidence did not establish native operation sequences. | [Native writes](../planning/m3-2/native-writes.md), revised 201/202/210/211 and implementation gate. | Linux proof covers interruption/re-invocation, hard links and observed-state refusal. Windows/macOS unavailable, Windows MoveFileExW/sharing and reparse mechanism specifically open. | Partially addressed, native evidence required before approval. |
| F41 major | No decisive outcome truth table or bounded failure construction. | [Outcome matrix](../planning/m3-2/candidate-outcomes.md), draft schema and semantic oracle for 207/208. | Reproducible 2,042-byte failure envelope validates. Runtime and actual output fault procedures remain unexecuted. | Corrected for review. |
| F42 major | Candidate scenarios did not fix fixture values and full terminal oracles. | [Subcases](../verification/m3-2-subcases.md) 205–208 and typed draft tests add kinds, namespace, unborn, resolution/unsafe storage and mutation/budget oracles. | Static coverage assessment below. Implementation acceptance pending. | Corrected for review. |
| F43 major | Onboarding, guide and empty/portal cases omitted exact expected states and practice checks. | Subcases 200–204 and 209–213 define expected files, policies, bytes, mixed update, repeat invocation, Chrome and delivery criteria. | Static coverage assessment below. Native and integrated runtime checks pending. | Corrected for review. |
| F44 major | Historical inventory lacked exact affected node dispositions and an explicit end-to-end selection. | [Regression mapping](../verification/m3-2-regression.md) and [final selection](../verification/m3-2-plan.md#required-final-selection). | Pinned executable readback and 146-ID inventory. No runtime regression run. | Corrected for review. |
| F45 minor | Prior evidence lacked version/digest and repeatable recovery-schema proof. | [Revision evidence](../planning/m3-2/feasibility.md#first-plan-review-revision) with commands, hashes, raw outputs and scripts. | Tool/version and SHA provenance retained; no standalone runtime command evidence. | Corrected for review. |
| F46 minor | Technical headings reused original obligation IDs as section numbers. | Distinct technical headings and matrix below. | Original standalone obligation register unavailable; reviewer should confirm reconstructed subjects against source assessment. | Proposed closure mapping for review. |
| F47 minor | I2 could expose incomplete commands and final selection relied on broad prose. | [Six increments](../planning/m3-2/implementation.md) stage feature exposure with completeness. Explicit pytest/Node/browser selections linked. | Document-only check; execution awaits implementation. | Corrected for review. |
| F48 observation | Timings could be read as normative. | Evidence states fixture context, elapsed/resource results and descriptive intent. | No latency thresholds added. | Addressed for review. |

## Design obligation matrix

| Original obligation | Reconciled subject and design evidence | Remaining closure evidence |
| --- | --- | --- |
| D-01 | CLI and presentation. Design and outcome matrix; 200/204. | Installed result/usage equivalence. |
| D-02 | Selected scope, strict eligibility and declaration extraction. Design and object backend; 205/206. | Real storage admission and exact candidate fixtures. |
| D-03 | Safe complete inspection and budgets. Object backend and observed-state design; 207/208 and F32. | Cross-pack and native integration and repeat/limit checks. |
| D-04 | Candidate schema and restitution. Outcome matrix, draft schema and recovery proof. | End-to-end report delivery and invariants. |
| D-05 | Initialization and confined writes. Native writes and 201/202. | Native guarantees and failure integration. |
| D-06 | Guide package and managed replacement. Native writes and 209–211. | Windows sharing and actual installed update oracles. |
| D-07 | Empty/YAML transition, schema/report, inactive identity, text and F31. Design and 203/204/213. | Full comparison of installed candidate and released consumers. |
| D-08 | Portal gates and packaging/release readiness. Design and I5/I6 with 212. | Final package/Chrome evidence. |
| D-09 | Historical transition and verification obligations. Regression map, typed artefacts and independent gates. | Independent review of traceability and final executable evidence. |

## Requirement-by-requirement semantic assessment

Coverage below records planned checks, not executions. The typed edges and detailed independent oracles are in the [verification plan](../verification/m3-2-plan.md) and [subcases](../verification/m3-2-subcases.md).

| Requirement | Planned procedure and pass criterion |
| --- | --- |
| 200 | 200 exact installed version and LF without Git/project reads. |
| 201 | 201 exact starter bytes/paths in ordinary committed and unborn fixtures; 209 end-to-end. |
| 202 | 201/202 complete preflight, safe directory reuse and unchanged competing destinations. |
| 203 | 203/212 zero-file and nine-file empty graphs, exact policy and waiver populations, existing HEAD/integrity boundaries. |
| 204 | 203/213 explicit YAML sequence relaxation with strict Markdown and old-wheel comparison. |
| 205 | 204/213 emitted diagnostic severity, waived treatment and count parity. |
| 206 | 204/213 concise/verbose parity and full table only on request, released JSON intact. |
| 207 | 205–208 all kinds, exact increments, deterministic text and wire outcomes. |
| 208 | 205–207 independently ranked working/index/selected scope, strict parsing and eligibility/exclusions. |
| 209 | 209 exact version-matched content, pinned installs, complete workflows. |
| 210 | 209 standalone French actor/use case example validates and builds without other types; illustrative multi-source mapping reviewed. |
| 211 | 209 independent policy activation/context/status outcomes and effective-policy inspection. |
| 212 | 209 manual author/agent guide reading, explicit approval, evidence separation and provenance/unknowns. |
| 213 | 204/213 corrected diagnostic grammar under unchanged codes and severity. |
| 214 | 201 custom and default layout, root config and guide exclusion. |
| 215 | 201/209/210 package/export bytes and preflight, manifest exactness. |
| 216 | 210/211 fixed version, keys, per-guide hashes and malformed refusal. |
| 217 | 212/213 full empty and partial portal across the gate grid, available/undefined/unavailable and delivery. |
| 218 | 201/202/210/211 native confinement and mutation oracles, pending native platform evidence. |
| 219 | 202 injected write boundaries and exact stop-and-retain/manual guidance. |
| 220 | 205–208 distinct reasons and stages, missing/shallow, exact-at-limit and F32. |
| 221 | 205–209 no source/Git changes, transport tripwire, complete limits advisory and governance. |
| 222 | 210 exact per-guide states and aggregate exit, read-only inventory. |
| 223 | 211 mixed success/edited-guide preservation and concurrent refusal. |
| 224 | 211 forced success and recorded warning, safe failure boundaries, no backup or prompt. |
| 225 | 210/211 outside-Git operation and actual retry after interrupted guide/manifest pair. |
| 226 | 200–208/210/211/213 public CLI prerequisites, exact streams, results and prior compatibility. |
| 227 | 203/204/212/213 narrow runtime successor, retained historical obligations and release-note communication. |

The approved functional baseline and owner decisions are unchanged. Independent closure and any subsequent owner approval remain separate.
