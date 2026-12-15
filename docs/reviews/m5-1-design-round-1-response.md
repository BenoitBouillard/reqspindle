# M5.1 — Round-one independent design review response

Reviewed candidate 3843ef371b499f5b1463915b43f010c8e1511b1c, tree 11d8f0625a85bde022a01fe698cb06abbb320ded. Verdict CORRECTIONS_REQUIRED: 3 high, 4 medium, 2 low. Review supplied by owner as pasted report; this is the author response, not independent closure.

| Finding | Prepared correction | Remaining gate |
| --- | --- | --- |
| H1 | Revised A49 amendment adds REQ-330/TST-307; distinction substitution/relocation, topology and mount quiescence, residual anchored-object race, unknown location, no change to M5 read confinement | Independent amendment review and owner approval; Linux feasibility |
| H2 | Private OperationalObject/OperationalLocation, stable IDs, directory and file intents, verified/unknown locations, associations and resolution; CLI unresolved objects | Meta-validation and positive/negative vectors; product fault injection later |
| H3 | Per-user global plus writable-checkout locks; complete bounded scan; ambiguous records block all applies; intersection by root paths/identity and federation, fail closed | Review refinement, native lock/discovery checks |
| M1 | First possible project staging effect is mutation; no rejected/failure after mutation; verified restored or recovery_required | Schema and acceptance checks |
| M2 | Explicit expected post observation bound to preview, exact unaffected inputs and next-ID facts, dual-role documents, expected provenance and physical state | Conformance and product comparison tests |
| M3 | Initial metadata limited to ordinary mode/UID/GID, reliably absent extra metadata; explicit verification, cleanup, sync, final comparison and durable terminal order | Linux/native metadata and durability feasibility |
| M4 | Bounded Linux native check before implementation authorization, full WP5 verification later | Executable evidence pending |
| L1 | Immediate existing parent in identity/CLI/writing | Review consistency |
| L2 | MCP artifact_type, endpoint states and current contracts; ChatGPT-first TST-317 retained | Review consistency |

No approved artifact, functional contract, component status, allocation, policy or product source changed. Engineering evidence remains applicable to unchanged collected content, not a new execution. S1 full corrected vectors and affected recovery/identity/CLI schemas require execution; Linux native feasibility remains unverified. No new WP/component/tool or additional IDs. Targeted second review against exact successor, proposed amendment and remaining gate; no implementation authorization.
