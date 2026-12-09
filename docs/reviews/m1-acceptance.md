# M1 human acceptance

The project owner explicitly accepts M1 based on the [implementation and verification report](m1-implementation-report.md). The decision covers the verified M1 implementation and its documented platform-specific test omissions. Release authorization is a separate decision.

| Reference | Revision or record |
| --- | --- |
| Approved engineering baseline | Annotated tag `baseline-m1` at commit `d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7` |
| Verified implementation | `18bc60c83dcdc1c3d7427ea4d1824112cf8f59e9` |
| Verification documentation update | `a90090686907b2873cb7a08422ddf050132a1f18` |
| Hosted verification | [GitHub Actions run 48282234362, attempt 2](https://github.com/BenoitBouillard/reqspindle/actions/runs/48282234362/attempts/2) |

## Accepted scope and evidence

- Requirements `RSP-REQ-001`–`RSP-REQ-012` and `RSP-REQ-041`–`RSP-REQ-043` were implemented. The applicable accepted decisions are `RSP-ADR-001`, `RSP-ADR-002` and `RSP-ADR-005`. [Requirements](../requirements/requirements.yaml) · [Architecture decisions](../decisions/)
- Acceptance covers the 18 procedures `RSP-TST-001`–`RSP-TST-018`. The report records their execution methods, results and platform applicability. The installed wheel passed verification, and the hosted matrix completed all eight configurations with zero failed tests. Linux and macOS skip the Windows junction fixture. Windows skips the POSIX FIFO and two POSIX mode-bit fixtures. [Acceptance catalogue](../../tests/acceptance/m1.yaml) · [Execution matrix](m1-implementation-report.md#acceptance-execution-matrix)
- Installed-wheel self-validation passed for the complete configured baseline, with 97 artifacts across 12 files and no errors or warnings. Equivalent project roots produced byte-identical successful and unsuccessful JSON reports. [Verification summary](m1-implementation-report.md#verification-summary)
- The approved requirements, ADRs and normative schemas match the tagged baseline. The revisions from the verified implementation through the verification documentation update changed only the implementation report. This acceptance record and the roadmap update are documentation changes. The implementation and CI evidence remain tied to the verified revision above.

## Considerations for later milestones

- The isolated Git projection copies local Git metadata and tracked content to temporary storage. It adds disk usage and I/O. Measure that overhead on larger repositories before expanding collection scope, and preserve the existing filesystem isolation and fail-closed behavior.
- End-to-end resource-limit tests use scaled fixtures. Separate guarded I/O probes exercised 10,000 files, 100 MiB and the first value past each boundary. Carry forward full-scale end-to-end testing as a consideration for larger workloads. [Resource verification](m1-implementation-report.md#remaining-verification)

M2 and later requirements retain their draft status. Integration into `main`, release tagging and package publication are outside this acceptance checkpoint.
