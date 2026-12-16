# M3.6 — Specification validation evidence

Status: deterministic validation of a proposal. It approves nothing and is not implementation verification.

## Identity

| Item | Value |
| --- | --- |
| Baseline `main` | `9788c75d4c1dee83bbcc9f46b94b5031fe6ee8c5` |
| Branch merge used as validation base | `e940683` (same canonical artifacts and configuration as `main`) |
| Specification patch | `docs/planning/m3-6-specification.patch`, SHA-256 `599a64f8e0ed9db28c65225dd5ec9691967258b09987b852f23c19227b41ee78` |
| Tree of `e940683` with the patch applied | `ee2e8f6763201353bd2d2e4ccb96f20c8196013d` |
| Tool | ReqSpindle 0.5.3, installed in the local virtual environment. Its package matches `src/reqspindle`, apart from the packaged `schemas` directory |
| Environment | macOS, 2026-12-16 |

The patch changes only requirements, acceptance definitions and two architecture documents. Canonical files on the branch are not modified.

## Reproduce

In a clean checkout of the candidate:

```bash
git apply docs/planning/m3-6-specification.patch
reqspindle validate --project . --format json
reqspindle policies --project . --format json
reqspindle traceability --project . --matrix requirement-to-test --coverage --format json
```

The stated tree hash applies to `e940683` plus the patch; the candidate also contains the proposal documents.

## Results

| Measure | Baseline | Proposed (new artifacts draft) | Simulation (new artifacts approved) |
| --- | --- | --- | --- |
| Exit codes: validate, policies, traceability | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| Diagnostics | none | none | none |
| Assessed requirements, covered | 266, 266 | 266, 266 | 267, 267 |
| Requirements excluded as draft | 35 | 36 | 35 |
| Coverage | 100 % | 100 % | 100 % |

The simulation was run in a temporary copy only.

- **Diagnostic identities:** both sets are empty, so none is added or removed.
- **Policy results:** the effective policy output is identical between baseline and proposed.
- **Artifacts:** 635 to 637. Added: RSP-REQ-355, RSP-TST-333. Removed: none. Status changes to existing artifacts: none.
- **Relationships:** none removed. Added: REQ-355 `derives_from` RSP-REQ-153, `addresses` RSP-UC-018 and RSP-UC-020, `allocated_to` RSP-CMP-008; TST-333 `verifies` RSP-REQ-355.
- **Project Documents:** `main` moved the configuration from 0.2 to 0.5 with three declared process documents. The patch changes neither the configuration nor those documents.

Coverage reports definition links, not executed tests.

## Proposed approval scope

| Artifacts | Transition on G1 approval |
| --- | --- |
| RSP-REQ-355, RSP-TST-333 | draft → approved |
| RSP-REQ-119, 153, 159, 161, 164, 167, 170, 181, 185, 349, 352 | approved; renewed approval of the amended text |
| RSP-TST-038, 123, 124, 128, 129, 132, 135, 137, 140, 142, 146, 327, 329 | approved; renewed approval of the amended text |

G2 scope additionally covers the design and verification plan and the changes to `docs/architecture/m3-4-documents.md` and `docs/architecture/m3-portal.md`. No other artifact changes state.
