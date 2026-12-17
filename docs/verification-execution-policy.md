# Verification execution policy

Owner-approved working policy, 2026-12-11, applicable from M3.1 onward. Reduce environment coverage and redundant execution, not functional coverage or acceptance criteria. Other projects may define different policies.

## Default environment

Use one suitable environment, in this order:
1. Local development machine: local OS, local supported Python version, existing project virtual environment when present, Chrome for browser tests.
2. Codex cloud: its available OS and supported Python, Chrome for browser tests when available.
3. GitHub Actions fallback when required verification cannot be completed in the preceding environment: Linux, one supported Python version, Chrome for browser tests.

These are alternatives, not mandatory successive campaigns. Use the fallback for missing capabilities rather than repeating valid evidence. Do not routinely run macOS/Linux matrices, multiple Python versions or other browsers. Explicit compatibility requirements, approved verification obligations or owner requests override this default. Do not claim compatibility that has not been verified. Report unavailable required capabilities as incomplete verification.

## Execution by phase

Apply the [engineering approval process](engineering-process.md). Combining approval requests does not combine definition approval with verification evidence, remove applicable checks or confer publication authority. For tailored changes, record the applicable verification and its rationale; when independent review is retained or required under the engineering approval process, it precedes the applicable human acceptance. Record omitted reviews under that process without reducing the applicable verification.

| Phase | Default verification |
| --- | --- |
| Functional definition | No software tests |
| Requirements and design | ReqSpindle validation |
| Implementation in progress | Targeted affected tests |
| End of implementation | Full applicable regression suite |
| Independent review (when applicable) | Inspect evidence; complementary tests when needed |
| Corrections | Impacted tests, broader regression when impact is uncertain |
| Final verification | Reuse applicable evidence; rerun full suite if prior full-suite evidence is no longer applicable |
| Human approval | No automatic rerun |
| Release | Reuse valid evidence |
| Documentation-only changes | Applicable documentation and baseline validation |

Record tested revision, environment, commands, results and skipped/not-run tests. Reuse evidence only after checking revision, change impact, environment and acceptance obligations; document the rationale. Independent review does not require independent repetition of every test. Never weaken tests to obtain a pass or report unexecuted tests as passed. Preserve requirement-to-test traceability, required independent review and human approval gates.

## Pragmatism and proportionality in verification

Owner-approved amendment, 2026-12-14, applicable to M4 and future milestones.

- Verify behavior for which ReqSpindle is responsible, rather than requalifying operating systems, Python standard-library behavior, dependencies or browser internals. Exercise the product's actual integration with those facilities and investigate material specific risks.
- One suitable execution environment is sufficient by default. Assess portability using portable Python APIs, dependency compatibility, code inspection and applicable existing evidence. Supporting a platform does not by itself require a separate native test campaign. Require targeted native execution only for an explicitly applicable platform-specific obligation or a material platform-specific risk that cannot adequately be addressed otherwise. Do not claim execution on an untested platform.
- Prefer representative controlled failures and fault injection to reproducing expensive or environment-dependent physical conditions when they exercise the same relevant product path and observable failure contract. Document equivalence, including error propagation, output integrity, cleanup and security as applicable.
- For browser-managed resources, verify application-owned reference lifetime, cancellation, stale-state invalidation and URL revocation. Do not require proof of browser-internal garbage collection or native backing-store reclamation unless a material product risk or explicit approved obligation warrants it.
- Distinguish binding product acceptance assertions from a particular verification method and optional exploratory measurements. An unperformed experiment is not automatically incomplete product verification. Record actual results, evidence applicability and limitations without claiming that an omitted experiment passed.
- Reuse evidence proportionately. Where a planned method is replaced, record why equivalent evidence satisfies the same acceptance assertions; obtain explicit owner approval for changes to binding approved verification provisions. Preserve approved functional behavior, security, acceptance criteria, required independent review and human approval gates.

The [M4 verification-method amendment](reviews/m4-verification-proportionality-approval.md) records the approved application of this policy to the current candidate.

## Historical and successor verification

Artifact approval establishes acceptance of its definition, not implementation completion or successful verification. Historical evidence remains bound to its tested revision and configuration. Reuse it only after documented applicability and change-impact review. Risk definition approval does not establish mitigation effectiveness or residual risk acceptance.

When a later approved contract supersedes an assertion, identify the historical test ID, affected assertion, applicable baseline and approved successor tests. Preserve complete historical definitions and unaffected regression assertions. Do not treat an approved historical test as fully applicable to the current executable merely because its status is approved. Verify successor coverage before retiring a replaced test; follow the [engineering conventions](architecture/conventions.md). Explicit platform-specific safety obligations require targeted evidence when affected, not a routine matrix. Document reuse rationale, unexecuted checks and incomplete coverage.

## CI and portability

M4 supports Linux and macOS. The [owner amendment](reviews/m4-windows-platform-scope-approval.md) withdraws native Windows execution from current applicability. Preserve historical Windows evidence at the tested revision and portable syntax/security vectors on supported hosts.

Use manual GitHub Actions fallback on Linux with Python 3.12.10 and Chrome. No routine OS or Python matrix. Selected design versions are Python 3.11 through 3.14; inspect dependency support and review portable Python APIs rather than claiming tested compatibility. Historical acceptance evidence remains unchanged. Preserve functional regression and security checks.

Portal browser verification uses JavaScript enabled. No no-script or progressive-enhancement fallback tests are required. Preserve offline/static hosting, accessibility and functional regression checks.
