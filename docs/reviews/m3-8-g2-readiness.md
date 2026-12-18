# M3.8 — G2 readiness assessment and approved-specification validation

Date: 2026-12-18. Assessed revision: `af33cddf68f2f444e6e4a62675ab3eb51216a67e`, branch `work-m3.8`. [G1 owner approval and applied specification](m3-8-g1-approval.md). Source: Codex feasibility assessment supplied by the owner; validation report inspected directly. This is the compact G2 assessment of the existing [M3.8 decisions D01–D04](../planning/m3-8-decisions.md), not a new independent review or implementation authorization.

## Design readiness and retained verification obligations

| Obligation | Bounded design approach and verification focus |
| --- | --- |
| REQ-090 / TST-059, 233, 283: safe regeneration | Verify fresh staging against the generator's expected inventory. Admit an existing tree only after the additional layout check below. Recheck the admitted tree under the protected-parent lock before activation and retain a backup until activation succeeds. On restoration failure, report the backup location and fail the command. Confirm confinement, staging exclusion from source collection and Git provenance, and safe activation when the configured temporary directory is on another filesystem. |
| REQ-356 / TST-334: input monitoring | Reuse confined discovery for standalone and federated sources, declared documents, authorized resources, applicable configuration and displayed Git provenance. Poll relevant changes, coalesce bursts and serialize builds. Compare input state across each build so edits occurring during generation schedule a follow-up. Preserve source access constraints and handle unavailable sources/configuration changes. |
| REQ-356 / TST-335: loopback serving and refresh | Serve verified files from private service-owned storage over loopback. A preview-only status endpoint can drive refresh at the current URL and show stale/unavailable states. Reuse existing frontend bootstrap digest and generation ID checks. Verify activation races in Chrome, particularly the fixed `portal.json` URL across generations. Preserve static ordinary hosting and existing publication authority. |

These are code-dependent feasibility conclusions and implementation/verification obligations, not claims that the behavior has been implemented or tested. The independent G2 reviewer should assess whether any material issue must be resolved before implementation; routine details may be delegated to Codex within the G1 specification. No additional feature, dependency, incremental generator, persistent recovery journal or unrelated scope is proposed.

### F-01 — Existing destination admission

The independent review of `f9777fff5c3e256d2571299bbd3d189da84733d6` returned `NOT_READY_FOR_G2` on RSP-REQ-090, RSP-TST-059 and RSP-RSK-007. Its disposable check showed that `verify_staged_inventory()` can accept an unrelated file when the existing manifest supplies matching inventory data. For fresh staging, the generator records the expected entries before readback.

For existing-tree admission, derive the exact expected paths from the recognized layout for the supported manifest and proof formats. Use the layout's fixed files and bundle roles, its page routes and pagination rules applied to validated proof facts, resource routes derived from validated resource records, and data, assembly and traceability paths reached by the existing projection verifier. Derive artifact and document routes from their verified identities. A matching filename pattern, directory prefix or digest alone grants no authority over a path.

Require the derived file set to match the manifest inventory exactly. Require the pinned on-disk tree to contain exactly those files, the manifest itself and their parent directories. Reuse the existing proof, inventory and confinement checks for byte integrity and path identity. Reject unrecognized layouts or any mismatch before moving the destination. After activation, remove only admitted output whose identity still matches the verified backup.

Extend the RSP-TST-059 implementation with an unrelated sentinel in an otherwise valid portal. Add it to the manifest with the correct size and digest and recalculate the content fingerprint. Include a variant using a syntactically valid generated route without a corresponding artifact. Both attempts must exit 2 with `OUTPUT_DESTINATION_REJECTED`, report no verified new generation, and preserve the complete destination byte-for-byte, including the sentinel and amended manifest.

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

F-01 awaits targeted independent closure review. The G1 specification and decisions D01–D04 remain the design basis. Record human G2 design approval and explicit implementation authorization after independent closure, before modifying product code. The product acceptance tests and applicable regressions remain pending.
