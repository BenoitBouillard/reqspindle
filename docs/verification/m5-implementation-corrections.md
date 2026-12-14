# M5 targeted implementation correction and acceptance evidence

Independent review examined `f9a99824f4a4f050879f89ea8ad22a7186d28e21`.
The corrected product revision is `d80474c0329e0a2cba9ad8fe46af1c2db67e000c`.
The final product change retains the opened entry signature for captured
bytes. It leaves the later comparison responsible for rejecting a changed
configuration and avoids adding a configuration read failure after consuming
bytes and before charging the budget.
[Prior candidate evidence](m5-candidate.md)

## Finding dispositions

| Finding | Correction and observed behavior |
| --- | --- |
| M5-IMPL-F01 | Source configuration captures the file signature during the bounded read. Engineering collection checks it against the prepared worktree and brackets each member configuration read with Git metadata observations. The controlled build loaded revision A's configuration, switched the member to clean revision B, and rejected the inconsistent source before any of its selected artifact bytes were read. The other members collected normally. The source returned unavailable with unknown workspace and no commit or settings. Validation exited 2, diagnostic generation succeeded, and the requested publication gate returned 1 under diagnostic_allowed. |
| M5-IMPL-F02 | Federated-source engineering configuration rejects a foreign waiver subject during configuration resolution. Both policies and validate rejected it in both selection contexts. The settings discovery test fails on any attempt to prepare or bind Git or to discover artifacts. |
| M5-IMPL-F03 | Removed the separate byte ceiling. The federated writer validates the envelope, rows and targets incrementally and reuses the released JSON matrix serializer. CSV and text count records without serializing them twice, then emit the terminal record while staging. A JSON query repeated a 2 MiB allocation target across 130 requirements and delivered more than 256 MiB with exit 0 and a final LF. Controlled ENOSPC, zero-progress stdout, interruptions and a reported flush failure gave exit 2 with sanitized stderr. |

## Outstanding acceptance assertions exercised

| Approved assertion | Procedure and result |
| --- | --- |
| RSP-TST-264 intrinsic applicability and activation | The firmware fixture exercised unknown endpoint-dependent applicability with severity off, known false applicability on a draft source, and known true applicability with severity off. It also exercised built-in open context, explicit activation with an exhausted outgoing set, an unresolved external endpoint, a local qualifying witness and resolution in the complete federation. Each outcome or unevaluated phase matched the oracle. |
| RSP-TST-265 source policy attribution | System enforced error severity and server disabled its coverage rule. A cross-source approved test satisfied the system requirement. Removing just that edge produced a system-owned error for SYS-REQ-001. The exact waiver for SYS-REQ-002 and the uncovered structural fact remained in force. |
| RSP-TST-266 waiver ownership and hygiene | The owner waiver was used only on its exact violation. The foreign subject was rejected in both configuration contexts and both commands. The open local incoming population returned unknown usage with no unused diagnostic. Explicit off yielded the known rule-disabled hygiene reason. Removing the server blocked authoritative global results and hygiene. |
| RSP-TST-273 dashboard and Sources | Chrome opened Sources by keyboard from the responsive navigation. The three directed source dependencies remained visible. The dashboard retained complete scope and global 2/4 coverage after scoped navigation. |
| RSP-TST-273 catalogues, search and details | Selecting the system source and searching for SYS-REQ-001 returned its single catalogue row. The detail URL remained stable. Navigating to the server's allocation and back preserved the two canonical artifact routes. |
| RSP-TST-273 relationships and decomposition | Chrome selected a focus owner in the root picker and changed the population by keyboard in both views. The edge table retained the cross-source boundary target and its text label. The correction exposes the ownership population control in federated decomposition. Standalone decomposition retains its released controls. |
| RSP-TST-273 diagnostics, rules and waivers | Changing the diagnostics source changed the visible owner rows. Rules showed the selected source's error and off settings. Waivers showed the system declaration and removed it from the server selection. |
| RSP-TST-273 matrices | Owner selection showed scoped coverage 1/2 with global 2/4 and retained the server test target. Source verification showed the system/server pair. The separate nested smoke compared the browser JSON download with the installed CLI result and exercised full, source-local and diagnostic-only sites. Chrome observed no external requests or uncaught page errors. |
| RSP-TST-287 installed guide | Exported and checked the installed guides, then followed the Engineering Guide in three ordinary synthetic repositories with an integration directory outside Git. Ran validation, settings discovery, source verification, firmware next-id and source-local traceability. The local and clean federation builds verified. Moved all SYS declarations with their ownership and compared the retained ID and test target after transfer. A dirty-source CI rehearsal produced verified generation, rejected publication and returned exit 1. |
| RSP-TST-288 successful restitution | JSON, CSV and text exercised standalone and unified consultation with confirmed blocking policy and exit 0. A known empty selection was authoritative with a zero assessed population. Ordinary source-local consultation returned observed rows, including the firmware test edge, with unavailable global coverage. |
| RSP-TST-288 qualified restitution | All three formats exercised explicit local coverage, source-pair and foreign-ID requests with exit 1 and empty stderr. Incomplete federation cases covered malformed input, missing input, mixed failures, and all sources inaccessible. The observer checked completion, outcome, collection completeness, projection and coverage independently, including zero-record qualified renditions. |
| RSP-TST-288 definite rejections | Invalid usage, invalid standalone configuration, definite missing selectors, standalone Git failure, malformed source-local input, and complete-federation duplicate integrity produced the expected exit and sanitized stderr with no export. |
| RSP-TST-288 transport | An independent reader checked schema-valid JSON, strict versioned CSV and text framing. Short writes delivered the exact full result. Controlled disk failure and zero-progress write left stdout empty. Interruptions at row boundaries, within results and immediately before the final LF left only the expected prefix, and the independent reader rejected it. An injected flush error after all bytes arrived still reported transport failure on stderr. |

