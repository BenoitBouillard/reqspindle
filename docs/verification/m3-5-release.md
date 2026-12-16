# M3.5 integration, ReqSpindle v0.5.3 and official publication

Date: 2026-12-16. Integration, tag, distributions and official portal publication
are complete. **The GitHub release is not yet published** (see below).

Authority: [integration and release](../reviews/m3-5-integration-release-authorization.md)
(`aca9c07fe443cd3d3c0d58d2811faaa6fc70ae83`) and
[portal publication](../reviews/m3-5-portal-publication-authorization.md)
(`8754a1523f221305d0c5dd1809c1ce61cbcdf98d`). Accepted implementation:
`9b68e2a92fda589be9f45007d724ed83bbb6503a`
([acceptance](../reviews/m3-5-implementation-acceptance.md)).

## Integration and source identity

`main` was fast-forwarded from `224c97cc424dc593196045e971285864c12cd3bd` to
`8754a1523f221305d0c5dd1809c1ce61cbcdf98d`, without squashing. Release
preparation is `fe856c41300abc5de3fee4dfa8d7e2c85a569f48` (tree
`f87a34c64d2652a78034ed0a797f2101de0a11ee`): version 0.5.3, README, roadmap,
[release notes](../../releases/v0.5.3.md) and the draft record RSP-REL-006, which
pins the integrated revision. The annotated tag `v0.5.3`, object
`d3ae05ba2d3b442fc850e5c355675f54c86224ec`, peels to `fe856c4`. `main` and the tag
were pushed atomically. Commits recording this evidence are documentary and do
not move the tag or change the portal source.

Local and remote `work-m5.1` remain at
`f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`. M5.1 reconciliation remains outstanding.

## Verification

Environment: local macOS 27.2 arm64, Python 3.11.7, Google Chrome 159.0.8154.59.

- **Change impact:** relative to `9b68e2a`, only the version, README, roadmap,
  release notes, release record and review records changed. No product source,
  schema, template or bundle changed, so no bundle was rebuilt.
- **Targeted tests** on the installed 0.5.3 wheel
  (`pytest tests/m35 tests/m34 tests/m32/test_onboarding.py tests/m2/test_cli_m2.py`):
  73 passed, 1 skipped (Windows only), 0 failed. This includes the offline
  installed schema inventory and the configuration-selected document builds.
- **Guides:** `docs` then `docs --check` report all three guides current; the
  installed Engineering Guide is identical to its source.
- **Distribution contents:** the wheel was built from the sdist of a clean clone.
  All 128 packaged files match across source, sdist, wheel and installed package.
- **Engineering baseline** (release executable, clean clone of `fe856c4`):
  success, integrity valid, compliant, 44 files, 635 artifacts, zero diagnostics,
  266/266 approved requirements covered by definitions (not execution approval).
  Against the accepted revision (634 artifacts) the only addition is RSP-REL-006
  and coverage is identical. No approval state or approved artifact changed.

Reused evidence ([M3.5 verification](m3-5-implementation.md), as accepted): full
regression (1,334 passed, 4 skipped at `2ba833e`), targeted correction tests,
M3.4 and M3.5 browser smokes, frontend checks and bundle reproduction. They were
not rerun.

## Distributions

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `reqspindle-0.5.3-py3-none-any.whl` | 2154431 | `b504154fcfc62765b93e9b175041f44fddf7754e8260ff49cf074b201658f827` |
| `reqspindle-0.5.3.tar.gz` | 2071111 | `faffcfc2c71cf89b173530bbc4716f8a4bebf38f037009496da67e99f6763a0e` |
| `SHA256SUMS` | 190 | `1fb5b5b92f8c1868a22a6f8c6c40ddf4a05fa4aac2a4157b8d8b8fe3daaac6b0` |

**Pending:** the GitHub release for `v0.5.3` does not exist yet, so no release URL
or uploaded asset digest has been verified. The release host has no `gh` CLI and
the browser used for publication was not signed in to GitHub. The files are in
`build/release-v0.5.3/dist/` of the release checkout.

## Official portal publication

The installed v0.5.3 executable built a clean clone of the `v0.5.3` tag with
`--require-publishable`: eligible, no reasons, clean workspace.
`verify_m3_output.py` passed. The real-collection consultation check passed at
root and nested mounts with all 635 catalogue IDs.

- Source: `fe856c41300abc5de3fee4dfa8d7e2c85a569f48`, generator 0.5.3.
- Generation ID: `d6929cbe7d6f491a704ae8f43e5eb4808a01204decfd42c5c2fe2bcfe02e35db`.
- Content fingerprint: `849d472e927246a9004bb5bc19a3a319b1df1fcbd6c9a7f4a3628c761afbc368`.
- Manifest SHA-256: `4c813f578f83b0cca1f584b9154a07251f960f09c56479eb58915b7dff0aa2e4`.
- Pages commit: `64fb9a5e5f0ba92c8bf9757c543a6e30debe6576`, a fast-forward of the
  v0.5.2 deployment `cc8cd1d359ea11d92f65d22ae5ab981da48670fc`.

The [official portal](https://benoitbouillard.github.io/reqspindle/) was verified
over HTTPS: all 679 published portal files are byte-identical to the verified
output. Live Chrome consultation confirmed version, generation, search, artifact
detail and global search, with no JavaScript errors or external requests. A first
file comparison did not complete because the verification script's Python had no
CA certificate bundle; it was rerun with the system bundle, certificate
verification enabled.

The ReqSpindle baseline declares no project documents, so this portal keeps the
previous output versions. Project documents are covered by fixture evidence.

## Limitations

One platform and browser, as accepted. ApiScale repositories were not modified.

Machine outputs and scripts are in the
[release evidence](m3-5-release-evidence/index.json).
