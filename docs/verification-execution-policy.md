# Verification execution policy

Owner-approved working policy, 2026-12-11, applicable from M3.1 onward. Reduce environment coverage and redundant execution, not functional coverage or acceptance criteria. Other projects may define different policies.

## Default environment

Use one suitable environment, in this order:
1. Local development machine: local OS, local supported Python version, existing project virtual environment when present, Chrome for browser tests.
2. Codex cloud: its available OS and supported Python, Chrome for browser tests when available.
3. GitHub Actions fallback when required verification cannot be completed in the preceding environment: Linux, one supported Python version, Chrome for browser tests.

These are alternatives, not mandatory successive campaigns. Use the fallback for missing capabilities rather than repeating valid evidence. Do not routinely run Windows/macOS/Linux matrices, multiple Python versions or other browsers. Explicit compatibility requirements, approved verification obligations or owner requests override this default. Do not claim compatibility that has not been verified. Report unavailable required capabilities as incomplete verification.

## Execution by phase

| Phase | Default verification |
| --- | --- |
| Functional definition | No software tests |
| Requirements and design | ReqSpindle validation |
| Implementation in progress | Targeted affected tests |
| End of implementation | Full applicable regression suite |
| Independent review | Inspect evidence; complementary tests when needed |
| Corrections | Impacted tests, broader regression when impact is uncertain |
| Final verification | Reuse applicable evidence; rerun full suite if prior full-suite evidence is no longer applicable |
| Human approval | No automatic rerun |
| Release | Reuse valid evidence |
| Documentation-only changes | Applicable documentation and baseline validation |

Record tested revision, environment, commands, results and skipped/not-run tests. Reuse evidence only after checking revision, change impact, environment and acceptance obligations; document the rationale. Independent review does not require independent repetition of every test. Never weaken tests to obtain a pass or report unexecuted tests as passed. Preserve requirement-to-test traceability, independent review and human approval gates.

## CI transition

Future routine CI should use a single Linux/Python configuration as fallback, preferably on demand rather than duplicating valid local/cloud verification. Existing milestone workflows and approved verification obligations must be inspected before changing them; preserve historical evidence and obtain explicit approval for any normative baseline change. Do not silently remove required checks.
