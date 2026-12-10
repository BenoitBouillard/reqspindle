> **Historical original M3 verification — not the reduced M3 acceptance gate.** Use the [active acceptance cases](../../tests/acceptance/m3.yaml) marked `milestone: M3` and the [scope reduction](../planning/m3-scope-reduction.md). The following original content is preserved for reference.

# M3 verification — draft, unexecuted

Each decision maps to a draft requirement and draft test case; see [decision register](../planning/m3-decisions.md). The original requirement/test pairs are umbrella references. Independently identified observable criteria are indexed in [m3-acceptance-matrix.md](m3-acceptance-matrix.md); review obligation completeness, not only links. No passing evidence claimed.

| Decision | Requirement | Test | Level |
|---|---|---|---|
| M3-D01 | RSP-REQ-065 | RSP-TST-034 | Acceptance (layered supporting tests required) |
| M3-D02 | RSP-REQ-066 | RSP-TST-035 | Acceptance (layered supporting tests required) |
| M3-D03 | RSP-REQ-067 | RSP-TST-036 | Acceptance (layered supporting tests required) |
| M3-D04 | RSP-REQ-068 | RSP-TST-037 | Acceptance (layered supporting tests required) |
| M3-D05 | RSP-REQ-069 | RSP-TST-038 | Acceptance (layered supporting tests required) |
| M3-D06 | RSP-REQ-070 | RSP-TST-039 | Acceptance (layered supporting tests required) |
| M3-D07 | RSP-REQ-071 | RSP-TST-040 | Acceptance (layered supporting tests required) |
| M3-D08 | RSP-REQ-072 | RSP-TST-041 | Acceptance (layered supporting tests required) |
| M3-D09 | RSP-REQ-073 | RSP-TST-042 | Acceptance (layered supporting tests required) |
| M3-D10 | RSP-REQ-074 | RSP-TST-043 | Acceptance (layered supporting tests required) |
| M3-D11 | RSP-REQ-075 | RSP-TST-044 | Acceptance (layered supporting tests required) |
| M3-D12 | RSP-REQ-076 | RSP-TST-045 | Acceptance (layered supporting tests required) |
| M3-D13 | RSP-REQ-077 | RSP-TST-046 | Acceptance (layered supporting tests required) |
| M3-D14 | RSP-REQ-078 | RSP-TST-047 | Acceptance (layered supporting tests required) |
| M3-D15 | RSP-REQ-079 | RSP-TST-048 | Acceptance (layered supporting tests required) |
| M3-D16 | RSP-REQ-080 | RSP-TST-049 | Acceptance (layered supporting tests required) |
| M3-D17 | RSP-REQ-081 | RSP-TST-050 | Acceptance (layered supporting tests required) |
| M3-D18 | RSP-REQ-082 | RSP-TST-051 | Acceptance (layered supporting tests required) |
| M3-D19 | RSP-REQ-083 | RSP-TST-052 | Acceptance (layered supporting tests required) |
| M3-D20 | RSP-REQ-084 | RSP-TST-053 | Acceptance (layered supporting tests required) |
| M3-D21 | RSP-REQ-085 | RSP-TST-054 | Acceptance (layered supporting tests required) |
| M3-D22 | RSP-REQ-086 | RSP-TST-055 | Acceptance (layered supporting tests required) |
| M3-D23 | RSP-REQ-087 | RSP-TST-056 | Acceptance (layered supporting tests required) |
| M3-D24 | RSP-REQ-088 | RSP-TST-057 | Acceptance (layered supporting tests required) |
| M3-D25 | RSP-REQ-089 | RSP-TST-058 | Acceptance (layered supporting tests required) |
| M3-D26 | RSP-REQ-090 | RSP-TST-059 | Acceptance (layered supporting tests required) |
| M3-D27 | RSP-REQ-091 | RSP-TST-060 | Acceptance (layered supporting tests required) |
| M3-D28 | RSP-REQ-092 | RSP-TST-061 | Acceptance (layered supporting tests required) |
| M3-D29 | RSP-REQ-093 | RSP-TST-062 | Acceptance (layered supporting tests required) |
| M3-D30 | RSP-REQ-094 | RSP-TST-063 | Acceptance (layered supporting tests required) |
| M3-D31 | RSP-REQ-095 | RSP-TST-064 | Acceptance (layered supporting tests required) |
| M3-D32 | RSP-REQ-096 | RSP-TST-065 | Acceptance (layered supporting tests required) |
| M3-D33 | RSP-REQ-097 | RSP-TST-066 | Acceptance (layered supporting tests required) |
| M3-D34 | RSP-REQ-098 | RSP-TST-067 | Acceptance (layered supporting tests required) |
| M3-D35 | RSP-REQ-099 | RSP-TST-068 | Acceptance (layered supporting tests required) |
| M3-D36 | RSP-REQ-100 | RSP-TST-069 | Acceptance (layered supporting tests required) |
| M3-D37 | RSP-REQ-101 | RSP-TST-070 | Acceptance (layered supporting tests required) |
| M3-D38 | RSP-REQ-102 | RSP-TST-071 | Acceptance (layered supporting tests required) |
| M3-D39 | RSP-REQ-103 | RSP-TST-072 | Acceptance (layered supporting tests required) |

