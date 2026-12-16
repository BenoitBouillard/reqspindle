# M3.4 integration, ReqSpindle v0.5.2 and official publication

Date: 2026-12-16. The authorized integration, release and publication are complete.
[Owner authorization](../reviews/m3-4-integration-release-publication-authorization.md)
was recorded in Git at `3e31c3fd229f03a7e8b845505fe346e93f2f58c7` before integration.
The accepted implementation remains `a426587f0eb29344f40046227a0ab786159a8baa`
([acceptance](../reviews/m3-4-implementation-acceptance.md)); the validated
engineering baseline is `39625ba797f1fcf19c53f42f7eb30929a06f5fbc`.

## Integration and source identity

`main` was at `b0cc9a4b736365dfd51178e51740b9da275b284a`. It contained the
separately authorized [Mermaid controls enhancement](mermaid-controls.md)
(`89d2cf854c278068367ca7ea0fb3950646960653`) and its integration authorization.
Both histories are preserved, without squashing, by the merge commit
`415c9534e27ab65287d7118f125ba4ed4c293912`.

- Conflicts were limited to two shared portal templates. `status.css` keeps both
  the Mermaid action-menu/narrow-toolbar rules and the M3.4 document rules.
  The browser bundle `portal.js` was not taken from either branch. It was
  regenerated from the merged frontend sources with `npm ci` and `npm run build`
  under Node 26.15.0 and npm 11.21.3, with the unchanged lockfile. A second build
  reproduced it byte for byte. Typecheck was clean and the 14 Node tests passed.
  The other generated assets are identical to both parents, except `icons.svg`,
  which equals the M3.4 version because main did not change it.
- The Engineering Guide and frontend sources merged without conflicts. The guide
  contains both the M3.4 Engineering documents section and the controls text.
- Relative to the accepted M3.4 baseline, the only product changes are main's
  controls changes (`diagrams.ts`, guide, `status.css`, regenerated `portal.js`)
  and the version. Main's Mermaid source and smoke scripts are unchanged by the
  integration.
- `be375ad` and `cb54b28b06a16b69113cd9abff42c8bd26d099a7` adapt the M3.4 document
  smoke harness to the integrated controls (see below). Release preparation is
  `0a5c74e`: version 0.5.2, README, roadmap, [release notes](../../releases/v0.5.2.md)
  and the new RSP-REL-005 record. RSP-REL-005 pins the integration merge commit and
  remains draft. Publication does not approve any engineering definition.

The annotated tag `v0.5.2`, object `44674708266ba81366b7d55122fb545d3706b676`,
peels to the final verified revision `cb54b28b06a16b69113cd9abff42c8bd26d099a7`.
`main` and the tag were pushed atomically. The delivery-evidence commit containing
this record is documentary. It does not move the tag or change the portal's
pinned source revision.

Local and remote `work-m5.1` remain at
`f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`. They were not merged, rebased or
deleted. M5.1 reconciliation, including D9, remains outstanding.

## Merge-impact verification

Environment: the same local macOS 27.2 arm64 host with Python 3.11.7, Git 2.54.0,
Google Chrome 159.0.8154.59 through Playwright 1.58.2, and Node 26.15.0/npm 11.21.3.
Unless stated otherwise, all checks used the installed 0.5.2 wheel. That wheel was
built from the sdist of `0a5c74e`. The final distributions from `cb54b28` have
byte-identical contents (see below).

- **Full installed-wheel regression:**
  `pytest tests/m2 tests/m3 tests/m32 tests/m4 tests/m5 tests/m34`.
  Result: **1,324 passed, 4 skipped, 0 failed**. The four skips are three
  Windows-only tests and one test for the optional v0.3.1 reference interpreter.
  RSP-TST-203/206 passed. This full run was repeated because the integrated
  product differs from both tested candidates in packaged templates and the guide.
- **M3.4 browser smoke** (`m34-smoke.mjs`) on fresh `tests/m34` standalone and
  federated portals, with CLI JSON/CSV parity: **22 check groups passed**. These
  are the 20 accepted groups plus a new document-page controls check at both
  root and nested mounts. There were no external requests, page errors or
  browser storage.
- **Mermaid artifact-page smoke** (`mermaid-smoke.mjs`, including the RSP-TST-321
  controls harness and both installed-guide examples) on the M3.3/controls
  fixture: passed. The accepted same-origin image retrieval residual risk is
  recorded unchanged.
- **Mermaid lifecycle smoke:** three actual Chrome BFCache restorations passed.
- **Standard fixture portal smoke** (`RSP_ACCEPTANCE=1 portal-smoke.mjs`): passed at
  the root and `/review/m3`, with no external requests.
- **Installed guides:** `reqspindle docs` and `--check` report all three guides
  current. The installed Engineering Guide is byte-identical to its source.

**Harness adaptation (no product change and no weakened assertion).** On the
integrated wheel, the accepted M3.4 smoke stopped at three locators affected by
the authorized controls change. The product behaved as specified. The export
buttons now sit in the Diagram actions disclosure, so the smoke opens it first.
The diagram region's accessible name now begins "Diagram. Scroll or pinch to
zoom.", so the locator matches the keyboard instructions after that prefix. A
diagram block now has two `<details>` elements, so the invalid diagram's source
disclosure is located by its `diagram-source` class.

