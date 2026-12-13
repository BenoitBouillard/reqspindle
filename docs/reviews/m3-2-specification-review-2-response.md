# M3.2 second independent specification review — findings and proposed dispositions

Reviewed revision: 974073b00e8ec6e2f950a7b22084f81a354c23a6. Previous reviewed revision: 3a6126194b13d10d7e635a283b62fee14358f578. Accepted baseline: v0.3.1. Independent verdict REVISION_REQUIRED: 0 blockers, 5 major, 4 minor, 1 observation. This summarizes the owner-supplied second independent review and records the proposed corrections; it is not itself independent closure evidence.

## Independent dispositions of original findings

- CLOSED: F01, F04, F06, F07, F08, F11, F12, F15, F16, F17, F18, F19, F20 (13).
- SUPERSEDED_BY_OWNER_DECISION: F05, F13 (2).
- DEFERRED_TO_DESIGN: F03, F21 (2).
- PARTIALLY_RESOLVED: F02, F09, F10, F14 (4); residual issues are counted only below.

## Residual and new findings

| Finding | Severity | Proposed disposition and evidence |
|---|---|---|
| M32-F22 | MAJOR | Owner A1 (decision 17): per-commit configuration presence; skip config-free commits even after adoption, disclose risk. REQ-208/221, next-id eligibility. |
| M32-F23 | MAJOR | Owner A2: index union, current fallback whenever absent, refuse invalid indexed config or any unresolved conflict. REQ-208/220, next-id eligibility. |
| M32-F24 | MAJOR | Owner A3: strict envelope parsing; canonical declaration ID prefix authoritative; no regex recovery. REQ-208/220, next-id eligibility. |
| M32-F25 | MAJOR | REQ-218/223/224 and init/guides safety: recheck content and manifest, stop on detected conflicts even with force, preserve successful prior work. |
| M32-F26 | MAJOR | Transition preserves validated, integrity_valid and diagnostic_allowed gates and configured cleanliness; test all supported gates. REQ-217/227. |
| M32-F27 | MINOR | CLI: success/complete invariants, exact max suffix string, unknown vs empty inventory, bounded restitution and failure envelope. Exact schema and bounds remain design tasks. REQ-207/220/226. |
| M32-F28 | MINOR | REQ-203 and transition distinguish artifact/node/edge zeros from file, diagnostic, policy and waiver counts. |
| M32-F29 | MINOR | REQ-224 and guides: force extends ordinary update, including missing/outdated guides, never overrides other safety boundaries. |
| M32-F30 | MINOR | REQ-218 and guides: explicit destination does not authorize unsafe ancestors or Git metadata; no Git prerequisite. |
| M32-F31 | OBSERVATION | Transition: represent inactive NO_ARTIFACTS with existing compatible descriptive capabilities where practical; verify catalogue identity, schema and consumers in design. |

The owner explicitly accepted A1, A2 and A3. Other corrections restore already accepted behavior or refine report details without changing product scope. Proposed additional representation detail: max_observed is an exact decimal string to avoid JSON numeric precision loss; explicit inventory/completeness metadata avoids misrepresenting unknown or clipped populations. Review these public-format refinements during targeted closure review.

The reviewer performed exact-SHA document review, baseline comparisons, requirement and use-case assessment, schema document inspection and targeted historical acceptance mapping. No structural validation, executable schema checks, runtime tests, performance measurements or browser checks were executed. The complete historical inventory, representative history feasibility, trusted resource bounds, diagnostic inventory, exact candidate schema/output limits and technical safety design remain planning obligations. Structural validation with v0.3.1 and targeted independent closure review remain mandatory before formal specification approval.

No requirement is approved and no implementation is authorized by this record.
