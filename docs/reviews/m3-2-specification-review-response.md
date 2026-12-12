# M3.2 independent specification review — findings and proposed dispositions

Reviewed revision: 3a6126194b13d10d7e635a283b62fee14358f578. Accepted implementation baseline: v0.3.1. Independent verdict REVISION_REQUIRED (4 blockers, 10 major, 4 minor, 3 observations). The owner supplied the review in discussion and accepted the subsequent decisions 10–16. This is a faithful findings/disposition summary, not a verbatim copy or an independent re-review. No finding is claimed closed.

| Finding | Severity | Review issue | RSP-REQ | Proposed disposition |
|---|---|---|---|---|
| M32-F01 | BLOCKER | Missing normative transition for empty collections | 203,204,214,227 | transition: empty discovery, schema 0.1, policy evaluation and graph counts; historical test mapping pending |
| M32-F02 | BLOCKER | Historical eligibility undefined | 208 | next-id: historical configurations and canonical declarations; conservative pre-adoption recognition proposed |
| M32-F03 | BLOCKER | Inspection completeness and feasibility undefined | 220,221 | next-id: refs, HEAD, shallow, missing objects, change detection and limits; feasibility and exact bounds pending |
| M32-F04 | BLOCKER | Managed-file manifest contract missing | 216,225 | guides: fixed inventory, version/fingerprints, refusal and conservative recovery |
| M32-F05 | MAJOR | Initialization failure semantics | 219 | init: owner chose stop and retain, no rollback |
| M32-F06 | MAJOR | Starter layout unspecified | 201,214,215 | init: exact table and include scope; guides excluded |
| M32-F07 | MAJOR | Write safety | 218 | init: write-time safety and shared identity protection |
| M32-F08 | MAJOR | Git prerequisites | 201,221,225,226 | CLI matrix, no mutations; existing policies contract confirmed |
| M32-F09 | MAJOR | CLI outputs and exits | 200,207,226 | CLI syntax, status, versioned candidate report; precise diagnostic codes and bounds pending design |
| M32-F10 | MAJOR | Declaration-level calculation | 207,208 | next-id: index, tracked/unignored, invalid declarations and numeric grammar |
| M32-F11 | MAJOR | Guide state and force | 222–225 | guides: state table, mixed outcomes and force loss warning |
| M32-F12 | MAJOR | Report preservation | 205,206,213 | CLI: semantic equivalence, completeness, diagnostic details |
| M32-F13 | MAJOR | Coverage scope conflict | 217 | transition: no coverage/progress indicators; decision 15 |
| M32-F14 | MAJOR | Empty publication consequences | 217,227 | transition: existing gates, full/diagnostic modes, release guidance |
| M32-F15 | MINOR | Portal allocation | 217 | CMP-007/008 added |
| M32-F16 | MINOR | Producer/presentation ownership | 211,213 | guide allocation CLI; diagnostic producer CMP-003 and report CMP-004 |
| M32-F17 | MINOR | Guide content mapping | 209–212,215 | guides content table |
| M32-F18 | MINOR | Version decision | 200 | decision 01 clarified |
| M32-F19 | OBSERVATION | French example separate | 210 | separate runnable example, not generated |
| M32-F20 | OBSERVATION | Grammar verification | 213 | targeted message checks, no text byte API |
| M32-F21 | OBSERVATION | Historical deduplication | 220 | in-memory optimization allowed, no persistent infrastructure |

The review covered all 18 original requirements, three use cases, nine decisions, accepted input/report/portal contracts, policies and baseline comparison. It did not execute structural validation, runtime tests, performance measurements or browser checks. No previously accepted files changed in the reviewed revision. All original requirements retained; three use cases remain sufficient. Owner arbitration D01–D14 resolved in decisions 10–15, CLI and traceability in 16. The owner selected stop-and-retain instead of suggested rollback for D07.

Before approval: independent re-review of this revision, execute ReqSpindle structural validation and resolve material findings. Before implementation-plan approval: exact historical acceptance inventory and successor mapping, representative historical-search feasibility, resource limits and diagnostic inventory, verify schema and report compatibility and define acceptance cases. No implementation or formal approval in this revision.