## Environments and evidence reuse

Cloud Linux x86_64, Python 3.12.14, Node 24.22.3 and Google Chrome
159.0.8154.58. The candidate wheel was rebuilt and installed in an isolated
environment using `pip install --no-deps .`. The installed 0.4.0 package
label is shared with the released reference wheel, so the Git product
revision identifies the corrected package. The v0.3.1 reference wheel was
retained for its released compatibility procedure.

The final wheel was built at `5e29fab81087e6d43f2ef8e881487605c5aabfc7`.
Rebasing onto the owner's `167a88f` update changed only
`docs/planning/roadmap.md`. A Git tree comparison confirmed that the
installed package inputs are identical at the corrected product revision.

TypeScript typecheck, 13 Node checks and locked bundle byte parity passed.
The installed-package comparison matched 40 schemas, five guide files and
nine portal assets. All 30 pre-existing schema files still match v0.4.0 byte
for byte. The affected M3, M4 traceability and M5 run passed 127 checks on the
wheel built at `6eae025479ff9c9051b233d66274699736579b8b`. The latest
three-format interruption-boundary probes passed again after tightening the
exact text and CSV cut positions.

The first broad regression overlapped package replacement and observed two
FileNotFoundError failures launching the installed CLI. The nine targeted
next-id cases passed after installation completed. The fixed-installation
full run of `tests/m2 tests/m3 tests/m32 tests/m4 tests/m5` collected 1,315
checks. It recorded 1,309 passed, three Windows-only skips and three failed
variants of the new standalone blocking-policy assertion. The fixture
requirement was draft, outside that rule's intrinsic applicability. The
final-wheel affected run recorded 137 passed, one overlapping Windows-only
skip and the same three fixture failures. The follow-up sets only the
synthetic fixture requirement to approved. All seven restitution checks
then passed at the corrected wheel, including each formerly failing format.
The corrected fixture does not affect the other procedures, so their
evidence carries forward. No failures remain from the affected or full suite
reconciliation.

The prior publication-authorization membership and owner-specific resource
procedures remain applicable and also ran in the affected suite. Native
macOS and Windows campaigns are outside this targeted execution. No approved
acceptance definition, requirement, lifecycle disposition, policy or waiver
was changed.

All assertions in this targeted closure were exercised. No native platform
obligation remains under the applicable verification policy.

## Engineering collection

Released ReqSpindle 0.4.0 and the corrected installed wheel emitted
byte-identical validation JSON from an ordinary clone of the corrected
product revision. Both runs reported 35 files, 599 records, valid integrity,
complete evaluation and 249/249 approved-definition coverage. Compared with
the authorized post-lifecycle baseline, zero stable diagnostic identities were
added or removed. The only remaining identity is
`(APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE, RSP-REQ-030, addresses, RSP-UC-010)`.
Effective policies and waivers were identical. [Lifecycle evidence](../reviews/m5-lifecycle-validation.md)