Preserve all M1/M2 tests and public contracts. Use isolated PortalInput fixtures, static output checks, installed-wheel CLI tests, browser component/integration/E2E, manual accessibility and independent review. Risk-based Linux/Windows/macOS Python 3.11–3.14 and Chromium/Firefox/WebKit matrix; actual Safari/iOS/Android representative checks, no claim of equivalence to emulation. Reference datasets candidate 100/300, 1000/5000, 10000/50000, 50000/250000 artifacts/edges, within existing input limits for end-to-end; stress isolated generator where needed. Establish measured thresholds and reference environment before implementation authorization; no arbitrary validity limits. Verify malformed/untrusted data, disclosure, storage failures, filesystem recovery, mixed generations, deterministic bytes and CI authorization. Record actual commit, environment, results and unresolved findings. No test executed yet. Independent specification review → human baseline approval → plan review → explicit implementation authorization → implementation verification → independent final review → human acceptance → release/publication.

## Ownership reconciliation — correction lot 1

Original draft umbrella requirements remain in place and are refined by the following detailed requirements. The component allocations in YAML are authoritative for this draft. Existing historical use cases remain unchanged; M3 provenance is single-source UC-018, not multi-source UC-006.

| Umbrella requirement | Detailed requirements | Owners | Acceptance cases |
| --- | --- | --- | --- |
| REQ-016 | REQ-080, 083–086, 090, 093 | CMP-007 | TST-049, 052–055, 059, 062 |
| REQ-017 | REQ-068, 076–078 | CMP-007/008 | TST-037, 045–047 |
| REQ-018 | REQ-069/070 | CMP-007/008 | TST-038/039 |
| REQ-019 | REQ-071–073 | CMP-007/008 | TST-040–042 |
| REQ-020 | REQ-079 | CMP-002/007 | TST-048 |
| REQ-021 | REQ-076 | CMP-004/007/008 | TST-045 |
| REQ-022 | REQ-074/075 | CMP-008 | TST-043/044 |
| REQ-023 | REQ-082, 094–096 | CMP-001/007/010 | TST-051, 063–065 |

The [normalized input contract](../architecture/m3-normalized-input.md) assigns IFC-001–005 producers and consumers and identifies NI-01–07 with independent expected results. CMP-005/006 are future milestone responsibilities, not M3 dependencies. TST-066 shall explicitly reject M3 output that computes evidence applicability, coverage, multi-repository selection or impact conclusions. See the second-correction atomic refinements and independent re-review for obligation-level reconciliation.

## Lot 2 — independently identified configuration, build and status criteria

