# ReqSpindle M5 draft for independent specification review

Draft based on `work-m5` at `bd9f5ff7607b858eba397aa8113e6783f0072f5d`. The [approved functional decision register](../planning/m5-decisions.md) authorizes this specification draft. The next gate is independent specification review, then attributable owner approval of the reviewed artifact versions and scoped transitions. Implementation authorization, acceptance, release and publication require separate decisions.

## Inventory

| Artifact | Scope |
| --- | --- |
| [Detailed requirements](../requirements/m5.yaml) | RSP-REQ-255–301, 47 draft requirements with typed derivation from RSP-REQ-028–030, addresses, allocations and targeted mitigations |
| [Acceptance definitions](../../tests/acceptance/m5.yaml) | RSP-TST-244–290, 47 draft test definitions with direct coverage of each detailed requirement and additional direct verification of the three parents |
| [Federation contracts](../architecture/m5-federation.md), [ADR-013](../decisions/adr-013-federated-collection.md) | Proposed scoped evaluation, source ownership, confidentiality, authoritative handoff and publication semantics |
| [Compatibility proposal](../architecture/m5-compatibility.md), [acceptance oracles](../verification/m5-acceptance-oracles.md) | Released applicability boundaries and synthetic inputs with specific outcomes |

The configured artifact inventory at the branch baseline reached REQ-254, TST-243 and ADR-012 in the affected bands. The draft allocates sequentially after those ranges. The three milestone parents remain draft. REQ-028 already covers the independent checkout collection goal, REQ-029 resolves typed edges and collisions, and REQ-030 is the provenance obligation. RSP-UC-006 frames the integrator's goal. Existing local/CI, diagnostic, matrix, consultation and portal publication use cases support the added scopes through typed links. RSP-UC-010 retains its release-baseline scope, and M5 publication uses RSP-UC-021 without requiring a product release.

Reuse CMP-001–004 and CMP-007/008/010 and the IFC-001–003/005 boundaries. CMP-006 gains no baseline reconstruction behavior. Neither the verification assessment component nor the personal workspace interfaces gain scope. Risk links address collisions (RSK-001), input safety (RSK-003), projection drift (RSK-004), output writes (RSK-007), authorization (RSK-008) and misleading incomplete information (RSK-009). These are proposed mitigations, with effectiveness subject to verification. No existing artifact records, lifecycle states or policies change.

Scope excludes hierarchical systems engineering, ApiScale adoption, verification evidence assessment, historical baseline reconstruction and automatic Git management. The synthetic scenario covers AC01–AC17 as follows.

| Acceptance theme | Test definitions (RSP-TST) |
| --- | --- |
| AC01 Independent collection | 245–248 |
| AC02 Typed links and incoming references | 254–256 |
| AC03 Duplicate IDs and ownership | 250–252 |
| AC04 Namespace transfer | 253 |
| AC05 Independent source validation | 257 |
| AC06 Missing versus external | 258/259 |
| AC07 Independent Git provenance | 260/261 |
| AC08 Incomplete collection | 262/263/277/280 |
| AC09 Source policies and waivers | 264–266/270 |
| AC10 Local ID discovery | 267 |
| AC11 CLI consultation | 269/271/288 |
| AC12 Unified portal | 272/273/289/290 |
| AC13 Source-local portal | 274 |
| AC14 Cross-source coverage | 275–279 |
| AC15 Publication conditions | 281/282 |
| AC16 Compatibility | 244/268/285/286 |
| AC17 Safety, resource bounds and determinism | 247–249/283/284 |

## Targeted specification review correction

Independent review verdict **CORRECTIONS_REQUIRED** at `125c4f90b37313095690ece0eadce184920b2d1b`. This draft addresses the findings below and awaits targeted independent re-review. M5-D01–D16 remain the functional inputs.

| Finding | Disposition and trace |
| --- | --- |
| M5-SPEC-F01 | Addressed. Exact restitution matrix and M4 clause-level transition. REQ-299 and TST-288 cover successful authoritative/scoped results, qualified failures and transport interruption. |
| M5-SPEC-F02 | Addressed. Source-local link templates and allowlists, federation presentation/output/publication settings. REQ-300/301 and TST-289/290 exercise separate hosts, allowlists and confined origin. |
| M5-SPEC-F03 | Addressed. Exact consumed configuration digest is required in authorization, independent of Git membership, with separate portable generation identity. REQ-293/295 and TST-282/284. |
| F04 | Addressed. Fixed filename and exclusive context disallow the federation directory itself as a declared source. REQ-255 and TST-244. |
| F05 | Addressed. Direct test-ID CLI selection reaches requirements across sources and preserves cross-source targets under a source filter. REQ-282 and TST-271. |
| F06 | Addressed. Unknown endpoint-dependent intrinsic applicability precedes off. A known true intrinsic gate permits off to short circuit the condition. REQ-275 and TST-264. |
| F07 | Addressed. Context-free rules 0.3 discovery and exact-version standalone report vocabularies have independent cardinalities. REQ-297 and TST-286. |

