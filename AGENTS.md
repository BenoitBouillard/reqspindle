# Development rules

- Read the applicable requirements, architecture and decision records before changing implementation. Use the README to locate the engineering baseline.
- Identify affected requirement and test IDs before implementing a change. Associate new functionality with an existing or proposed requirement and keep the work within the agreed scope.
- Never silently change an approved requirement to match the implementation. Propose a reviewable revision and record the disposition.
- Never reuse an artifact ID. Preserve IDs and relevant references through relocation and obsolescence.
- Maintain typed requirement-to-test traceability whenever you create, change or retire tests. Keep test definitions and execution evidence distinct.
- Never weaken acceptance criteria solely to make a failing test pass. Never report that a test passed unless you actually ran it and observed that outcome.
- Report unresolved questions, assumptions and incomplete verification. Identify the version or revision tested when reporting outcomes.
- Generate reports from source artifacts. Never edit generated reports by hand.
- Record significant architecture decisions with their rationale, alternatives and consequences.
- Prefer simple, testable and maintainable solutions. Preserve backward compatibility of supported data formats unless an explicit architecture decision authorizes a breaking change and documents migration.
- Write source code, engineering artifacts and project documentation in English.
