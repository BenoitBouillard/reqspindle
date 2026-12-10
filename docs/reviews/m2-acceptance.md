# M2 human acceptance

On 2026-12-10, the project owner explicitly accepted the M2 implementation at commit `be443f2c123299db1b9e16a2bbd22685bda88b2b` on `implementation/m2`, based on the final independent review at commit `5c5878307d6948616a44bfe6ae45cea8e493fc10`, and authorized recording the acceptance in GitHub.

Original acceptance statement (French):

> J'accepte officiellement l'implémentation M2 au commit be443f2c123299db1b9e16a2bbd22685bda88b2b, sur la base de la revue indépendante finale au commit 5c5878307d6948616a44bfe6ae45cea8e493fc10. Tu peux enregistrer cette acceptation dans GitHub.

## Baselines and evidence

| Role | Reference |
| --- | --- |
| Accepted M1 implementation | `v0.1.0` → `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f` |
| Approved M2 specification | `m2-spec-approved` → `c8f7ac10488265e5a23d8e4b556a10219d145355` |
| Approved M2 implementation plan | `460e4b0a8ad4bb3ea6cc8cc92103f7372a3b8f43`; [human approval](m2-implementation-plan-approval.md) at `89abf536445519a42f1953e254b08b60292765bb` |
| M2 eight-target tested candidate | `7798578993cdaca6fa4e5934c99b8f359029433b` |
| Accepted published implementation | `be443f2c123299db1b9e16a2bbd22685bda88b2b` |
| Final independent review | [Round two](https://github.com/BenoitBouillard/reqspindle/blob/5c5878307d6948616a44bfe6ae45cea8e493fc10/docs/reviews/m2-implementation-independent-review-round-2.md) at `5c5878307d6948616a44bfe6ae45cea8e493fc10` |
| Implementation evidence | [Implementation report](m2-implementation-report.md) and [review follow-up](m2-implementation-review-follow-up.md) |
| Hosted verification | [M2 eight-target run](https://github.com/BenoitBouillard/reqspindle/actions/runs/48395300168) and [M1 integration run](https://github.com/BenoitBouillard/reqspindle/actions/runs/48340558587) |

## Accepted scope and observed evidence

- The final independent review concluded READY_FOR_HUMAN_ACCEPTANCE. It covers the 24 approved M2 requirements (RSP-REQ-013–015 and RSP-REQ-044–064), all 15 acceptance procedures (RSP-TST-019–033), 31 distinct verification links, and seven work packages. Approved normative artifacts remain unchanged.
- Round-one findings F1–F5 are closed. F6 was addressed as a suggestion. The optional new F7 regression-hardening suggestion does not block acceptance; the independent direct pre-reduction ordering probe passed.
- Independent Linux runs recorded 990 M2 and 79 M1 tests passed, with one Windows-only skip in each suite. All eight M2 installed-wheel CI targets passed: Linux Python 3.11–3.14, Windows 3.11/3.14 and macOS 3.11/3.14. Windows recorded 987 passes and four platform-specific skips; Linux/macOS recorded 990 passes and one skip. Both previously deferred M1 integration macOS targets passed at `9ca1044127267f5a22b1f3f6b53bb98fd48f2374`. No platform acceptance exception is required.
- The independent reviewer compared archived raw JSON across all eight targets, verified applicable Git provenance and confirmed byte equality. Targeted mutations demonstrated detection of inconsistent diagnostic location, missing policy alternatives, a one-byte budget error and incorrect recovery counts.
- The eight-target candidate and accepted published implementation differ only in documentation and evidence, not implementation, build inputs, tests, scripts, schemas or workflows. Verification remains attributed to the actual tested revisions.
- The candidate resource archive records 13 cases and full export of the dense 2,002,225-edge DAG with exit 0 and valid integrity; the candidate host measured 415.38 s wall time and 1,783,240 KiB peak child RSS. Earlier measurements (591.13 s and 1,778,804 KiB) apply to their own revision and host. The independent reviewer examined the archived measurements and oracle without rerunning the full dense workload locally. These results establish measured capacity, not a universal performance guarantee.

## Residual considerations and release boundary

Record F7 for optional future test improvement. Dense violation-heavy graphs, unusually large cyclic details, per-stage profiling and run-to-run variance remain workload-dependent considerations rather than outstanding acceptance exceptions. Platform-native reproducibility is supported for the observed equivalent inputs and Git states. macOS remains opt-in by default; required verification for this acceptance is complete.

The owner accepts the verified M2 implementation and the documented evidence and limitations. No outstanding acceptance exception was identified by the final independent review. This record and the roadmap status update are documentation-only. M3 and later normative artifacts retain their prior statuses. No code, tests, schemas or approved engineering obligations are changed. Integration into `main`, version tagging and package/release publication remain separate owner decisions and are not authorized by this acceptance alone.
