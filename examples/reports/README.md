# Normative M1 JSON report examples

These are contract fixtures with a synthetic tool version and commit. They specify report structure, graph references and canonical wire serialization.

| Example | Exit | Setup |
| --- | --- | --- |
| [success.json](success.json) | 0 | A clean committed copy of the minimal project. The use case has one incoming reference to the requirement's first authored edge. |
| [invalid.json](invalid.json) | 1 | The same checkout with the Markdown requirement copied to `artifacts/health-check-copy.md` as an untracked file. |
| [failure.json](failure.json) | 2 | Valid configuration in a newly initialized repository whose HEAD has no commit. |

Process tests substitute the installed tool version and actual Git commit. All values in stdout are data, including messages and authored Markdown. See the [report schema](../../schemas/report-0.1.schema.json) and [command contract](../../docs/architecture/m1-report.md).
