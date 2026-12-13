# M3.2 human acceptance and release authorization

On 2026-12-13, the project owner explicitly accepted the verified M3.2 implementation and authorized integration of work-m3.2 into main, publication of v0.3.2, and update of the official portal. The owner's response to the explicit joint acceptance and publication question was:

> Je confirme

## Accepted baselines

| Role | Reference |
| --- | --- |
| Prior accepted runtime | v0.3.1, commit 5d34895ddcc8baf87bba279481fd09f6034d6b5f |
| Approved implementation plan | acac889be34a6227bccdb0193dcf96c476ee9466; [approval](m3-2-implementation-plan-approval.md) |
| Approved M3.2-19 | c8eb0c1789fa77e3827a13b1b1dc6432f37c1a7d; [arbitration](m3-2-19-report-schema-arbitration.md) |
| Approved M3.2-20 engineering baseline | 8c04bbe61668ef04e757eae567e1a05ade09e835; [approval](m3-2-20-approval.md) |
| Accepted implementation candidate (0.3.2rc1) | 8376f454df8fc9ebc78b1aca5202e7b31352ed31 |
| Accepted implementation tree | 1d148cb80c97d5f48d33c1d32a281ba8308295c9 |
| Final evidence revision | 963691d354fb24dbd320a8ad3e49ffc8208db6db |
| Evidence tree | 96e7a7cc0ac4fc83b1a4f5dc95d3b17051a547d5 |

## Accepted scope and evidence

The final independent closure review communicated to the owner concluded READY_FOR_OWNER_ACCEPTANCE. All four findings are closed, and all 28 approved M3.2 requirements conform on the reviewed evidence. The three approved use cases and fourteen draft acceptance definitions retain their identities, relationships and statuses.

- The earlier [I6 verification record](../verification/m3-2-i6-results.md) covers 1,180 Linux passes and two platform-specific skips, 12 Node passes and Chrome portal verification at the earlier implementation revision. The [closure verification record](../verification/m3-2-closure-results.md) documents the corrected candidate, targeted regression and retained evidence with revision-specific attribution.
- The independent closure reviewer reproduced nine targeted passes using Git 2.39.5 and sixteen using Git 2.56.1, including unborn initialization, authorization controls and closed stdout behavior. The reviewer confirmed the installed Quick Start correction and inspected the exact-revision [native run](https://github.com/BenoitBouillard/reqspindle/actions/runs/49037461995): macOS 47 passes and one Windows-only skip; Windows 48 onboarding passes plus one direct next-id junction pass. Native jobs were not independently rerun.
- The reviewer confirmed both distribution SHA-256 hashes against the closure record and byte correspondence of 29 resources and three corrected modules across source, sdist, wheel and installed package. The final evidence revision does not change tested runtime, tests, schemas or build inputs.
- Fresh engineering validation reported 445 artifacts across 28 files, zero errors and 81 existing APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE warnings. Those warnings remain the subject of separate engineering consistency work.
- The [implementation review response](m3-2-implementation-review-response.md) records the corrective dispositions. The final independent closure review was communicated in the owner conversation; this acceptance record summarizes its disposition, not a new independent execution report.

## Residual limitations

The owner accepts the documented limits: advisory-only next-id, concurrent filesystem changes that may escape observation, Git compatibility evidence limited to exercised versions, verification centered on Python 3.12, and portal generation supported on Linux and macOS. Existing asymmetric YAML and report 0.2 schema compatibility remains explicitly documented. No outstanding owner-acceptance exception was identified.

## Release authorization

Integrate the accepted history into main, finalize v0.3.2 version metadata and release notes, build and verify release distributions, create the release tag, publish the GitHub release and update the official portal under the existing publication gate. Preserve the accepted behavior and all approved artifacts; limit post-acceptance changes to release preparation and documentation. Verify the release revision, package identity and actual publication outcomes. Any material change or failed release gate requires resolution before publication; do not silently alter accepted behavior or bypass gates.

This commit records acceptance and authorization only. It does not itself merge, tag, publish or deploy anything.
