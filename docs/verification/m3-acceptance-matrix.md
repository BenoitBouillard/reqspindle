> **Historical original M3 verification — not the reduced M3 acceptance gate.** Use the [active acceptance cases](../../tests/acceptance/m3.yaml) marked `milestone: M3` and the [scope reduction](../planning/m3-scope-reduction.md). The following original content is preserved for reference.

# M3 independent acceptance matrix — draft

All rows are independently identified acceptance criteria; their source contracts define mandatory behaviors, fixtures and expected oracles. The original 39 test IDs are retained as umbrella procedures, not evidence. The 46 additional atomic refinements R2-01–46, their own requirement/test identities and decision/owner traces are in [m3-second-correction-criteria.md](m3-second-correction-criteria.md). Both indexes are required; 140 criterion IDs total. Manual procedures are separate. All criteria unexecuted. Numeric budgets and exact executable fixture files remain planning deliverables; independent re-review must check obligation-level completeness rather than infer coverage from links.

## Criterion index

| Criterion | Contract | Umbrella test IDs | Trace as specified in contract |
| --- | --- | --- | --- |
| NI-01 | [m3-normalized-input.md](../architecture/m3-normalized-input.md) | TST-052 | REQ-083 / UC-017 / CMP-002/003/004/007 / TST-052 |
| NI-02 | [m3-normalized-input.md](../architecture/m3-normalized-input.md) | TST-049, TST-052 | REQ-080/083 / UC-017 / CMP-003/004/007 / TST-049/052 |
| NI-03 | [m3-normalized-input.md](../architecture/m3-normalized-input.md) | TST-047, TST-052 | REQ-078/083 / UC-020 / CMP-003/004/007/008 / TST-047/052 |
| NI-04 | [m3-normalized-input.md](../architecture/m3-normalized-input.md) | TST-047, TST-052 | REQ-078/083 / UC-017/020 / CMP-003/007 / TST-047/052 |
| NI-05 | [m3-normalized-input.md](../architecture/m3-normalized-input.md) | TST-045, TST-058 | REQ-076/089 / UC-020 / CMP-004/007/008 / TST-045/058 |
| NI-06 | [m3-normalized-input.md](../architecture/m3-normalized-input.md) | TST-052, TST-057 | REQ-083/088 / UC-017 / CMP-002/007 / TST-052/057 |
| NI-07 | [m3-normalized-input.md](../architecture/m3-normalized-input.md) | TST-052, TST-066 | REQ-083/097 / UC-025 / CMP-001/003/004/010 / TST-052/066 |
| CFG-A01 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056 | REQ-087/083, UC-017, TST-056 |
| CFG-A02 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056 | REQ-087, UC-017, TST-056 |
| CFG-A03 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056, TST-051 | REQ-087/082, UC-017, TST-056/051 |
| CFG-A04 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056 | REQ-087, UC-017, TST-056 |
| CFG-A05 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-050, TST-056 | REQ-081/087, UC-017/021, TST-050/056 |
| CFG-A06 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056, TST-051 | REQ-087/082, UC-017, TST-056/051 |
| CFG-A07 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056, TST-068 | REQ-087/099, UC-017/022, TST-056/068 |
| CFG-A08 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056, TST-066 | REQ-087/097, UC-017/025, TST-056/066 |
| CFG-A09 | [m3-configuration.md](../architecture/m3-configuration.md) | TST-056, TST-066 | REQ-087/097, UC-017, TST-056/066 |
| BLD-A01 | [m3-build.md](../architecture/m3-build.md) | TST-049, TST-050, TST-051 | REQ-080–082, UC-017/021, TST-049–051 |
| BLD-A02 | [m3-build.md](../architecture/m3-build.md) | TST-049, TST-050, TST-051 | REQ-080–082, UC-017, TST-049–051 |
| BLD-A03 | [m3-build.md](../architecture/m3-build.md) | TST-049, TST-051, TST-052 | REQ-080/082/083, UC-017, TST-049/051/052 |
| BLD-A04 | [m3-build.md](../architecture/m3-build.md) | TST-050, TST-051 | REQ-081/082, UC-021, TST-050/051 |
| BLD-A05 | [m3-build.md](../architecture/m3-build.md) | TST-051, TST-059 | REQ-082/090, UC-017, TST-051/059 |
| BLD-A06 | [m3-build.md](../architecture/m3-build.md) | TST-051, TST-064 | REQ-082/095, UC-017/021, TST-051/064 |
| BLD-A07 | [m3-build.md](../architecture/m3-build.md) | TST-051 | REQ-082, UC-017, TST-051 |
| BLD-A08 | [m3-build.md](../architecture/m3-build.md) | TST-064, TST-065 | REQ-095/096, UC-021/025, TST-064/065 |
| ST-A01 | [m3-status.md](../architecture/m3-status.md) | TST-037, TST-045, TST-046, TST-050 | REQ-068/076/077/081, UC-018/020/021, TST-037/045/046/050 |
| ST-A02 | [m3-status.md](../architecture/m3-status.md) | TST-037, TST-046, TST-047 | REQ-068/077/078, UC-020, TST-037/046/047 |
| ST-A03 | [m3-status.md](../architecture/m3-status.md) | TST-045, TST-058 | REQ-076/089, UC-020, TST-045/058 |
| ST-A04 | [m3-status.md](../architecture/m3-status.md) | TST-037, TST-045, TST-046, TST-049 | REQ-068/076/077/080, UC-018/020, TST-037/045/046/049 |
| ST-A05 | [m3-status.md](../architecture/m3-status.md) | TST-038, TST-039, TST-042 | REQ-069/070/073, UC-018/019, TST-038/039/042 |
| ST-A06 | [m3-status.md](../architecture/m3-status.md) | TST-037, TST-053, TST-060 | REQ-068/084/091, UC-018/022, TST-037/053/060 |
| ST-A07 | [m3-status.md](../architecture/m3-status.md) | TST-047, TST-052 | REQ-078/083, UC-020, TST-047/052 |
| ST-A08 | [m3-status.md](../architecture/m3-status.md) | TST-048, TST-050, TST-051 | REQ-079/081/082, UC-017/021, TST-048/050/051 |
| SEC-01 | [m3-rendering.md](../architecture/m3-rendering.md) | TST-040, TST-058 | REQ-071/089; UC-017/018; TST-040/058 |
| SEC-02 | [m3-rendering.md](../architecture/m3-rendering.md) | TST-057, TST-069, TST-070 | REQ-088/100/101; UC-017/023; TST-057/069/070 |
| SEC-03 | [m3-rendering.md](../architecture/m3-rendering.md) | TST-052, TST-057 | REQ-083/088; UC-017; TST-052/057 |
| SEC-04 | [m3-rendering.md](../architecture/m3-rendering.md) | TST-057, TST-059 | REQ-088/090; UC-017; TST-057/059 |
| SEC-05 | [m3-rendering.md](../architecture/m3-rendering.md) | TST-048, TST-056 | REQ-079/087; UC-018; TST-048/056 |
| SEC-06 | [m3-rendering.md](../architecture/m3-rendering.md) | TST-058, TST-069, TST-072 | REQ-089/100/103; UC-023/024; TST-058/069/072 |
| SEC-07 | [m3-rendering.md](../architecture/m3-rendering.md) | TST-050, TST-065 | REQ-081/096; UC-021; TST-050/065 |
| UI-01 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-036, TST-038, TST-040, TST-042, TST-053 | REQ-067/069/071/073/084; UC-018/019; TST-036/038/040/042/053 |
| UI-02 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-041, TST-062, TST-063 | REQ-072/093/094; UC-018; TST-041/062/063 |
| UI-03 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-053, TST-055, TST-063 | REQ-084/086/094; UC-017/021; TST-053/055/063 |
| UI-04 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-039 | REQ-070; UC-018; TST-039 |
| UI-05 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-038, TST-039 | REQ-069/070; UC-018; TST-038/039 |
| UI-06 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-043 | REQ-074; UC-019; TST-043 |
| UI-07 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-044 | REQ-075; UC-019; TST-044 |
| UI-08 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-043, TST-044, TST-061 | REQ-074/075/092; UC-019; TST-043/044/061 |
| UI-09 | [m3-consultation.md](../architecture/m3-consultation.md) | TST-037, TST-038, TST-039, TST-068 | REQ-068/069/070/099; UC-018/022; TST-037/038/039/068 |
| FS-01 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-059 | REQ-090; UC-017; TST-059 |
| FS-02 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-059, TST-062 | REQ-090/093; UC-017; TST-059/062 |
| FS-03 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-059 | REQ-090; UC-017; TST-059 |
| FS-04 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-049, TST-059, TST-068 | REQ-080/090/099; UC-017/022; TST-049/059/068 |
| DET-01 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-062 | REQ-093; UC-025; TST-062 |
| DET-02 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-062, TST-071 | REQ-093/102; UC-025; TST-062/071 |
| DET-03 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-059, TST-062, TST-063 | REQ-090/093/094; UC-017/021; TST-059/062/063 |
| CI-01 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-050, TST-064, TST-065 | REQ-081/095/096; UC-021; TST-050/064/065 |
| CI-02 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-064, TST-065 | REQ-095/096; UC-021/025; TST-064/065 |
| CI-03 | [m3-output-publication.md](../architecture/m3-output-publication.md) | TST-063, TST-064, TST-065, TST-066 | REQ-094–098; UC-021/025; TST-063–066; mandatory separate BASE-05/TST-075 |
| QA-01 | [m3-quality.md](../verification/m3-quality.md) | TST-060 | REQ-091/098; UC-018/022–025; TST-060; mandatory separate BASE-04/TST-074 |
| QA-02 | [m3-quality.md](../verification/m3-quality.md) | TST-053, TST-060 | REQ-084/091; UC-018/019; TST-053/060 |
| QA-03 | [m3-quality.md](../verification/m3-quality.md) | TST-061, TST-062, TST-067 | REQ-092/093/098; UC-019/025; TST-061/062/067 |
| QA-04 | [m3-quality.md](../verification/m3-quality.md) | TST-059, TST-061 | REQ-090/092; UC-017/019; TST-059/061 |
| QA-05 | [m3-quality.md](../verification/m3-quality.md) | TST-057, TST-070 | REQ-088/101; UC-023; TST-057/070 |
| QA-06 | [m3-quality.md](../verification/m3-quality.md) | TST-068, TST-070 | REQ-099/101; UC-022/023; TST-068/070 |
| QA-07 | [m3-quality.md](../verification/m3-quality.md) | TST-067 | REQ-098; UC-025; TST-067 |
| WS-01 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-035, TST-063, TST-068 | REQ-066/094/099; UC-022; TST-035/063/068 |
| WS-02 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-056, TST-068 | REQ-087/099; UC-017/022; TST-056/068 |
| WS-03 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-068, TST-071 | REQ-099/102; UC-022; TST-068/071 |
| WS-04 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-069, TST-070, TST-072 | REQ-100/101/103; UC-023/024; TST-069/070/072 |
| WS-05 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-070 | REQ-101; UC-023; TST-070 |
| WS-06 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-070 | REQ-101; UC-023; TST-070 |
| WS-07 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-069, TST-070 | REQ-100/101; UC-023; TST-069/070 |
| WS-08 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-070 | REQ-101; UC-023; TST-070 |
| WS-09 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-070 | REQ-101; UC-023; TST-070 |
| WS-10 | [m3-workspace-identity.md](../architecture/m3-workspace-identity.md) | TST-035, TST-069, TST-072 | REQ-066/100/103; UC-023/024; TST-035/069/072 |
| CT-01 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-071 | REQ-102; UC-023; TST-071 |
| CT-02 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-069, TST-071 | REQ-100/102; UC-023; TST-069/071 |
| CT-03 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-046, TST-047, TST-071 | REQ-077/078/102; UC-020/023; TST-046/047/071 |
| CT-04 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-045, TST-071 | REQ-076/102; UC-020/023; TST-045/071 |
| CT-05 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-068, TST-071 | REQ-099/102; UC-022/023; TST-068/071 |
| CT-06 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-062, TST-071 | REQ-093/102; UC-025; TST-062/071 |
| FB-01 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-035, TST-069, TST-072 | REQ-066/100/103; UC-023/024; TST-035/069/072 |
| FB-02 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-070, TST-072 | REQ-101/103; UC-024; TST-070/072 |
| FB-03 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-072 | REQ-103; UC-024; TST-072 |
| FB-04 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-057, TST-058, TST-072 | REQ-088/089/103; UC-024; TST-057/058/072 |
| FB-05 | [m3-context-feedback.md](../architecture/m3-context-feedback.md) | TST-071, TST-072 | REQ-102/103; UC-024; TST-071/072 |
| BASE-01 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-034, TST-066 | REQ-065/097; UC-018/025; CMP-007/008/010; TST-034/066 |
| BASE-02 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-054, TST-055 | REQ-085/086; UC-017; CMP-007; TST-054/055 |
| BASE-03 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-073 | REQ-085/086/098; UC-017/025; CMP-007/010; TST-073 |
| BASE-04 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-074 | REQ-091/098; UC-018/025; CMP-008/009/010; TST-074 |
| BASE-05 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-075 | REQ-095/096/098; UC-021/025; CMP-010; TST-075 |
| BASE-06 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-067 | REQ-097/098; UC-025; CMP-010; TST-067 |
| BASE-07 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-037, TST-050, TST-065, TST-066 | REQ-068/081/096/097; UC-025; CMP-003/004/007/010; TST-037/050/065/066 |
| BASE-08 | [m3-acceptance-matrix.md](../verification/m3-acceptance-matrix.md) | TST-069, TST-072 | REQ-100/103; UC-023/024; CMP-009; TST-069/072 |

