# M1 engineering baseline approval

On 2026-12-09 the project requester explicitly authorized approval of the applicable M1 requirements and architecture decisions in the refined baseline at commit `2b3ec974d463049d4015d2f7739c89ad09aaddc5` on `work`. The requester directed that approval and governance changes be committed and pushed separately and that work stop for human review and integration into `main` before any M1 implementation.

## Approved scope

- **Requirements:** `RSP-REQ-001` through `RSP-REQ-012` and `RSP-REQ-041` through `RSP-REQ-043`. [Requirement catalogue](../requirements/requirements.yaml)
- **Architecture decisions:** `RSP-ADR-001` for Git and structured plaintext, `RSP-ADR-002` for typed edges and reverse references, and `RSP-ADR-005` for the one-root M1 validator. [ADR catalogue](../decisions/)

Later requirements remain draft. `RSP-ADR-003` and `RSP-ADR-004` remain draft proposals for the portal and verification evidence. The approval authorizes the M1 specification. Acceptance procedures remain unexecuted and the implementation gate remains open until human review and integration into `main`.

The requester did not make additional decisions on license selection, ongoing approval authority or the acceptance runner matrix. Those items remain in [open questions](../planning/open-questions.md).
