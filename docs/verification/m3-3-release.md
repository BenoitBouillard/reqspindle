# M3.3 integration, ReqSpindle v0.5.1 and official publication

Date: 2026-12-15. All three owner-authorized actions are complete.
[Owner authorization](../reviews/m3-3-integration-release-publication-authorization.md)
was recorded in Git at `e24d475a168aef1a085f7cf9b2df66af1bc958aa` before integration.
The accepted implementation remains `24b3c594a3df90466881e0f89ab2ca655af59301`,
with [acceptance recorded](../reviews/m3-3-implementation-acceptance.md) at
`3a47f9fb913b44aac15be520eda33bc7ef000cc1`.

## Integration and source identity

`main` advanced from `5149830dc4805e049505a82f93b9ae05eaaa914d` through the
accepted history and authorization without squashing, conflicts or product changes.
Release preparation is commit `36291532f837ff1de153e24f2833dfbe9c56f26d`.
Only version metadata, README/roadmap, release notes and the new RSP-REL-004
record were changed after authorization. The accepted `src`, `frontend`, `schemas`
and `tests` trees remain byte-identical. RSP-REL-004 records the integrated source
pin and remains draft; publication does not approve an engineering definition.

The annotated tag `v0.5.1`, object `c6f7e0bf82cd83e0e319e7ffcda7fc103af3ed30`,
peels to the exact release preparation commit. `main` and the tag were pushed
atomically. The delivery-evidence commit containing this record is documentary;
it does not move the release tag or change the portal's pinned source revision.

Local and remote `work-m5.1` remain at
`f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`. They were not merged, rebased or deleted.

## Distribution verification

A fresh sdist was built from the clean release revision. The wheel was built from
that extracted sdist and installed in the existing local verification environment.
CLI version is 0.5.1. Every Python source, schema, template, browser asset, notice
and guide was compared across the source tree, sdist, wheel and installed package.
The bytes matched. Dependencies and generated frontend bytes were not changed or
rebuilt for release. No additional user Node/Mermaid runtime is required.

[Published GitHub release](https://github.com/BenoitBouillard/reqspindle/releases/tag/v0.5.1)
(id 483917441) contains the wheel, sdist and SHA256SUMS. The three uploaded sizes
and SHA-256 digests matched GitHub's asset metadata before the draft was published.
All three public downloads were then retrieved and verified again.

| Distribution | Bytes | SHA-256 |
| --- | ---: | --- |
| `reqspindle-0.5.1-py3-none-any.whl` | 2098269 | `277a3b5a47f3b6305eeaf105348f46ec51e33fc735ed5aec72ae99c9f168cd0d` |
| `reqspindle-0.5.1.tar.gz` | 2035794 | `6e0c951e2ef1a08d5f3f861bb61ad4411bb0489d9a52034a66b25ef40a221834` |
| `SHA256SUMS` | 190 | `cc5325b2f52889e7d828427b0bedddd8ea9a4ef37a60d3eda56339cd06216d92` |

## Release-specific verification and reuse

Environment: the same local macOS 27.2 arm64, Python 3.11.7, Git 2.54.0 and Google
Chrome 159.0.8154.59 used for the accepted implementation. Actual Node 26.15.0/npm
11.21.3 deviations and the accepted esbuild development-server advisory remain
unchanged. No additional platform campaign was run.

- Installed-wheel selection `tests/m3/test_mermaid.py`,
  `tests/m3/test_portal_build.py` and `tests/m32/test_cli.py`: **54 passed**.
- The release executable validated 39 files and 614 artifacts with zero diagnostic
  identities, valid integrity, compliant policies and complete evaluation and
  diagnostics. The only added engineering record is RSP-REL-004. All 613 existing
  records and the diagnostic set are unchanged. Definition coverage remains
  256/256 approved requirements; this is not execution approval.
- The actual self-hosted portal passed wide/light root and narrow/dark nested
  consultation. All 614 catalogue IDs and every requirement lifecycle population
  were collected across all pages and matched the proof exactly. Search,
  normalized artifact source, relationship exploration and local notices passed
  without external retrieval or JavaScript errors.
- The existing fixture-oriented portal/browser/explorer smoke passed at root and
  nested paths using a fresh v0.5.1 fixture build, with no external requests.
- The release wheel rendered the two-block lifecycle fixture and passed three
  actual Chrome BFCache restorations (back, forward, back). Rendering, SVG/PNG
  export recovery, lazy visibility and owned-resource cleanup passed. The three
  simulated timing cycles and held-result checks remain explicitly distinct from
  real cache restoration in the retained execution output.

The original implementation and correction evidence remains applicable: production
code, browser bundle, security settings, syntax support, source handling, guides,
formats and dependencies are unchanged. The accepted full regression campaign,
M3.3 family/export/security checks, federation/traceability evidence and dependency
review were reused; a full regression suite was not repeated for a metadata-only
release. The owner-accepted TST-203/TST-206 failures, deferred BFCache automation
recommendation, Windows exclusions and residual native-renderer limitations remain
as accepted. No criterion, policy or artifact approval was weakened or changed.

One verification-method limitation was encountered and retained: running the
historical fixture-oriented portal smoke directly on the real 614-artifact portal
failed its hard-coded single-page status expectation. It expects `Page 1 of 1`
after resetting a 294-requirement catalogue, while this collection spans multiple
pages. No product fix or assertion weakening was applied. The same script passes
on its intended fixture. The separate real-collection check verifies exact complete
ID sets through pagination, covering the applicable consultation assertions on the
release portal. This is a method/precondition mismatch, not a passed invocation.

## Official portal publication

The installed v0.5.1 executable built the clean release commit with
`--require-publishable`. Generation was verified, the explicit publication gate
passed, publication eligibility was true, and the complete inventory, source pin
and clean workspace were verified before deployment.

- Source: `36291532f837ff1de153e24f2833dfbe9c56f26d` (`v0.5.1`).
- Generation ID: `c118c920bb19d0cb58d5d37121c45a60bed047fa63154a063475875cb955c968`.
- Content fingerprint: `f441ec6cb351ddc4af603268758d5ddfe4d736732e242b7e8517515a0cd7eecc`.
- Manifest SHA-256: `8e59849d49e5051dbfc7b3358b3a1070baf6096ef65d8f0b6374c0047363f2ce`.
- Pages commit: `64afaf2d25f8df1e8609e9caae5b838ef2d4ea88`, parent
  `662f14a9800a8bd48e37fdd984a134c0c8994af4`. The prior authorized deployment
  remains in history. Deployment was a normal fast-forward update after the gates
  passed; no forced history rewrite was used.
- Pages reported `built` for that exact deployment commit. The branch contains the
  654 verified portal files plus the `.nojekyll` hosting control file.

The [official portal](https://benoitbouillard.github.io/reqspindle/) was checked over
HTTPS: all 654 manifest-owned files, including the manifest itself, match expected
paths, sizes and SHA-256 digests. The live proof records generator 0.5.1 and the
clean tagged source. Live Chrome consultation confirms the generation identity,
version, search and normalized artifact detail with no JavaScript errors or
external requests. The Mermaid module is served as JavaScript. No distribution or
live-publication verification failure remains.

Machine outputs, commands and evidence digests are retained in the
[release evidence index](m3-3-release-evidence/index.json). Historical evidence and
accepted deviations retain their original revision bindings.
