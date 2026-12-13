# Actor lifecycle reconciliation — CD-04

On 2026-12-12, project owner Benoît Bouillard explicitly approved all eight actor definitions and the proposed two description changes at reviewed revision `f548ffc5e3aa0f250b9932c2ef7e237f3a6c27e8` (owner statement: “Je suis d’accord”).

All eight actors participate in approved use cases. An actor describes a role, not necessarily a distinct person; approval of a role definition does not approve every future capability or confer access rights. Retain ACT-001 through ACT-005 and ACT-008 without description changes; approve ACT-006 and ACT-007 with the following explicitly accepted descriptions.

## ACT-006 — Engineering reviewer

Reviews engineering artifacts, proposed changes, traceability and evaluation results. Records review findings and recommendations and, when explicitly authorized by project governance, approves engineering artifacts or decisions.

## ACT-007 — AI coding agent

Reads, creates and updates engineering artifacts, consumes machine-readable outputs and performs scoped engineering, implementation and verification activities under project governance and explicit human authorization. Does not independently grant engineering approval or claim verification without supporting evidence.

The reviewer does not automatically hold approval authority. The AI agent may perform explicitly authorized scoped engineering work but cannot independently confer engineering approval. Existing use-case actors, identifiers, titles and relationships remain unchanged. Future use cases remain draft; their implementation is not authorized by this decision.

Authorized change: eight actor status fields from draft to approved, plus precisely the two descriptions above. No other artifact, implementation, policy or historical baseline changes. Full baseline validation remains assigned to Codex on this dedicated branch.
