# M2 second review resolution (draft)

Reviewed revision 1ba5aa0d3d647dd0b0e5821166b17ffe41b01840; [independent round-two review](https://github.com/BenoitBouillard/reqspindle/blob/6cc85d44df9efd83507ce0578b61493ecc0f4b54/docs/reviews/m2-specification-review-round-2.md). All 21 owner decisions remain unchanged. The eight resolved findings from round two remain subject to regression review. The seven partially resolved findings and new minor finding receive the following proposed corrections; none is declared closed by the author.

| Finding | Correction | Verification |
|---|---|---|
| RV-001 | Explicit TST-005/010/016 successor mapping, ADR-002 deferral, executable harness/cap mapping | TST-030/031/033 |
| RV-002 | Pre-integrity discovery classification, retention and single bounded recovery attempt; fixed recovery diagnostic and transport boundary | TST-028/032 |
| RV-003 | Single-valued full-or-absent rationale/witness, ordered empty-or-longest-prefix reductions without refill, mandatory oversized-core skip and cumulative prefix stop | TST-031 |
| RV-004 | Requirement-typed cycle details and complete-cycle minimum shape; producer semantic joins | TST-024/030 |
| RV-006 | Complete success/invalid per-policy error constraints, exact recovery error difference and fixed operational diagnostic, established provenance | TST-028/029/030 |
| RV-008 | Scoped complete-cycle oracle and exact clipped prefix/count/witness checks | TST-024/031 |
| RV-009 | Reconciled late-failure, declaration, cycle and Unicode expectations; additional concrete boundary and negative fixtures | TST-020–033 |
| RV-016 | Exact catalogue capabilities/default metadata, hygiene origin restriction, effective built-in severity and bypass constraints | TST-020/021/029/030 |

## Author clarifications and verification limitations

The author selected the one-pass no-refill reduction procedure proposed by the reviewer, and a single-diagnostic recovery envelope retaining all established aggregate facts while omitting prior individual diagnostics. These are deterministic contract clarifications within D19/D20, not changes to approved budgets. Operational diagnostic locators may be null if the core would otherwise exceed the byte budget; operational code and bounded message remain available. Full recovery is guaranteed only where a valid envelope can be produced and output transport remains available before normal bytes are committed. Review these choices and test exact boundary behavior. No M2 implementation or acceptance execution is claimed. Independent schema/meta-schema checks, prior and new adverse probes, semantic fixture validation and M1 catalogue compatibility remain to be rerun. Runtime selection, peak RSS, transport failures and cross-platform behavior remain implementation verification obligations. No lifecycle status or owner decision is changed.