The [configuration contract](../architecture/m3-configuration.md) defines CFG-A01–09, the [build contract](../architecture/m3-build.md) defines BLD-A01–08, and the [engineering status contract](../architecture/m3-status.md) defines ST-A01–08. Each row specifies inputs, independently expected facts and existing requirement, use case and test references. They are draft acceptance criteria, not executed results. The second-correction criteria add typed atomic refinements and explicit independent fixture oracles; exact executable fixture files remain plan deliverables. Historical warning-only noncompliance must not be changed by modifying historical lifecycle records. Compare equivalent released M2 and candidate M3 engineering inputs; only the explicitly authorized additional config version and new build command differ.

## Lots 3–10 reconciliation

The independent acceptance matrix indexes 94 criteria across the ten detailed contracts and supplemental cases. Existing TST-034–072 reference criterion-level expected oracles; TST-073–075 provide explicit manual dependency/hosting, accessibility/device, and publication/permissions evidence. TST-067 is manual governance review. All remain draft. Complementary D40–D51 trace to the specific criterion groups in the matrix; original D01–D39 remain mapped above. No new authoritative assessment semantics. The independent reviewer must verify completeness against each decision and original finding; the matrix is not a claim that every atomic obligation is independently satisfied.

Verification and approval gates are in [strategy.md](strategy.md). Preserve the pinned warning-only M2 fixture; corrected spec validation results must be recorded separately and may differ in draft artifact counts. No test execution in this correction.

## Second correction — D52/D53 and residual finding trace

[Atomic refinement index](m3-second-correction-criteria.md) maps R2-01–46 to REQ-104–149 and TST-076–121, with an explicit derives_from parent, use case, responsible component, finding/decision reference, independent fixture and expected result per row. Existing 47 requirements and 42 cases remain draft; total 93 M3 requirements, 88 M3 cases and 140 indexed criteria. The initial 94 criteria remain applicable. The second review of 591f376 independently validated the earlier baseline and confirmed unchanged released M1/M2 behavior. That evidence is not evidence for the revised checkout or M3 runtime. The third independent review of 8d2af07 resolved five of the twelve blockers and found no regression in fourteen previous resolutions; this is historical evidence for that SHA. Manual evidence is separate from automated observations; a missing manual obligation cannot be converted to a pass by automated umbrella results.

D52: REQ-104–106, TST-076–078, R2-01–03. D53: REQ-144–146, TST-116–118, R2-41–43. D43/D44 and other cross-cutting refinements remain linked in the atomic index.

## Third correction — targeted residual oracles

Four correction lots refine existing requirements and contracts for SR-012/013/019/020/021, SR2-002, SR-002 and SR-024. No new engineering IDs: 93 requirements, 88 test cases and 140 criterion IDs remain. R2-01/02/04/06/08/09/13/16/18/19/25/27/28/31/32/34–37/39/41/42/44/45 include revised labeled subcases and independently observable results, synchronized in the YAML and [atomic refinement index](m3-second-correction-criteria.md). Each subcase/observation has its own evidence disposition; no umbrella pass covers missing observations. R2-45A self-hosts the exact own-project baseline; R2-45B uses separate released-valid authored execution fixture, not an invented own-project execution. QA-01 and CI-03 are automated observations; BASE-04/TST-074 and BASE-05/TST-075 are mandatory separate manual observations. Fourth independent review shall verify actual semantic coverage and corrections without requiring future runtime evidence. No new validation execution in this correction.

## Fourth correction — remaining oracle alignment

Round 4 independently resolved 24/27 findings at 58fbf01. R2-06F already specifies matching UUID occupied-positive and unidentified occupied-negative/empty-positive controls; the destination contract now explicitly matches those observations. R2-19 (REQ-122/TST-094) separates mathematical unit expressions from admitted product facet-state round trip; R2-28 (REQ-131/TST-103) uses explicit No outcome selector and ordinary A predicate separately; R2-44 (REQ-147/TST-119) binds progress/disposition to explicitly selected independent review records. TST-067 is manual governance evidence review, not direct CI-03/QA-01 execution. No new IDs or typed edges. Exact revised Markdown/YAML oracles are separately dispositioned. Fifth targeted review and validation pending; no new execution evidence claimed.
