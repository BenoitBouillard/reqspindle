# M4 Windows platform scope amendment application

Benoît Bouillard authorized this scoped change at `dde52d220178fa6667dc079f220d5a40898f5dd1`. The current runtime scope is Linux and macOS. Historical release records, fixtures and evidence keep their original applicability. Windows-specific M4 verification was withdrawn by the owner and was never established as passing.

| Approved artifact | Exact normative change |
| --- | --- |
| RSP-REQ-254, RSP-TST-243 | Set obsolete. Preserve complete definitions, relationships and IDs. No successor is needed because the obligation is withdrawn. |
| RSP-REQ-250 | Delete the Windows evidence dependency from self-hosting acceptance. |
| RSP-TST-234, RSP-TST-236 | Delete the historical Windows gate reference and its closure check. |
| RSP-TST-011 | Withdraw the Windows junction execution clause. Preserve the supported Unix special-file assertion, explicit applicability, portable spelling checks, all confinement expectations and the verifies links to REQ-003/009/041. |
| RSP-REQ-165, RSP-TST-133 | Scope preferred dependency portability and metadata review to Linux and macOS with the same Python versions. |
| RSP-TST-134 | Scope the platform support assertion to Linux/macOS and preserve the portable implementation and evidence obligations. |
| RSP-ADR-001 | Scope the Python runtime target to Linux/macOS and retain the prior supported target as historical context. |

REQ-041, REQ-166, REQ-247 and REQ-248 keep their wording and supported-platform obligations. Input path grammar, device-name restrictions, read/write safety and fail-closed behavior are unaffected. Aligned README, architecture, verification policy, D11 applicability, transition, feasibility and planning references. Historical evidence and the retired test's historical vector are retained. No runtime code changed.

## Engineering baseline validation

Ran released ReqSpindle 0.3.2 `python -m reqspindle validate --format json` on clean, ordinary local snapshot commits on Codex Cloud Linux x86_64/Python 3.12.14. The pre-amendment tree matches GitHub tree `a7f0fef7d31c75ddd451316fbf4d120bf24ad861` at the pinned owner approval. Report provenance is local snapshot HEAD. Both runs exited 0 with valid integrity, complete evaluation, 31 files, 503 artifact IDs, 1,490 typed edges and empty diagnostic identity sets with zero omissions. Compared records and incoming indexes by exact identity, with effective settings and waivers unchanged. The ten records above are the sole normalized changes. No IDs, locations, relationships or incoming references changed.

Approved requirements and covered approved IDs both move from 200 to 199. The sole departure in each set is REQ-254. Approved tests move from 124 to 123, with sole departure TST-243. No entry or remaining-approved coverage regression. The retired TST-243 verifies only REQ-254. All other approved lifecycles survive, including TST-009/013/015. The original 169/169 reconstruction remains historical. This is structural coverage evidence and establishes no test execution.
