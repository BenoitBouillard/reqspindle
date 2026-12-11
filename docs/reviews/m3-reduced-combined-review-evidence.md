# Reduced M3 combined independent review evidence

This is static review evidence for `477a28593ab79173813ae4127bf715d5a34227a2`. The released-tool JSON is previously collected evidence for the unchanged engineering inputs at parent `893eac15d9de1cd151ecd72bbd5d7747ccea2831`. Its Git provenance identifies that parent, so bytes are not asserted to match a fresh run on the review candidate. Direct Git transport in the review environment failed to connect to the configured proxy. The review used GitHub's pinned commit, tree and contents endpoints. No new released-tool execution or M3 acceptance run is claimed.

| Independent check | Observed result |
| --- | --- |
| Candidate and specification ancestry | Candidate has the specification as its sole parent. The delta contains the revised plan and five evidence files. |
| M2 to candidate tree comparison | Identical objects for `src`, `schemas`, `.github`, `reqspindle.yaml`, `pyproject.toml`, `setup.py`, and `MANIFEST.in`. |
| Owner disposition versus engineering records | Exact active set of 36 retained and 30 simplified requirements. All 27 deferred requirements are draft and lack an M3 milestone. |
| Active case and plan coverage | 23 distinct cases, 21 automated and 2 manual. 66 active verifies edges, one per active requirement, with zero out-of-scope targets. Plan increments contain 4, 9, 6 and 4 cases with no omissions or duplicates. |
| Archive byte verification | `sha256sum -c outputs.sha256` returned OK for validate.json, policies.json and rules.json. |
| Independent structural schemas | Draft 2020-12 validation against the released M2 offline schema registry accepted all three payloads. This check evaluated structural schemas. |
| Validation evidence | Status success, valid integrity, noncompliant policy, both completeness flags true. 339 artifacts in 23 files, 825 resolved edges counted from the graph, 86 detected and exported, zero omitted, zero errors and zero waivers. |
| Installed catalogue/settings evidence | 43 rule definitions; effective settings in policies output exactly match validation. |
| Approved and reduced result comparison | 339 artifact IDs preserved; all 68 approved-baseline diagnostic records unchanged; 18 new warning identities. |

[Reviewed baseline reports and checksums](../verification/m3/reduced-baseline-893eac1/) · [Approved M3 validation report](../planning/m3-implementation/evidence/approved-validate-first.json)

## Added diagnostics relative to the original approved M3 report

Compared complete diagnostic records keyed by released diagnostic identity. For every extra record, looked up the source and target by ID in both normalized graphs and checked that the revised source owns the corresponding typed edge. The revised source is approved in every row, and every target moved from approved to in review. Severity is warning and outcome is violated for every row. The original approved baseline contains 68 warnings. The older released M2 self-hosting baseline has 57, a different comparison population.

| Rule | Source | Edge | Target |
| --- | --- | --- | --- |
| `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` | RSP-REQ-083 | `addresses` | RSP-UC-017 |
| `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` | RSP-REQ-084 | `addresses` | RSP-UC-017 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-105 | `derives_from` | RSP-REQ-080 |
| `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` | RSP-REQ-105 | `addresses` | RSP-UC-017 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-106 | `derives_from` | RSP-REQ-082 |
| `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` | RSP-REQ-106 | `addresses` | RSP-UC-017 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-107 | `derives_from` | RSP-REQ-081 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-111 | `derives_from` | RSP-REQ-089 |
| `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` | RSP-REQ-111 | `addresses` | RSP-UC-017 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-112 | `derives_from` | RSP-REQ-089 |
| `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` | RSP-REQ-112 | `addresses` | RSP-UC-017 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-113 | `derives_from` | RSP-REQ-089 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-121 | `derives_from` | RSP-REQ-070 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-128 | `derives_from` | RSP-REQ-074 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-130 | `derives_from` | RSP-REQ-075 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-131 | `derives_from` | RSP-REQ-076 |
| `APPROVED_REQUIREMENT_FROM_UNAPPROVED` | RSP-REQ-148 | `derives_from` | RSP-REQ-096 |
| `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE` | RSP-REQ-148 | `addresses` | RSP-UC-025 |

## Evidence for implementation reuse

| Source at preserved work checkpoint | Observed seam |
| --- | --- |
| `configuration.py`, `build.py`, `restitution.py`, `portal/input.py` | Common parsing separates portal and engineering config. Evaluation and restitution share authoritative facts, and the handoff is frozen. The old invalid-engineering branch continues toward portal authorization and must terminate under the reduced rule. |
| `portal/destination.py`, `portal/stage_writer.py`, `portal/inventory.py` | Existing ancestry exclusion and exclusive handle-relative writes. The stage writer currently enforces private ownership and permissions. Recovery and activation are coupled to separate historical modules. |
| `portal/static.py`, `portal/render.py`, `portal/identity.py`, `frontend/src/bootstrap.ts` | Jinja2 autoescaping, packaged CSS, relative paths, canonical routes, and versioned browser data are present. Workspace navigation and media emission are visible in the static renderer and must be excluded from the revised product. |
| `build_result.py`, `transport.py`, `.github/workflows/m3-checkpoint.yml` | Result staging and fail-closed delivery are reusable. The checkpoint workflow pins Node and exercises old workspace tooling. It is not evidence that the revised wheel or publication contract passes. |

[Preserved implementation checkpoint](https://github.com/BenoitBouillard/reqspindle/tree/5395acf031689399ab8772d03ecaad1dbd1b9d69)