## Supplementary independent criteria

| ID | Subject | Fixture and independent expected result | Trace |
| --- | --- | --- | --- |
| BASE-01 | Architecture read-only | Use ten-type fixture and execute every consultation action; hash source files/config and Git state before/after, exact equality; no edit/approve/assessment controls. | REQ-065/097; UC-018/025; CMP-007/008/010; TST-034/066 |
| BASE-02 | Package runtime | Install candidate wheel with Python only, no Node/npm or external network; build all fixtures and load local assets; no missing runtime assets or remote requests. | REQ-085/086; UC-017; CMP-007; TST-054/055 |
| BASE-03 | Dependency and hosting review (manual) | Inspect pinned build inputs, license/security/maintenance/accessibility evaluation, loopback serving documentation and no runtime external dependencies. Record each dependency and disposition; no unreviewed required dependency. | REQ-085/086/098; UC-017/025; CMP-007/010; TST-073 |
| BASE-04 | Manual accessibility | Manually complete the critical consultation/review/import flows with real keyboard and representative assistive technology/devices: every action reachable, focus visible/restored, no trap, status/error announced; verify QA-02 device/reflow behavior. Record applicable criterion and observed result individually, including exception approval. Independent of automated QA-01. | REQ-091/098; UC-018/025; CMP-008/009/010; TST-074 |
| BASE-05 | Manual CI and publication | Manually inspect immutable dependency/action pins, review/privileged permissions and least privilege, exact accepted source revision, generator version and wheel digest, manifest/content fingerprints, resources, audience and target authorization, deployment ordering, and isolated rehearsal evidence. Apply the same gate to release and non-release baselines. Deny publication without separate exact-payload authorization. Separate from automated CI-03. | REQ-095/096/098; UC-021/025; CMP-010; TST-075 |
| BASE-06 | Manual governance | Check exact commit IDs, independent reviewer records, approvals, skips and deviations at each phase; missing authorization blocks next phase; no unexecuted tests marked passed. | REQ-097/098; UC-025; CMP-010; TST-067 |
| BASE-07 | Historical self-hosting | Pinned released M2 reference v0.2.0: 57 warning-level APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE violations, no waivers, integrity valid, complete evaluation, non_compliant, exit0. Compare historical fixture unchanged; candidate corrected baseline may add draft-only records; compare exact same input between candidate and M2, never edit approved lifecycle links to clear warnings. | REQ-068/081/096/097; UC-025; CMP-003/004/007/010; TST-037/050/065/066 |
| BASE-08 | Review explorer | Import two contributors with distinct annotation types and targets; search/filter by contributor, package, target, type, priority, progress and context, group one selected revision; exact membership and original IDs preserved; archive/restore/delete affect only personal records. | REQ-100/103; UC-023/024; CMP-009; TST-069/072 |

## Complementary decision trace

| Decision | Criteria |
| --- | --- |
| M3-D40 | SEC-01/06/07 |
| M3-D41 | WS-01/02 |
| M3-D42 | CFG-A01–09 |
| M3-D43 | BLD-A01–08; CI-01/02 |
| M3-D44 | FS-01–04; BLD-A05 |
| M3-D45 | SEC-02–05 |
| M3-D46 | UI-01–03; ST-A06 |
| M3-D47 | UI-04–09 |
| M3-D48 | QA-01–07 |
| M3-D49 | WS-03–09 |
| M3-D50 | CT-01–06 |
| M3-D51 | FB-01–05; R2-43/44 |
| M3-D52 | R2-01–03 |
| M3-D53 | R2-41–43 |

All second-correction refinements have their own independently observable expected result and typed requirement/test links; neither an umbrella pass nor an index alone substitutes for these results. D01–D39 retain their original requirement/test mapping in m3-traceability.md. Each criterion has independent expected results, and is separately dispositioned in acceptance evidence. An umbrella test passes only when every applicable linked criterion passes and required manual evidence exists; missing/failed/skipped criteria are not passes. Review shall identify any unallocated obligation or criterion before approval.
