# M3.6 — Applied specification and baseline validation

**Disposition: APPROVED_SPECIFICATION_APPLIED_AND_VALIDATED**

Authority: [combined G1/G2 owner approval](m3-6-g1-g2-approval.md), recorded at `ff4131511560c178c0d8e67fcef7c01dcc2c1efe`, for the proposal reviewed at `3c363a8f812795ebc519171716618be60cee0381`.

## Applied changes

- The [specification patch](../planning/m3-6-specification.patch) (SHA-256 `599a64f8e0ed9db28c65225dd5ec9691967258b09987b852f23c19227b41ee78`, checked before application) was applied unchanged with `git apply`.
- Actual transitions: RSP-REQ-355 and RSP-TST-333 draft → approved (the only edit beyond the patch: their `status` field).
- Renewed approval of amended text, status unchanged (approved): RSP-REQ-119, 153, 159, 161, 164, 167, 170, 181, 185, 349, 352; RSP-TST-038, 123, 124, 128, 129, 132, 135, 137, 140, 142, 146, 327, 329.
- Architecture amendments applied as patched: `docs/architecture/m3-4-documents.md`, `docs/architecture/m3-portal.md`.
- No other artifact status, relationship or definition changed. The resulting revision is the commit that adds this record.

## Validation

Environment: macOS 27.2 arm64, project `.venv` Python 3.11.7, ReqSpindle 0.5.3 (installed), 2026-12-16, on the staged tree of this commit.

| Command | Result |
| --- | --- |
| `reqspindle validate --project .` | Exit 0. 46 files, 637 artifacts, 0 errors, 0 warnings, 0 infos, 0 waived; integrity valid, compliant; diagnostics complete, 0 detected. |
| `reqspindle policies --project . --format json` | Exit 0. |
| `reqspindle traceability --project . --matrix requirement-to-test --coverage --format json` | Exit 0. Assessed 267, covered 267 (100.00 %); excluded 35 draft, 3 obsolete. |

The results equal the "simulation (new artifacts approved)" column of the [specification validation evidence](../verification/m3-6-specification-validation.md): the diagnostic identity set is empty in both, 637 artifacts, 267/267 coverage, 35 drafts. Coverage reports definition links, not executed tests. No implementation is verified by this record.
