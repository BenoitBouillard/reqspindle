# M4 implementation acceptance

On 2026-12-14, Benoît Bouillard, project owner, explicitly accepted the M4 implementation: “J'approuve officiellement l'implémentation M4 au commit b5b9690 sur la base de la revue 8a83c0e.”

## Accepted scope and evidence

- Frozen executable and build inputs: `b5b96907b11fb2dc5dc8e8e4148abc4059146923` (0.4.0rc1).
- Corrected candidate and evidence: `648cf1c95fbc93d9a3b6799a37e09153833a9161`.
- Final independent implementation review: `8a83c0e96f8d825f74b407f936e72690dffaf8bd`, [Round 3 report](m4-implementation-review-round-3.md), READY_FOR_IMPLEMENTATION_ACCEPTANCE.
- Implementation authorization: `2544ec11346ad46774a5fca27dbd1c6dcfa59fe0`.
- The approved I1–I6 scope, D11 configuration, compatibility and safety contracts are accepted. The owner-approved verification method amendment at `20327c18c0aa8ab5611a860cafeb709bec47527d` applies.

All blocking implementation findings are closed. The final review reproduced the frozen wheel SHA-256 `0a890c45396901ee77b3421e3492790bed93b6f0768d76de9cf51ba7c411769f` and verified all 44 packaged resources. The original source archive was unavailable for direct digest verification; the independent rebuilt sdist digest differs. Acceptance is of the pinned implementation and applicable evidence, not a claim that the original source archive bytes were verified. The original full regression result remains 1,254 passed, 28 failed and 3 skipped; the 48 successful targeted Python results and accepted change-impact analysis carry forward. No unperformed experiment is reported as passed.

D11 preserves the exact amended set of 199 approved requirements and their eligible test identities: 199/199 directly covered, 503 artifact IDs, 1,490 typed edges, 123 approved tests, empty diagnostics and waivers, and the explicit approved-status coverage error setting. This is structural coverage, not test execution evidence.

The separate owner-approved retirement of RSP-TST-009/013/015 will be recorded independently and applied with exact post-transition coverage reconciliation. No lifecycle change is made by this acceptance record. Integration into main, product release and portal publication are not authorized by this decision and remain separate gates.
