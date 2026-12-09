# Development rules

- Read the applicable requirements, architecture and decision records before changing implementation. Use the README to locate the engineering baseline.
- Identify affected requirement and test IDs before implementing a change. Associate new functionality with an existing or proposed requirement and keep the work within the agreed scope.
- Only the project owner and explicitly designated maintainers approve requirements and architecture decisions. AI coding agents may propose changes and must record explicit human approval in Git before changing a requirement to `approved` or an ADR to `approved` and `accepted`. Do not infer approval from a commit, push or passing check.
- Propose changes to approved artifacts as reviewable revisions. Normative changes to approved requirements require renewed human approval. Keep deferred artifacts in draft until explicitly approved.
- Begin M1 implementation only after human review and integration of the approval commit into `main`. Keep that checkpoint separate from implementation.
- Never reuse an artifact ID. Preserve IDs and relevant references through relocation and obsolescence.
- Maintain typed requirement-to-test traceability whenever you create, change or retire tests. Keep test definitions and execution evidence distinct.
- Never weaken acceptance criteria solely to make a failing test pass. Never report that a test passed unless you actually ran it and observed that outcome.
- Report unresolved questions, assumptions and incomplete verification. Identify the version or revision tested when reporting outcomes.
- Generate reports from source artifacts. Never edit generated reports by hand.
- Record significant architecture decisions with their rationale, alternatives and consequences.
- Prefer simple, testable and maintainable solutions. Preserve backward compatibility of supported data formats unless an explicit architecture decision authorizes a breaking change and documents migration.
- Write source code, engineering artifacts and project documentation in English.
