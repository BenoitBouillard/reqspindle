# Risk lifecycle reconciliation — CD-07

On 2026-12-13, project owner Benoît Bouillard explicitly approved the grouped risk proposal at reviewed branch revision `03c4dcdcc38f5577317cb3f0243eaa636a479848` (owner statement: “Je valide”). The review considered integrated M3.2 at `a683191e45ec4ff4c92a9fc6d36dd1ecd337afa4`.

Approve risk definitions RSK-001, 003, 004, 005, 007, 008 and 009. Preserve all severity values. RSK-002 and RSK-006 remain draft, deferred to evidence assessment and personal workspace respectively. Approval concerns risk identification and description, not verified mitigation effectiveness or acceptance of residual risk.

## Approved revisions

### RSK-001 — Artifact identifier collisions

Independent contributors may allocate conflicting artifact identifiers within or across repositories. Define namespace ownership, enforce canonical identifier uniqueness and report duplicate declarations. Candidate identifier discovery is advisory and does not reserve identifiers or guarantee uniqueness against concurrent allocation or unseen history.

### RSK-003 — Unsafe processing of engineering content

Untrusted engineering content, configuration, paths, Git data and authored links may cause unauthorized access, code execution or unsafe generated content. Confine source access, enforce strict input validation, prevent execution of repository-controlled content, sanitize rendering and verify security boundaries with hostile-input scenarios.

### RSK-005 — Uncontrolled scope expansion

Uncontrolled feature expansion and disproportionate implementation or verification effort may delay usable releases. Define explicit milestone boundaries, prioritize independently valuable increments, defer unrelated capabilities and apply proportionate requirements-based verification.

### RSK-007 — Unsafe or interrupted filesystem writes

Generated output, project initialization and managed documentation operations may overwrite unrelated content, follow unsafe filesystem redirects or leave incomplete output after failure. Enforce destination confinement, conflict detection, command-specific write boundaries and explicit failure reporting. Verify affected platform-specific mechanisms and preserve unrelated files.

## Approved mitigation traceability

- RSK-001: REQ-006, REQ-207, REQ-208, REQ-220, REQ-221.
- RSK-003: REQ-041, REQ-043, REQ-088, REQ-171, REQ-172, REQ-218.
- RSK-004: REQ-012, REQ-062, REQ-093.
- RSK-005: REQ-097, REQ-098, REQ-227.
- RSK-007: REQ-090, REQ-202, REQ-218, REQ-219, REQ-223, REQ-224, REQ-225.
- RSK-008: REQ-081, REQ-095, REQ-107, REQ-108, REQ-113.
- RSK-009: REQ-053, REQ-060, REQ-061, REQ-076, REQ-078, REQ-089, REQ-111, REQ-203, REQ-206.

Retain existing mitigation links. Add only the missing approved requirement-to-risk links listed above. These links indicate contributions to risk mitigation; they do not prove effectiveness. Keep requirement text and status unchanged. No new functionality, residual risk acceptance, severity adjustment, or verification result is authorized.

Authorized changes: seven risk status fields, four risk titles and descriptions, and the specified missing mitigates edges. Preserve IDs and all other artifacts, historical baselines and implementation. Codex shall verify the resulting baseline and semantic suitability of links on the dedicated branch before integration. No software tests were run.