## Review decisions

No additional material functional decision was identified as a prerequisite to independent review. The draft proposes config 0.4 with explicit contexts, repeatable CLI source filters, strict root overlap and redirection rejection, conservative policy evaluability, and version transitions for changed output families. The official gate retains publication policy choices while requiring completeness and all-source cleanliness for federation, plus separate human baseline acceptance and publication authorization. These are reviewable choices subject to formal specification approval, including approval of each scoped supersession. Exact schemas and diagnostic code spellings, fixtures and executable procedures belong to later authorized design and verification.

## Approved decision to proposed requirement mapping

All numeric entries refer to `RSP-REQ` IDs. The test mapping below is independent of decision numbering.

| Approved decision | Requirement IDs |
| --- | --- |
| M5-D01 | 255, 256, 265, 266 |
| M5-D02 | 257, 258, 259, 260, 294 |
| M5-D03 | 261, 262 |
| M5-D04 | 261, 262, 263, 264 |
| M5-D05 | 265, 266, 267 |
| M5-D06 | 268, 269, 270, 275 |
| M5-D07 | 259, 271, 272, 295 |
| M5-D08 | 270, 272, 273, 274, 275, 288, 291 |
| M5-D09 | 256, 275, 276, 277, 281 |
| M5-D10 | 278 |
| M5-D11 | 255, 268, 274, 278, 279, 280, 281, 282, 299 |
| M5-D12 | 264, 267, 272, 283, 284, 285, 300, 301 |
| M5-D13 | 282, 285, 286, 287, 288, 289, 290, 299 |
| M5-D14 | 285, 291, 292, 293, 294, 295 |
| M5-D15 | 255, 278, 290, 296, 297 |
| M5-D16 | 258, 260, 294, 295, 298, 299, 300, 301 |

## Requirement to acceptance definition mapping

| Detailed requirement | Acceptance test | Observable obligation | Direct parent links |
| --- | --- | --- | --- |
| RSP-REQ-255 | RSP-TST-244 | Explicit contexts | — |
| RSP-REQ-256 | RSP-TST-245 | Source-owned configuration | — |
| RSP-REQ-257 | RSP-TST-246 | Declared source locations | RSP-REQ-028 |
| RSP-REQ-258 | RSP-TST-247 | Independent root admission | — |
| RSP-REQ-259 | RSP-TST-248 | Read-only collection | — |
| RSP-REQ-260 | RSP-TST-249 | Federated input confinement | — |
| RSP-REQ-261 | RSP-TST-250 | Exclusive namespace ownership | — |
| RSP-REQ-262 | RSP-TST-251 | Declaration ownership | — |
| RSP-REQ-263 | RSP-TST-252 | Global ID uniqueness | RSP-REQ-029 |
| RSP-REQ-264 | RSP-TST-253 | Stable artifact identity | — |
| RSP-REQ-265 | RSP-TST-254 | Cross-source typed resolution | RSP-REQ-029 |
| RSP-REQ-266 | RSP-TST-255 | Derived incoming references | — |
| RSP-REQ-267 | RSP-TST-256 | Derived source dependencies | — |
| RSP-REQ-268 | RSP-TST-257 | Source-local validation | — |
| RSP-REQ-269 | RSP-TST-258 | Target availability | — |
| RSP-REQ-270 | RSP-TST-259 | Definite integrity findings | — |
| RSP-REQ-271 | RSP-TST-260 | Independent Git selection | — |
| RSP-REQ-272 | RSP-TST-261 | Source provenance | RSP-REQ-030 |
| RSP-REQ-273 | RSP-TST-262 | Incomplete collection continuation | — |
| RSP-REQ-274 | RSP-TST-263 | Global outcome precedence | — |
| RSP-REQ-275 | RSP-TST-264 | Policy evaluability | — |
| RSP-REQ-276 | RSP-TST-265 | Policy attribution | — |
| RSP-REQ-277 | RSP-TST-266 | Waiver ownership and hygiene | — |
| RSP-REQ-278 | RSP-TST-267 | Local next-id | — |
| RSP-REQ-279 | RSP-TST-268 | Local init | — |
| RSP-REQ-280 | RSP-TST-269 | Validation source filter | — |
| RSP-REQ-281 | RSP-TST-270 | Policy settings discovery | — |
| RSP-REQ-282 | RSP-TST-271 | Federated CLI query | — |
| RSP-REQ-283 | RSP-TST-272 | Unified static portal | — |
| RSP-REQ-284 | RSP-TST-273 | Portal source presentation | — |
| RSP-REQ-285 | RSP-TST-274 | Source-local portal | — |
| RSP-REQ-286 | RSP-TST-275 | Authoritative federated coverage | — |
| RSP-REQ-287 | RSP-TST-276 | Source-scoped coverage | — |
| RSP-REQ-288 | RSP-TST-277 | Unavailable global coverage | — |
| RSP-REQ-289 | RSP-TST-278 | Source-pair verification matrix | — |
| RSP-REQ-290 | RSP-TST-279 | Federated traceability exports | — |
| RSP-REQ-291 | RSP-TST-280 | Diagnostic-only federation output | — |
| RSP-REQ-292 | RSP-TST-281 | Official publication eligibility | — |
| RSP-REQ-293 | RSP-TST-282 | Publication authorization | — |
| RSP-REQ-294 | RSP-TST-283 | Federated output confinement | — |
| RSP-REQ-295 | RSP-TST-284 | Deterministic source provenance | — |
| RSP-REQ-296 | RSP-TST-285 | Standalone compatibility | — |
| RSP-REQ-297 | RSP-TST-286 | Versioned output compatibility | — |
| RSP-REQ-298 | RSP-TST-287 | Federation user documentation | — |
| RSP-REQ-299 | RSP-TST-288 | Traceability restitution | — |
| RSP-REQ-300 | RSP-TST-289 | Source-owned committed links | — |
| RSP-REQ-301 | RSP-TST-290 | Source-owned resource authorization | — |

