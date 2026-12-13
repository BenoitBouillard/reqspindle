# Engineering process reconciliation — CD-06

On 2026-12-13, project owner Benoît Bouillard explicitly approved the six engineering principles and the final handoff proposal at reviewed branch revision `8b943996c7059c254005e7c266176ae7e65d2b97` (owner statement: “Oui”). The review considered main at `a683191e45ec4ff4c92a9fc6d36dd1ecd337afa4`.

## Approved principles

### A

All artifact approvals require explicit, attributable human authorization. An approval may cover a precisely identified group of artifacts and authorize an agent to apply approved review criteria. Record the authorization, reviewed revision, affected artifact IDs and resulting decisions in Git. Passing validation, successful tests or a commit do not independently confer approval.

### B

Before approving an engineering baseline, inspect the lifecycle and semantic consistency of its linked artifacts. Review newly introduced diagnostics and existing unresolved diagnostics. Correct inconsistencies or explicitly document their disposition; do not approve unrelated artifacts solely to eliminate warnings.

### C

When an artifact requires a successor, approve the successor before or simultaneously with the obsolescence of the original artifact. Preserve the original record and ID, document the successor and review affected incoming relationships. During a transition, explicitly document known applicability limitations and preserve unaffected verification obligations.

### D

Artifact approval establishes acceptance of its definition, not implementation completion or successful verification. Historical evidence remains bound to its tested revision and configuration. Reuse it only after documented applicability and change-impact review. Risk definition approval does not establish mitigation effectiveness or residual risk acceptance.

### E

Compare validation diagnostics before and after engineering changes using stable diagnostic identities, not counts alone. Investigate newly introduced errors and warnings. Resolve or explicitly disposition remaining diagnostics before baseline acceptance. Do not weaken policies, acceptance criteria or traceability solely to obtain a clean report.

### F

Keep intentionally deferred artifacts in draft until their scope and definition are explicitly approved. Document the reason for deferral. Approval of an actor, component or interface does not authorize implementation of all future requirements associated with it.

## Authorized documentation disposition

Update internal AGENTS.md, engineering conventions and verification execution policy. Correct obsolete blanket lifecycle statements in the roadmap; preserve integrated M3.2 release information when reconciling with main. Codex shall reconcile the generic engineering and agent guide content against the shipped v0.3.2 guides, avoiding duplication and preserving the managed guide contract. Review the current architecture and other guidance for stale statements without altering historical records. No runtime scope or new approved requirement is authorized.

## Future product ideas (unapproved, outside this delivery)

- Preview consequences of a lifecycle change (medium).
- Compare diagnostic identities between revisions (medium).
- Identify artifacts affected by approval or obsolescence (medium).
- Represent approval scope in a structured form (low).

These are backlog ideas, not approved requirements or implementation authorization.

## Handoff boundary

Reconcile the dedicated branch with current main and validate the resulting engineering baseline, preserving accepted v0.3.2 behavior and historical tags. Inspect actual successor tests and regression coverage, resolve inconsistencies within the explicit approval scope, and seek human decisions for any new normative changes, approvals or obsolescence outside that scope. Update guides only within the approved principles. Adapt implementation/tests only as needed for approved obligations; do not weaken acceptance criteria or policies. Produce evidence and a review-ready branch, not an automatic merge, tag, release or official deployment. Independent review and explicit owner acceptance precede integration.

No software tests were executed in this documentation decision.
