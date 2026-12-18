# M3.8 — G2 readiness assessment and approved-specification validation

Date: 2026-12-18. Assessed revision: `af33cddf68f2f444e6e4a62675ab3eb51216a67e`, branch `work-m3.8`. [G1 owner approval and applied specification](m3-8-g1-approval.md). Source: Codex feasibility assessment supplied by the owner; validation report inspected directly. This is the compact G2 assessment of the existing [M3.8 decisions D01–D04](../planning/m3-8-decisions.md), not a new independent review or implementation authorization.

## Design readiness and retained verification obligations

| Obligation | Bounded design approach and verification focus |
| --- | --- |
| REQ-090 / TST-059, 233, 283: safe regeneration | Reuse the protected-parent lock and exact manifest, proof and inventory verification. Verify the new tree before activation, recheck the old tree under the lock, and retain a backup until activation succeeds. On restoration failure, report the backup location and fail the command. Confirm confinement, staging exclusion from source collection and Git provenance, and safe activation when the configured temporary directory is on another filesystem. |
| REQ-356 / TST-334: input monitoring | Reuse confined discovery for standalone and federated sources, declared documents, authorized resources, applicable configuration and displayed Git provenance. Poll relevant changes, coalesce bursts and serialize builds. Compare input state across each build so edits occurring during generation schedule a follow-up. Preserve source access constraints and handle unavailable sources/configuration changes. |
| REQ-356 / TST-335: loopback serving and refresh | Serve verified files from private service-owned storage over loopback. A preview-only status endpoint can drive refresh at the current URL and show stale/unavailable states. Reuse existing frontend bootstrap digest and generation ID checks. Verify activation races in Chrome, particularly the fixed `portal.json` URL across generations. Preserve static ordinary hosting and existing publication authority. |

These are code-dependent feasibility conclusions and implementation/verification obligations, not claims that the behavior has been implemented or tested. The independent G2 reviewer should assess whether any material issue must be resolved before implementation; routine details may be delegated to Codex within the G1 specification. No additional feature, dependency, incremental generator, persistent recovery journal or unrelated scope is proposed.

## Deterministic validation of the approved specification

Codex reported building the v0.5.6 wheel from the exact clean branch and validating it using the actual repository configuration 0.5 on macOS, Python 3.11.7. The supplied generated JSON report was read directly, and the following fields were verified:

| Indicator | Observed value |
| --- | --- |
| Tool version | 0.5.6 |
| Source key / full commit | reqspindle / `af33cddf68f2f444e6e4a62675ab3eb51216a67e` |
| Workspace | clean |
| Status | success |
| Collected files / artifacts | 51 / 643 |
| Errors / warnings / infos / waived | 0 / 0 / 0 / 0 |
| Integrity / policy compliance | valid / compliant |
| Evaluation / diagnostic completeness | complete / complete |
| Detected / exported / omitted diagnostics | 0 / 0 / 0 |
| Diagnostic identity set | empty |
| Assessed direct test definition coverage | 268/268 (100%) |
| Raw validation report SHA-256 | `959f5fe2b01eb5223843a45a888c7c559a23633ba35d4e979bc8102508a69c9d` |

This closes the exact-revision, current-tool/config validation limitation recorded in the G1 approval. The environment and wheel build provenance are as reported by Codex; the report itself independently confirms tool version, source commit, clean workspace and validation outcomes. This compact record summarizes the generated output; no generated report was manually modified.

## Remaining authorization

Codex assessed M3.8 as ready for independent G2 review without a separate detailed architecture or implementation prototype. No product implementation has begun and the product acceptance tests and applicable regressions remain pending. Independently review the existing decisions, the code-dependent feasibility assessment and retained verification obligations; then obtain recorded human G2 design approval and explicit implementation authorization. No artifact status change, independent verdict, G3 acceptance, integration, release or publication authorization is inferred from this assessment.
