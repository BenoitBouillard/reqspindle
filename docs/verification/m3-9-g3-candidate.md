# M3.9 — G3 candidate

Implementation and test revision `a9e2701d7ed30c1a0c773677a7f85b66eec3c910` on `codex/m3.9-g1-g2`, based on v0.5.7 delivery baseline `ffbc07722962a7ed2303c0fd3f01300ab6c238b2`. The [owner approval](../reviews/m3-9-g1-g2-approval.md) covers [D01–D04](../planning/m3-9-decisions.md). Commit `4546ce9` applied the exact approved RSP-REQ-355 and RSP-TST-327/333/284 amendments, retaining their lifecycle states and typed links.

List and Tree use declaration order for document-bearing sources. List uses accessible source sections in federation and presents configuration-selected documents first in their declaration order. The shared Documents entry follows the saved mode, while each view retains its canonical URL. Only a federated project with at least two document-bearing sources uses normalized-input and proof versions 8 or 9. The new proof domains use the existing portal-data 0.5 or 0.7 format and the existing federated document manifest and build result formats.

## Verification

macOS 27.2 arm64, Python 3.11.7, Git 2.54.0, Node 26.15.0 and Chrome 159.0.8154.112. The local v0.5.7 candidate wheel has SHA-256 `4d191c755dae56e5f15dbb4d5780247a86c3f4ea539c1ca5073e9797d1c53225`. All 136 packaged product files were compared byte for byte with the implementation revision.

| Obligation | Observed result |
| --- | --- |
| Python regression | `python -m pytest -q -rs tests/m2 tests/m3 tests/m32 tests/m34 tests/m35 tests/m36 tests/m4 tests/m5 tests/m38` on the installed wheel passed **1,366 tests**, with four skips in 356.13 seconds. The skips cover three Windows-only checks and one optional v0.3.1 reference interpreter. |
| RSP-TST-327 and RSP-TST-284 | The M3.4 and M3.5 Python tests and `frontend/test/m35-smoke.mjs` passed. Verified both federation document tiers, standalone and source-local consultation, keyboard focus and grouping at 375 px, source and document order, deduplication, nested Tree order and CLI/portal traceability export parity. Reordering two document-bearing sources changed the generation identity with identical validation, matrix and document membership facts. Moving a source without available documents produced byte-identical output. |
| RSP-TST-333 and RSP-TST-335 | `frontend/test/m36-smoke.mjs` and `frontend/test/m38-smoke.mjs` passed. Verified List/Tree storage, reload, browser restart, direct links, actual Chrome back/forward-cache restoration, same-origin path isolation, denied and full storage, an empty catalogue and preview regeneration. The general `frontend/test/portal-smoke.mjs` passed for a 56-file portal at the root and under a nested path, with no external requests. `npm --prefix frontend run typecheck` passed and `npm --prefix frontend test` passed all 14 tests. |
| RSP-TST-059/233/283/286/331/334 | The Python regression covered destination safety, versioned output and preview scheduling. A targeted local exercise replaced v0.5.7 baseline portals with proof v5 and v7 with their candidate successors v8 and v9, then replaced each successor again. Both tiers retained technical publication eligibility. Unrelated contents were refused with `OUTPUT_DESTINATION_REJECTED` and preserved. The older-format and native Linux replacement evidence in [M3.8](m3-8-implementation.md) applies to unchanged paths. |
| Engineering validation | Installed candidate `reqspindle validate --project <clean clone> --format json` exited 0 at the implementation revision. The baseline and candidate have 52 files, 644 artifacts, identical empty diagnostic identity sets and 268/268 assessed requirements covered. Graph comparison confirmed that only the four authorized definitions changed. |

Independent review was omitted under the approved tailoring. The current campaign used the single local environment above. No unresolved deviations or new residual risks require owner disposition.

Request G3 acceptance of the implementation and verification identified here and authorization to integrate that scope into `main`. Release and official publication require separate authorization.