The shared controls harness could not be reused unchanged on the M3.4 guide
document, because its theme loop requires every diagram on the page to render and
that document deliberately contains an invalid diagram. A targeted check was added
instead. On the valid diagram of a document page, it covers keyboard use of the
actions disclosure, source copy, Escape, pointer-anchored wheel zoom without page
scrolling, and the narrow icon-only toolbar with accessible names. The first
attempt that reused the harness failed for this precondition reason; that attempt
is not counted as passed.

Reused evidence: the accepted M3.4 campaign covers the requirement-linked
document behavior, security, federation and RSP-TST-332. The Mermaid controls
verification covers the artifact-page controls. The M3.3 evidence covers native
rendering safety, and the traceability-smoke result was also reused. These were
not repeated beyond the checks above. No requirement, acceptance criterion,
policy or approval state changed.

## Engineering baseline

The release executable validated a clean clone of `cb54b28`. Result: success,
valid integrity, compliant, complete evaluation and diagnostics, 43 files,
634 artifacts and zero diagnostic identities. Definition coverage is 266/266
approved requirements, which is not execution approval. Compared by identity
with the accepted M3.4 baseline (`39625ba`), the only change is the added
RSP-REL-005. No existing record changed, the diagnostic sets are empty on both
sides, and coverage is equal. Compared with pre-integration main, the additions
are RSP-ADR-014, RSP-REQ-345–354, RSP-TST-325–332 and RSP-REL-005, and the
approved amendments RSP-REQ-152/246 and RSP-TST-123/232 are present.

## Distribution verification

A fresh sdist was built from the clean final revision. The wheel was built from
that extracted sdist and installed; the CLI reports 0.5.2. All 117 packaged files
match byte for byte across the source tree, sdist, wheel and installed package:
Python sources, schemas, templates, browser assets, notices and guides. The
contents of these distributions are identical to the tested distributions from
`0a5c74e`, file by file. Only the archive timestamps differ, because the
intervening commit changed only a smoke script that is not packaged. No separate
Node or Mermaid runtime is required.

[Published GitHub release](https://github.com/BenoitBouillard/reqspindle/releases/tag/v0.5.2)
(id 484307013) contains the wheel, sdist and SHA256SUMS. The uploaded sizes and
SHA-256 digests matched GitHub's asset metadata before the draft was published.
After publication, all three public downloads were retrieved and verified again,
including `shasum -c SHA256SUMS`.

| Distribution | Bytes | SHA-256 |
| --- | ---: | --- |
| `reqspindle-0.5.2-py3-none-any.whl` | 2134532 | `eb486d56c7c98189e734e7e9e4665daf16f17968b96c13591e4c967fdab481e8` |
| `reqspindle-0.5.2.tar.gz` | 2060231 | `548806e1d8a9f76586b41907846728b072f21e1556ddd0b9d4e3c792cd176449` |
| `SHA256SUMS` | 190 | `430aa6602f404c0f22afa9480f31e63db25c3e65a36f96d8da7e846037f44166` |

## Official portal publication

The installed v0.5.2 executable built a fresh clone of the `v0.5.2` tag with
`--require-publishable`. Generation was verified, the publication gate passed,
eligibility was true and the workspace was clean. `verify_m3_output.py` passed.
The output is byte-identical to the pre-tag gate build of the same revision.
The real-collection consultation check passed at root/wide/light and
nested/narrow/dark. All 634 catalogue IDs and every requirement lifecycle
population matched exactly across pagination, together with search, normalized
source, relationship exploration and local notices. There were no external
requests or JavaScript errors.

- Source: `cb54b28b06a16b69113cd9abff42c8bd26d099a7` (`v0.5.2`), generator 0.5.2.
- Generation ID: `19fac2b5297b69f7343bee2c7f7f2c559cd8ddfaeadd0e99c088bd379ecb4d6e`.
- Content fingerprint: `ce8db15a36ba299882dc59cc9b27b3d782b3d215c1d8ca10c0ca40e8e39ac72c`.
- Manifest SHA-256: `76138aed24b0d00c06b748f4279ba7999f7e6a3401837ecbc727ccc6e611344f`.
- Pages commit: `cc8cd1d359ea11d92f65d22ae5ab981da48670fc`. Its parent is the
  v0.5.1 deployment `64afaf2d25f8df1e8609e9caae5b838ef2d4ea88`, which remains in
  history. The deployment was a normal fast-forward after the gates passed.
  The branch holds the 678 verified portal files plus `.nojekyll`.
- Pages reported `built` for that exact commit.

The [official portal](https://benoitbouillard.github.io/reqspindle/) was checked over
HTTPS. All 678 manifest-owned files, including the manifest, match their expected
paths, sizes and SHA-256 digests. The live proof records generator 0.5.2 and the
clean tagged source. Live Chrome consultation confirmed the generation identity,
version, catalogue search, normalized artifact detail and the M3.4 global search
page. The Mermaid module is served as JavaScript. There were no JavaScript errors
or external requests.

The ReqSpindle baseline itself declares no documents, so the official portal keeps
the document-free output versions (D8). Document pages are covered by the
fixture-based verification above.

## Limitations

- One platform and browser, as accepted for M3.4.
- The traceability smoke and M5 federated smoke were not rerun. Their code paths
  are not affected by the merge, and the federated M3.4 browser pass covers the
  shared source and traceability surfaces.
- ApiScale was not modified. Its use of this release is a downstream activity
  outside this authorization.

Machine outputs and the verification scripts are kept in the
[release evidence index](m3-4-release-evidence/index.json). Local absolute paths
in copied outputs are replaced by `<scratch>`. Historical evidence and accepted
deviations keep their original revision bindings.
