# M2 engineering baseline approval

On 2026-12-09 the project owner, Benoît Bouillard, explicitly approved the M2 specification at commit `2c314dd879e87398f940fe3be6c7b19fe20aad23` on `spec/m2`, and authorized recording this approval in GitHub and establishing the M2 baseline.

Original approval statement (French):

> J'approuve officiellement la spécification M2 au commit 2c314dd879e87398f940fe3be6c7b19fe20aad23. Tu peux enregistrer cette approbation dans GitHub et établir la baseline M2.

## Approved scope

- Functional decisions M2-D01 through M2-D21.
- Requirements RSP-REQ-013 through RSP-REQ-015 and RSP-REQ-044 through RSP-REQ-064 (24 requirements).
- Architecture decisions RSP-ADR-006 through RSP-ADR-008.
- Applicable use cases, architecture and interface contracts, the M1-to-M2 transition, and versioned input/output schemas in the reviewed tree.
- Acceptance test definitions RSP-TST-019 through RSP-TST-033 (15 definitions), not their execution or results.

The independent [final review](https://github.com/BenoitBouillard/reqspindle/blob/48bc8ef112921167e0255ed2df97f61644feb0c4/docs/reviews/m2-specification-review-final.md) at commit `48bc8ef112921167e0255ed2df97f61644feb0c4` concluded READY_FOR_HUMAN_APPROVAL, with all 17 findings resolved and all 21 functional decisions fully represented. The checker verified the exact reviewed specification tree, historical preservation, seven schemas, 64 offline references and 122 instance probes. The unchanged M1 validator accepted that tree. These observations refer to the reviewed revision, not a later implementation.

## Boundaries and verification

This is human approval of the specification and acceptance definitions, not acceptance of an M2 executable. M2 runtime tests are unexecuted; resource measurements, transport fault behavior and cross-platform reproducibility remain future implementation acceptance obligations. Approved M1 historical artifacts and contracts remain unchanged; only the obligations explicitly mapped by [the transition contract](../architecture/m2-transition.md) are superseded in the M2 executable. Later milestones and their deferred artifacts remain draft.

This record is committed before lifecycle promotion, in accordance with AGENTS.md. The succeeding approval-status commit establishes the approved engineering baseline on spec/m2. No implementation, merge into main/work, or M1 runtime acceptance is performed by this approval. Integration with the separately developed M1 implementation and the implementation start are separate controlled steps.
