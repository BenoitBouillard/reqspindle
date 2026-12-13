# M4 specification approval

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved ("J’approuve") the M4 specification baseline `e4a7b484163a795849432de88e9d83914e5cadb2`, based on the independent final review at `fbd00c396d35f6a342fccfba3890d0f2a2f84067` (READY_FOR_SPECIFICATION_APPROVAL).

## Approved scope

- RSP-REQ-024–027 and RSP-REQ-228–254 (31 requirements).
- RSP-UC-005.
- RSP-TST-214–243 (30 test definitions, including successor assertions).
- RSP-ADR-012 (approval and acceptance).
- The traceability and compatibility contracts, acceptance oracles, historical transition and self-hosting gate, and engineering guide obligations at the reviewed revision.

All twelve functional decisions remain approved. The owner approves the exact scoped supersessions in docs/architecture/m4-compatibility.md for M4 only: validation report 0.3; rules/policies 0.2 (44 rules, 16 policies); new exact-rule grammar in configuration 0.2/0.3 with existing discriminators and precedence; frozen artifact 0.1 alongside artifact 0.2; traceability 0.1; normalized input 2; portal data 0.2; identities 2 and its generation hash domain; coverage-rule-only unused-waiver reason projection bound to declaration identity; build-result 0.2. Manifest and next-id 0.1, config 0.1, historical format applicability, new-or-empty destination authority, publication policies and separate publication authorization remain unchanged. The approved M2 supersessions for REQ-008/010/042 continue to apply. Observable scope, filtering, rounding, export, CSV text-import, source-reference and display-limit choices are approved as specified at the reviewed revision.

## Limits and next gate

This authorization permits recording the scoped artifact approval status changes and preparing detailed design and an implementation plan. It does not authorize implementation, historical test retirement, individual waivers, integration or release/publication. Native Windows direct-validate junction confinement remains an outstanding implementation acceptance obligation; no passing evidence or owner disposition is established here. Definition approval is not execution evidence. Historical successor applicability and retirement remain separate decisions.

The independent review report is the basis for this approval; no new execution results are claimed by this record.
