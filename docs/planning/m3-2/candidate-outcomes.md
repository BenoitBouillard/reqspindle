# Candidate report 0.1 outcome matrix

The command progresses through argument parsing, confined project/configuration admission, discovery and declaration extraction, filesystem recheck, restitution and delivery. A terminal inspection fault suppresses the candidate. Operational failures take precedence over incomplete results when both are established.

| Cause | Exit / status | Primary code | Retained facts |
| --- | --- | --- | --- |
| Invocation rejected by argument parser | 2 / usage | Usage on stderr | Empty stdout. |
| Invalid parsed selection | 2 / failure | INVALID_INPUT | Validated selection fields when known. |
| Missing, unsupported or invalid current configuration | 2 / failure | CURRENT_CONFIG_INVALID | Inspection incomplete. |
| Unsafe project root or root ancestor | 2 / failure | PROJECT_PATH_UNSAFE | Inspection incomplete. |
| Required enumeration or read fails | 2 / failure | INPUT_IO_FAILED | Inspection incomplete. |
| Unsafe path in required artifact scope | 1 / incomplete | INPUT_PATH_UNSAFE | Inspection incomplete. |
| Unreliable artifact envelope or declaration extraction | 1 / incomplete | DECLARATION_UNRELIABLE | Inspection incomplete. |
| Trusted inspection budget exceeded | 1 / incomplete | LIMIT_EXCEEDED | Inspection incomplete. |
| Relevant filesystem observation differs on recheck | 1 / incomplete | OBSERVED_STATE_CHANGED | Inspection incomplete. |
| Required inspection and recheck succeed | 0 / success | Empty diagnostics | Exact max and incremented candidate. |
| Report construction fails | 2 / failure | REPORT_FAILED | Preserve reliable selection, completeness and exact maximum when representable. |
| Delivery fails before any bytes | 2 / failure | REPORT_FAILED | Attempt minimal JSON failure recovery once on still-writable transport. |
| Partial delivery or failed recovery | 2 / failure | REPORT_FAILED on stderr if possible | End stdout delivery without a second document. |

When inspection is incomplete, the maximum is null. A minimal recovery envelope has null selection, candidate and maximum, configured scope with complete=false, one REPORT_FAILED reason and the fixed advisory. Consumers require exit 0 and a complete valid envelope or text line.

Use one terminal reason for the implementation's fail-fast path. If multiple causes are established, order by exit class (2 before 1), then inspection stage, code and logical subject. Bound JSON to 65,536 bytes including LF and at most 32 diagnostic rows. Use a short deterministic primary message when variable detail cannot fit. A result whose essential fields cannot fit becomes REPORT_FAILED. Independently check type/prefix/namespace binding, exact decimal increment, completeness semantics, diagnostic ordering, output budgets, no absolute paths and transport behavior in TST-205–208.
