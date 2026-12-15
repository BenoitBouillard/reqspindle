# M3.4 — Integrated delivery pilot authorization

## Owner decision and scope

On 2026-12-16, following the approved specification baseline validation, the project owner agreed to the proposed M3.4-only integrated delivery pilot ("ok, on fait cela"), in response to the proposal to let the coding agent undertake architecture, design, implementation planning, implementation and verification in one assignment, followed by independent final review and owner acceptance.

This is a scoped advance implementation authorization for M3.4 — Engineering Documents, on `work-m3.4`, based on approved candidate `a7f85e832ffaf4d1085bb43237d9d56f87d700a5` (tree `b303c14e7d6410ea7cf4801e49308da5ef6bcf1b`) and validation record at `99b39fc375e0d981476ab29415b13bd55f0adae7`. Read the [specification approval](m3-4-specification-approval.md) and [approved baseline validation](m3-4-approved-baseline-validation.md).

The pilot is an explicit exception to the usual separate pre-implementation architecture review/approval and plan approval checkpoints, and to the default allocation of architecture and planning work to ChatGPT. The owner authorizes proceeding within the approved functional scope without returning for routine intermediate approvals. It does not declare any future design approved or authorize the agent to approve engineering artifacts on the owner's behalf. The independent review of design, implementation and evidence is consolidated at the end of the assignment. The general engineering process and AI execution policy remain unchanged; this exception applies only to M3.4.

## Authorized work

- Inspect the applicable code and approved baseline; prepare concise architecture and design contracts and a requirement-linked implementation plan, covering accepted N1–N2 and D1–D9.
- Commit design and plan before implementation. Continue autonomously with incremental implementation, targeted verification and the applicable final regression suite, keeping reviewable commits and recording material design adjustments.
- Implement only REQ-345–354 and the approved amendments to REQ-246 and REQ-152, with TST-325–332 and the amended TST-232 and TST-123. Preserve applicable existing requirements, security, publication, compatibility and regression obligations.
- Prefer reuse of existing components, renderers, validation, provenance, resource authorization and portal mechanisms. Keep legacy artifact formats 0.1 and 0.2 unchanged. Version affected machine-readable outputs according to existing requirements. Retain the M5.1 reconciliation obligation without modifying that branch or granting implicit MCP document access.
- Follow project execution and verification policies except for the expressly deferred intermediate checkpoints. Use one suitable execution environment as specified by policy, reuse applicable evidence and avoid unnecessary prototypes and repeated checks.
- Record design and verification evidence, test outcomes, remaining limitations, and the final candidate commit and tree. Commit and push only to `work-m3.4`.

## Stop conditions

Stop before crossing the approved scope if a material specification contradiction or ambiguity prevents a defensible design, a normative amendment or additional owner decision is needed, a significant uncovered risk or feasibility blocker is found, or satisfying the approved acceptance obligations requires a material deviation. Report the affected IDs, evidence and proportionate options. Routine implementation choices, recoverable failures and corrections within the approved contract do not require a separate owner decision. Report unresolved verification limitations; never weaken acceptance criteria or claim an unexecuted check passed.

## Final gate

The coding agent may deliver a candidate for independent combined design and implementation review, not accept its own work. The review must assess the final architecture, implementation, traceability, evidence, retained obligations and material deviations. Explicit owner acceptance remains required. No merge to main, release, publication or M5.1 integration is authorized by this pilot.

After M3.4, assess whether this integrated mode is suitable for future milestones. No permanent process change or quantified efficiency gain is asserted.
