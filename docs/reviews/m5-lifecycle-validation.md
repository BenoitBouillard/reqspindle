# M5 lifecycle disposition validation

The [owner authorization](m5-implementation-authorization.md) at
`1efbec1306257f20b0dd3444a2279ea0b0a42835` authorizes changing only the status
of RSP-UC-006 to approved and retaining RSP-UC-010 in draft. The artifact diff
contains that single status change.

Ran installed `reqspindle --version` and `reqspindle validate --project .
--format json` on Codex Cloud Linux x86_64 with Python 3.12.14. The installed
wheel was built from tag `v0.4.0`, resolving to
`c49e03b7f28cfd133aa9cf4b1ed8017d93e5275b`. Both runs used an ordinary
`git clone --no-local` of the authorization revision with its remote removed.
The second run used the same checkout with the authorized status change applied
in the worktree.

| Input | Exit | Files | Records | Integrity | Evaluation | Errors / warnings / infos / waived | Approved definition coverage |
| --- | ---: | ---: | ---: | --- | --- | --- | --- |
| Authorization revision | 0 | 35 | 599 | Valid | Complete | 0 / 26 / 0 / 0 | 249 of 249 |
| Status change applied | 0 | 35 | 599 | Valid | Complete | 0 / 1 / 0 / 0 | 249 of 249 |

Both diagnostic populations were complete. Effective policies, waivers and
coverage were identical. Policy compliance was non-compliant in both runs due
to non-blocking warnings.

Compared multisets keyed by rule, subject artifact, relationship type and
target. Every diagnostic had an explicit identity and warning severity. There
were zero additions and exactly 25 removals, all with rule
`APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`, relationship `addresses` and target
RSP-UC-006. The removed RSP-REQ suffixes were 028, 029, 030, 255–264, 269, 271,
273, 275–281, 296 and 298, matching the reviewed plan.

The single retained identity is
`(APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE, RSP-REQ-030, addresses, RSP-UC-010)`.
It retains the owner's temporary disposition, with its relationship intact and
without a waiver.
