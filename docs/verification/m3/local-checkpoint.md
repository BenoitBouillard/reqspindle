# ReqSpindle M3 local implementation checkpoint

The installed candidate was built from commit `94b82f79c3ce98ac7b99b2c98ae1b93dbe653f89`, tree `8e890fe65bc19f2b021686341e3ab0d8ca6787c5`. It includes the owner authorization at `15c52b8cf9e134a56465a91a5a165b6aa20238cc` and the merge of the approved `spec/m3` history at `5630d6a8657711a3dcb05925f1926d3b233a3c03`. Approved requirements, architecture records, acceptance definitions, plan and budgets retain their approved bytes.

## Observed results

| Check | Result |
| --- | --- |
| Historical M1 installed wheel, `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f` | 79 passed, one platform-specific skip |
| Released M2 installed reference wheel, `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` | 990 passed, one Windows-only skip |
| Candidate installed wheel, M2 and implemented M3 slices | 1,047 passed, one Windows-only skip |
| M2 regression fixture, candidate versus released M2 | Nine JSON payloads byte-identical across rules, policies, and clean, cycle, invalid, clipped, operational and Unicode controls |
| Ordinary clean checkout of the candidate, candidate versus released M2 | Exit 0 and byte-identical reports, 339 artifacts, 23 files, valid integrity, 68 warnings, zero errors |
| TypeScript and Node | Type checking succeeded. Five Node tests passed with canonical vectors, exact digests, immutable values and personal input boundaries |
| Chromium IndexedDB exploratory probe | Explicit activation, two-tab stale-token rejection, second project isolation and confirmed partition erase observed on Chromium 156.0.8078.79 |

The Linux host used kernel 6.18.64, overlayfs, Python 3.12.14, Git 2.56.1, Node 24.22.3 and npm 11.19.1. The sparse Cloud checkout advertises Git's `extensions.worktreeconfig` setting. Both wheels rejected that original checkout with identical exit 2 reports. Retesting used a clean ordinary clone at the same commit, with the original checkout configuration left intact. The approved Chromium download at `cdn.playwright.dev` returned HTTP 403. The installed browser served only for the exploratory probe.

The workspace evidence directory `/workspace/scratch/reqspindle-m3-local` contains the exact wheels and SHA-256 digests, Python JUnit results, TypeScript and Node logs, byte comparison payloads, ordinary checkout reports and browser probe. The evidence supports this local checkpoint.

## Implementation remaining

The current checkpoint includes WP01 contracts and readers, WP02 shared evaluation and result orchestration with a test backend, WP03 POSIX exclusion and rename primitives, WP04 raster/rendering and identity primitives, WP05 status and selected-diagnostic pages, and WP07 bounded input and a revision-checked IndexedDB adapter.

Managed destination authorization, journaling and recovery, native adapters and tests, connection to the public build command, exhaustive static consultation, and complete personal workspace operations remain open. Interactive consultation, feedback exchange, the final offline wheel and CI gate, and integrated verification are pending. The approved native ext4, NTFS and APFS observations must precede connection of real managed activation. Pinned browser, physical accessibility, performance and reproducibility observations and independent execution review remain pending. The local results do not settle the formal acceptance registry.
