# M4 owner-approved proportionate verification amendment

On 2026-12-14, Benoît Bouillard, project owner, approved the proposed verification-policy amendment and its application to M4 by directing the repository update and revised independent review prompt.

This decision applies to the implementation plan approved at `daf61304f6c05518199b182e1dcf1ef7c879c749`, independent design review `202bee81a0dd54a349b8de2f0c81bda221845804`, implementation authorization `2544ec11346ad46774a5fca27dbd1c6dcfa59fe0`, and candidate evidence at `cb563889b166cf899efd3ffad60b9471dbd49a83`. The verified executable and root configuration remain pinned at `976aa4f6cede777dab817bd70757f549206d84d1`.

## Authorized verification-method dispositions

These dispositions supersede the corresponding method-specific expectations in the M4 plan, feasibility record, Round 4 design review and candidate verification assignments. Those historical documents and observations remain intact.

| Previously identified limitation | Approved disposition | Acceptance evidence still required |
| --- | --- | --- |
| Native M4 execution on macOS | No separate native M4 campaign solely because macOS is supported. Linux and macOS support remains unchanged. | Review portable Python APIs, dependency compatibility, platform-sensitive changes and applicability of prior native evidence. Targeted native checks remain necessary if an explicitly applicable platform-specific safety obligation or material unresolved platform risk requires them. Do not claim native macOS M4 execution. |
| Actual finite-volume exhaustion | A disposable filesystem filled to capacity is not a mandatory additional experiment. The observed EFBIG and ENOSPC tests may substitute if the independent reviewer confirms representative coverage of the relevant product failure paths. | Operational exit 2, empty stdout before delivery, sanitized diagnostics, spool cleanup and preserved confinement/output integrity as applicable. Check the actual installed failure seams and applicability of the evidence. Do not claim that a real finite-volume experiment was performed. |
| Native Blob backing-store reclamation | No mandatory proof of browser-internal memory reclamation. | Verify application-owned reference release, cancellation, generation/scope binding, stale state invalidation, URL revocation and no falsely complete download after failure. Assess actual product-owned retention risks using applicable browser evidence. Do not infer native memory reclamation from URL revocation. |

The independent reviewer shall evaluate the adequacy of the actual evidence against these unchanged behavioral assertions, not demand the superseded experimental methods merely because they were planned. The decision does not establish passing evidence, waive a security obligation or approve the candidate. A genuine remaining material risk or unsatisfied binding acceptance assertion must still be reported.

Other measurements (including the larger source-shard consultation and optional largest dense CSV replay) remain subject to proportionate evidence assessment against the approved contracts. This amendment introduces no new workload, performance threshold or platform requirement.

No change to the executable, configuration, engineering artifacts, functional requirements, acceptance criteria, D11 or historical test lifecycle is authorized. Independent implementation review, owner acceptance, historical successor retirement, integration, release and publication remain separate gates.