## Initial draft engineering collection validation

On Codex Cloud Linux x86_64 with Python 3.12.14, installed ReqSpindle 0.4.0 in an isolated virtual environment. Verified the remote tag `v0.4.0` peels to `c49e03b7f28cfd133aa9cf4b1ed8017d93e5275b` and that the validator source, packaging and schemas are identical at the M5 input revision. Ran `reqspindle --version` and `reqspindle validate --project <ordinary-clone> --format json` on the clean input revision and again with the three new engineering artifact files in the same clone. The comparison used the released standalone engineering config.

| Snapshot | Exit | Files | Records | Integrity and evaluation | Diagnostic identities |
| --- | ---: | ---: | ---: | --- | --- |
| Clean `bd9f5ff7607b858eba397aa8113e6783f0072f5d` | 0 | 32 | 504 | Valid, complete, compliant | None |
| Same revision with draft requirements, tests and ADR | 0 | 35 | 593 | Valid, complete, compliant | None |

Compared diagnostic identities as multisets using explicit rule identities when present and code, artifact and canonical logical locations otherwise. Introduced, removed and retained sets were all empty. No diagnostics were omitted. The 504 existing records matched exactly by ID and content. Effective policies and waivers matched. Approved direct coverage remained 199/199. The 44 new draft requirements have 44 direct draft acceptance definitions. Four additional verifies links cover all three draft parents, for 48 links total. This structural coverage does not count towards approved M4 coverage or establish execution results.

The released validator checks the engineering collection and typed links. Proposed M5 behavior and schemas await later verification. No software or browser acceptance tests were run in this specification phase.

## Targeted correction engineering validation

Ran the installed ReqSpindle 0.4.0 validator on Codex Cloud Linux x86_64 with Python 3.12.14. Used an ordinary clone of the reviewed revision and the same clone with the corrected engineering artifact files. The command was `reqspindle validate --project <ordinary-clone> --format json`.

| Snapshot | Exit | Files | Records | Integrity and evaluation | Diagnostic identities |
| --- | ---: | ---: | ---: | --- | --- |
| Clean `125c4f90b37313095690ece0eadce184920b2d1b` | 0 | 35 | 593 | Valid, complete, compliant | None |
| Reviewed revision with corrected requirements and test definitions | 0 | 35 | 599 | Valid, complete, compliant | None |

Compared diagnostic multisets by explicit rule identity or code, artifact and canonical logical locations. No identities were introduced, removed or retained, and no diagnostics were omitted. Effective policies, waivers and approved direct coverage (199/199) are unchanged. The record delta is six added and eleven revised draft records. All 47 detailed requirements and all three parent requirements have direct draft acceptance definitions, with 51 typed verifies links. The acceptance scenarios remain unexecuted.
