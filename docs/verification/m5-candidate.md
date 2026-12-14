# M5 implementation review evidence

Product revision `02f5998d109cc57a3c84d4093b18b1e711c50504` on
`work-m5`. The follow-up `47fe0cec6f70d0906d4907eaf6d6f9df28abe588`
changes only the M5 Python and Chrome procedures. The installed wheel remains
applicable to the follow-up. Package metadata still identifies version 0.4.0.
Use the Git revision to identify this development candidate. Implementation
review, owner acceptance, integration, release and official publication are
separate gates.

## Implemented packages

| Package | Implementation and evidence |
| --- | --- |
| 1. Context and collection | `9a04b5d` introduces config 0.4 dispatch, root admission, the shared budget, source outcomes and deferred Git byte reads. Later changes recheck worktree and Git bindings used for publication. [Git inspection disposition](../reviews/m5-git-inspection-feasibility.md) |
| 2. Graph and evaluation | `e3b3a58` builds one declaration index, qualifies unresolved endpoints and applies source-owned settings and waivers. |
| 3. Commands and traceability | `440fc3c` delivers versioned validation and discovery, owner selectors, coverage and source-pair queries, and framed qualified restitution. |
| 4. Portal and publication | `85cd013` adds federated normalization, shards, per-owner links and resources, generation proofs and trusted publication verification. `ad38589` adds source controls for health and exploration. `02f5998` exercises publication authorization across all three configuration Git membership cases. |
| 5. Guides and verification | Installed Engineering Guide, README, successor format checks, retained schema byte checks and the evidence below. |

## Executions

Cloud Linux x86_64, Python 3.12.14, Node 24.22.3 and Google Chrome
159.0.8154.58. Git operations on fixture inputs used ordinary local
repositories. Installed candidate checks used a wheel produced by
`pip install --no-deps .` in an isolated environment. The v0.3.1 comparison
used the installed wheel from release source `5d34895`.

- `npm --prefix frontend ci --ignore-scripts`, TypeScript typecheck, 13 Node
  tests and locked bundle rebuild passed. Git confirmed byte parity after the
  rebuild.
- Explicit collection and execution of `tests/m2 tests/m3 tests/m32 tests/m4
  tests/m5` yielded 1,301 collected, 1,298 passed, zero failed and three
  Windows-only skips. The skipped procedures require native junction or
  handle-sharing semantics under the existing platform disposition.
- The follow-up installed M5 campaign passed 17 checks. A separate rerun of
  the transport check passed after adding the full-buffer simulated flush
  failure. These overlap with the explicit regression campaign.
- The installed package comparison matched 40 schemas, five guide files and
  nine portal assets with the source tree. All 30 pre-existing schema files
  matched v0.4.0 byte for byte. Installed guide export, check and Engineering
  Guide byte comparison passed.
- Google Chrome passed the nested M5 full, local and diagnostic consultation
  smoke, including keyboard navigation, owning-source catalogue filtering,
  rules source selection, an inert external reference and exact CLI/portal
  JSON parity at the selected owner scope. The released portal and explorer
  smoke passed at root and nested mounts with no external requests. The
  released traceability smoke passed five exact JSON/CSV scopes, four invalid
  scopes, three repeated dialog closes and both interrupted-load paths.
- The historical standalone `tests/unit/test_parsing.py` cannot collect
  against the installed package because it imports the removed `Report`
  class. The same limitation and its exclusion from the adopted inventory
  were recorded in the M4 candidate evidence. The applicable inherited
  integration nodes and the installed v0.3.1 comparison ran in the explicit
  campaign. [M4 evidence](m4-candidate.md)

## Coverage of approved definitions

The table maps observed checks to the approved M5 definitions. Individual
procedures can cover part of more than one definition. The suite result does
not certify every mutation or constitute owner acceptance.

| Definitions | Observed coverage |
| --- | --- |
| RSP-TST-244–249, 260–263 | Explicit standalone and source configuration, config-only member reads, relative roots, aliases, root substitution, detached and independent HEADs, ignore and cleanliness parity, read-only isolated Git, actual per-file and shared count/byte cessation, later unattempted sources and mixed failure precedence. |
| RSP-TST-250–259 | Owner declaration error plus cross-source duplicate locations, namespace transfer with unchanged IDs and coverage, typed cross-source derivations and allocations, derived incoming edges and dependencies, external and unavailable targets, and definite missing targets when ownership is known. |
| RSP-TST-264–266 | Source-local intrinsic precedence with severity off, open incoming coverage, exact waiver use on the unified graph, unknown local usage and rejection of a foreign waiver. |
| RSP-TST-267–271 | Local candidate discovery without Git, foreign namespace and federation invocation rejection, federation init refusal, filtered validation and settings discovery, and the test-selected cross-source query with requirement-owner intersection. |
| RSP-TST-272–279 | Static full and local consultation, external references, CLI and Chrome owner selection, source-pair counts, authoritative direct and descendant coverage, qualified local observations and byte-equal relocated JSON and CSV for all three matrices. |
| RSP-TST-280–284 | Verified diagnostic-only generation, the three M5-PLAN-F01 outcomes, secondary-checkout destination refusal, equal relocated payload, and rejection of mismatched config and payload evidence. The authorization rehearsal exercised config outside Git, untracked and tracked, including comment-only digest changes. No deployment was performed. |
| RSP-TST-285–287 | Explicit standalone 0.4 plus legacy format regressions, exact versioned schema reads, installed discovery catalogue projection and guide export/check. |
| RSP-TST-288 | Successful authoritative and scoped results, qualified incomplete operational results, terminal CSV records, repeatable short writes, interrupted delivery and an observable flush failure after the full rendition. |
| RSP-TST-289–290 | Owner-specific committed source URLs with encoded Unicode and spaces. Selected Markdown records supplied distinct raster bytes for identical path spellings, and the portal rendered an escaping reference and unauthorized references inert. |

## Engineering collection

Validation at the owner-authorization baseline and after the lifecycle
disposition is recorded separately. At the candidate, both released 0.4.0 and
the installed candidate emitted identical standalone engineering JSON from an
ordinary clone of the same revision. Both exited 0 with 35 files, 599 records,
valid integrity and complete evaluation. Direct approved-definition coverage
was 249/249. Compared with the post-disposition baseline, zero stable
diagnostic identities were added or removed. The only retained identity is
`(APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE, RSP-REQ-030, addresses, RSP-UC-010)`.
Effective policies and waivers were identical. [Lifecycle evidence](../reviews/m5-lifecycle-validation.md)

## Remaining verification

The independent implementation review should examine the approved mutation
inventory against the executed slices. Remaining individual obligations
include the full source focus and population interaction across all portal
views, the full waiver and policy activation matrix, every TST-288 channel
and interruption row across formats, and the complete manual guide walkthrough.
Native macOS execution was not performed. Windows cases remain excluded under
the approved platform disposition. The old M1 report 0.1 golden procedures
do not apply to the current installed report format. No approval status of a
test definition or requirement was changed to account for these limits.
