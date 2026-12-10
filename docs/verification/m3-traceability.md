# M3 verification — draft, unexecuted

Each decision maps to a draft requirement and draft test case; see [decision register](../planning/m3-decisions.md). This is an initial coverage map, not a claim of atomic completeness or passing evidence. Split compound requirements and test steps in independent specification review where necessary.

| Decision | Requirement | Test | Level |
|---|---|---|---|
| M3-D01 | RSP-REQ-065 | RSP-TST-034 | Acceptance (layered supporting tests required) |
| M3-D02 | RSP-REQ-066 | RSP-TST-035 | Acceptance (layered supporting tests required) |
| M3-D03 | RSP-REQ-067 | RSP-TST-036 | Acceptance (layered supporting tests required) |
| M3-D04 | RSP-REQ-068 | RSP-TST-037 | Acceptance (layered supporting tests required) |
| M3-D05 | RSP-REQ-069 | RSP-TST-038 | Acceptance (layered supporting tests required) |
| M3-D06 | RSP-REQ-070 | RSP-TST-039 | Acceptance (layered supporting tests required) |
| M3-D07 | RSP-REQ-071 | RSP-TST-040 | Acceptance (layered supporting tests required) |
| M3-D08 | RSP-REQ-072 | RSP-TST-041 | Acceptance (layered supporting tests required) |
| M3-D09 | RSP-REQ-073 | RSP-TST-042 | Acceptance (layered supporting tests required) |
| M3-D10 | RSP-REQ-074 | RSP-TST-043 | Acceptance (layered supporting tests required) |
| M3-D11 | RSP-REQ-075 | RSP-TST-044 | Acceptance (layered supporting tests required) |
| M3-D12 | RSP-REQ-076 | RSP-TST-045 | Acceptance (layered supporting tests required) |
| M3-D13 | RSP-REQ-077 | RSP-TST-046 | Acceptance (layered supporting tests required) |
| M3-D14 | RSP-REQ-078 | RSP-TST-047 | Acceptance (layered supporting tests required) |
| M3-D15 | RSP-REQ-079 | RSP-TST-048 | Acceptance (layered supporting tests required) |
| M3-D16 | RSP-REQ-080 | RSP-TST-049 | Acceptance (layered supporting tests required) |
| M3-D17 | RSP-REQ-081 | RSP-TST-050 | Acceptance (layered supporting tests required) |
| M3-D18 | RSP-REQ-082 | RSP-TST-051 | Acceptance (layered supporting tests required) |
| M3-D19 | RSP-REQ-083 | RSP-TST-052 | Acceptance (layered supporting tests required) |
| M3-D20 | RSP-REQ-084 | RSP-TST-053 | Acceptance (layered supporting tests required) |
| M3-D21 | RSP-REQ-085 | RSP-TST-054 | Acceptance (layered supporting tests required) |
| M3-D22 | RSP-REQ-086 | RSP-TST-055 | Acceptance (layered supporting tests required) |
| M3-D23 | RSP-REQ-087 | RSP-TST-056 | Acceptance (layered supporting tests required) |
| M3-D24 | RSP-REQ-088 | RSP-TST-057 | Acceptance (layered supporting tests required) |
| M3-D25 | RSP-REQ-089 | RSP-TST-058 | Acceptance (layered supporting tests required) |
| M3-D26 | RSP-REQ-090 | RSP-TST-059 | Acceptance (layered supporting tests required) |
| M3-D27 | RSP-REQ-091 | RSP-TST-060 | Acceptance (layered supporting tests required) |
| M3-D28 | RSP-REQ-092 | RSP-TST-061 | Acceptance (layered supporting tests required) |
| M3-D29 | RSP-REQ-093 | RSP-TST-062 | Acceptance (layered supporting tests required) |
| M3-D30 | RSP-REQ-094 | RSP-TST-063 | Acceptance (layered supporting tests required) |
| M3-D31 | RSP-REQ-095 | RSP-TST-064 | Acceptance (layered supporting tests required) |
| M3-D32 | RSP-REQ-096 | RSP-TST-065 | Acceptance (layered supporting tests required) |
| M3-D33 | RSP-REQ-097 | RSP-TST-066 | Acceptance (layered supporting tests required) |
| M3-D34 | RSP-REQ-098 | RSP-TST-067 | Acceptance (layered supporting tests required) |
| M3-D35 | RSP-REQ-099 | RSP-TST-068 | Acceptance (layered supporting tests required) |
| M3-D36 | RSP-REQ-100 | RSP-TST-069 | Acceptance (layered supporting tests required) |
| M3-D37 | RSP-REQ-101 | RSP-TST-070 | Acceptance (layered supporting tests required) |
| M3-D38 | RSP-REQ-102 | RSP-TST-071 | Acceptance (layered supporting tests required) |
| M3-D39 | RSP-REQ-103 | RSP-TST-072 | Acceptance (layered supporting tests required) |

Preserve all M1/M2 tests and public contracts. Use isolated PortalInput fixtures, static output checks, installed-wheel CLI tests, browser component/integration/E2E, manual accessibility and independent review. Risk-based Linux/Windows/macOS Python 3.11–3.14 and Chromium/Firefox/WebKit matrix; actual Safari/iOS/Android representative checks, no claim of equivalence to emulation. Reference datasets candidate 100/300, 1000/5000, 10000/50000, 50000/250000 artifacts/edges, within existing input limits for end-to-end; stress isolated generator where needed. Establish measured thresholds and reference environment before implementation acceptance; no arbitrary validity limits. Verify malformed/untrusted data, disclosure, storage failures, filesystem recovery, mixed generations, deterministic bytes and CI authorization. Record actual commit, environment, results and unresolved findings. No test executed yet. Independent specification review → human baseline approval → plan review → explicit implementation authorization → implementation verification → independent final review → human acceptance → release/publication.
