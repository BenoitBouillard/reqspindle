# M5.1 — Deterministic specification validation evidence

## Evidence scope

On 2026-12-14, the owner supplied the following validation results from Codex. This record transcribes the reported results; raw JSON reports, full command logs and the wheel were not supplied to the specification author. No independent repetition is claimed.

| Revision | Commit | Tree |
| --- | --- | --- |
| Starting baseline | `5149830dc4805e049505a82f93b9ae05eaaa914d` | `2c9aa87f703c5c7d9b03d5f08af2aeca74b6bc87` |
| Corrected candidate | `feae1dfa4f798ee921a272546b4435def4f0d921` | `4624e077efe5942da17af2e8f3b6fbaf862fbf90` |

Git confirmed baseline ancestry. Both completed runs used clean detached clones, macOS 27.2, Python 3.11.7, Git 2.54.0 and an installed validator reporting ReqSpindle 0.5.0. The local wheel matched its accompanying SHA-256 checksum; packaged Python files and schemas matched the v0.5.0 Git tag. Independent published-asset provenance was not verified.

Command for each clone:

```text
reqspindle validate --project <checkout> --format json
```

## Reported outcomes

| Fact | Baseline | Candidate |
| --- | --- | --- |
| Exit code | 0 | 0 |
| Status | success | success |
| Integrity | valid | valid |
| Evaluation | complete | complete |
| Policies | compliant | compliant |
| Collected artifacts | 600 | 669 |
| Collected files | 36 | 40 |
| Diagnostics | 0 | 0 |
| Diagnostics complete | true | true |
| Omitted diagnostics | 0 | 0 |
| Approved direct coverage | 249/249 | 249/249 |
| Excluded draft requirements | 35 | 71 |

Effective policies were identical; neither report contained waivers. No diagnostic identity was added, removed or severity-changed. There was no reported clipping.

The candidate adds exactly 69 draft artifacts: ACT-009, UC-029–032, REQ-302–337 and TST-291–318. All 28 new tests are draft acceptance definitions. Their 41 distinct typed verifies links directly address all 36 new requirements. Git shows no changes to files existing at the starting baseline; validator graphs show no removed or changed existing artifact records. Existing requirement coverage records and coverage-policy results were unchanged. Draft definition coverage is not approved coverage or execution evidence.

The initial validation attempts failed before evaluation because PyYAML was missing in the temporary environment. Both completed reruns succeeded after existing local dependencies were made available. No semantic specification review, product acceptance execution or regression campaign was performed. No repository files, approval statuses or implementation authorizations were changed by the validation.

## Applicability to the targeted review

Evidence is bound to the exact corrected candidate above, not to the subsequent commit recording this evidence. That successor is intended to change only review documentation outside the configured engineering artifact selection. Review the diff before reusing the evidence; do not claim that the successor's exact Git revision was executed. Reuse subject to the verification execution policy. The targeted independent reviewer should assess the seven round-one blockers, D30, low findings and material regressions. Independent finding closure, formal specification approval, MCP client feasibility experiment and implementation authorization remain outstanding.
