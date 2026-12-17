# Development rules

- Read the applicable requirements, architecture and decision records before changing implementation. Use the README to locate the engineering baseline.
- Identify affected requirement and test IDs before implementing a change. Associate new functionality with an existing or proposed requirement and keep the work within the agreed scope.
- Only the project owner and explicitly designated maintainers approve engineering artifacts and decisions. Agents may propose changes and apply explicitly authorized, scoped approval criteria; record the authorization, reviewed revision, affected IDs and resulting decisions in Git before applying approval status changes. ADR acceptance requires both `approved` and `accepted`. Do not infer approval from a commit, push, validation or passing test.
- Propose changes to approved artifacts as reviewable revisions. Normative changes to approved requirements require renewed human approval. Keep intentionally deferred artifacts in draft and document their deferral. Approval of an actor, component or interface does not authorize future implementation scope.
- Follow the [engineering approval process](docs/engineering-process.md): G1 specification approval, G2 design approval and implementation authorization, G3 implementation acceptance and integration authorization. Combine or omit inapplicable gates only within the documented tailoring rules; independent review may be omitted only as explicitly provided by those rules. Never infer authorization or bypass required review and verification. Explicit release and official publication authorization remains mandatory.
- Never reuse an artifact ID. Preserve complete obsolete records and relevant references. When replacement is required, approve the successor before or in the same commit as obsolescence; document applicability limits and review incoming links.
- Maintain typed requirement-to-test traceability whenever you create, change or retire tests. Keep definition approval, implementation and execution evidence distinct; preserve unaffected regression obligations. Risk approval does not establish mitigation effectiveness or residual risk acceptance.
- Before baseline approval, review lifecycle and semantic consistency of linked artifacts. Compare diagnostics by stable identity, not counts alone, and resolve or explicitly disposition outstanding findings. Never approve unrelated artifacts or weaken policies solely to suppress warnings. Follow the [engineering conventions](docs/architecture/conventions.md).
- Never weaken acceptance criteria solely to make a failing test pass. Never report that a test passed unless you actually ran it and observed that outcome.
- Report unresolved questions, assumptions and incomplete verification. Identify the version or revision tested when reporting outcomes.
- Generate reports from source artifacts. Never edit generated reports by hand.
- Record significant architecture decisions with their rationale, alternatives and consequences.
- Prefer simple, testable and maintainable solutions. Preserve backward compatibility of supported data formats unless an explicit architecture decision authorizes a breaking change and documents migration.
- Write source code, engineering artifacts and project documentation in English.

## Pragmatism and proportionality

- Prefer the simplest solution that satisfies the approved requirements.
- Keep engineering effort proportional to actual risks, expected benefits and project maturity.
- Avoid speculative complexity, unnecessary abstractions and premature optimization.
- Do not turn design prototypes into parallel product implementations.
- Distinguish what must be established before implementation from what can be resolved during implementation and verified at acceptance.
- Stop refining a design when it is sufficiently defined, feasible and testable to proceed.
- Preserve approved requirements, security obligations and verification rigor. Pragmatism does not justify weakening acceptance criteria.

## Execution policies

- Follow the [AI execution policy](docs/ai-execution-policy.md) and [Verification execution policy](docs/verification-execution-policy.md) from M3.1 onward, and the [engineering approval process](docs/engineering-process.md) for current and subsequent work.
- Prefer targeted reads, deterministic checks and concise evidence-based reports. Do not repeat valid verification solely because a new agent performs a review.
- Use one suitable test environment: local (existing venv and Chrome), otherwise Codex cloud, otherwise single Linux/Python GitHub Actions fallback. Preserve explicit approved verification obligations and report any conflict before changing them.

- Portal consultation requires JavaScript. Do not introduce or maintain no-script fallback solely for compatibility; remove obsolete fallback code incrementally when touching the relevant feature. Preserve static hosting, local assets, offline operation and accessibility.
