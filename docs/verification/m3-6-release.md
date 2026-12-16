# M3.6 — ReqSpindle v0.5.4 delivery and official publication

Date: 2026-12-16. **The v0.5.4 GitHub release and the official Engineering Portal
are published and verified.**

Authority: [release authorization](../reviews/m3-6-release-authorization.md)
(`986760213c81dee88704a7362455c22ca1e5f14a`), following
[G3 acceptance](../reviews/m3-6-implementation-acceptance.md) of candidate
`48dca143dce0d03da910fd8fdbe14ba235ad298a`.

## Source identity

| Item | Value |
| --- | --- |
| Integrated source pin (RSP-REL-007) | `c4cb0c39d5cae5bca4ab473fefa073dc69fbe2fd` |
| Release revision | `6d5e32a244c83a38c06925c6fd126a65521d7d1f` (tree `cb765fa924a05b11e0d746f9318c08f2b8e72e07`) |
| Annotated tag `v0.5.4` | object `87f348f154995be453ad62641ef7ae6ca3decb92`, peels to the release revision |

Release preparation changed the version, README, roadmap and added the draft
record RSP-REL-007. The release notes and the authorization were already on
`main`. `main` and the tag were pushed atomically, as fast-forwards. The commit
adding this record is documentary; it does not move the tag or change the portal
source. `work-m5.1` remains at `f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`;
M5.1 reconciliation remains outstanding.

## Verification

Environment: local macOS 27.2 arm64, Python 3.11.7, Node 26.15.0, Google Chrome
159.0.8154.59. Executed by the implementing agent.

- **Change impact:** relative to the accepted baseline `c4cb0c3`, only the
  version, README, roadmap, release notes, release record and authorization
  changed. No product source, schema, template or bundle changed; no bundle was
  rebuilt.
- **Distribution contents:** the wheel was built from the sdist of a clean clone
  (`build` 1.6.1). All 129 packaged files match across source, sdist, wheel and
  installed package.
- **Targeted tests** on the installed 0.5.4 wheel in a fresh environment
  (`pytest tests/m36 tests/m32/test_onboarding.py tests/m2/test_cli_m2.py`):
  62 passed, 1 skipped (Windows only), 0 failed. This includes the offline
  installed schema inventory.
- **Guides:** `docs` then `docs --check` report all three guides current and
  identical to their sources. A first attempt was refused because its
  destination was inside the repository, which the export guard forbids; it was
  repeated outside.
- **Portal generation and consultation:** fixtures built by the installed wheel;
  the M3.6 smoke passed all 15 check groups, including presentation preferences.
- **Engineering baseline** (release executable, clean clone of the release
  revision): success, integrity valid, compliant, 47 files, 638 artifacts, no
  diagnostics, 267/267 approved requirements covered by definitions (not
  execution results). Against the accepted baseline (46 files, 637 artifacts)
  the only addition is RSP-REL-007. No record was changed or removed; coverage
  and policy results are identical; the only other graph difference is the empty
  incoming-relationship entry of the new record.

Reused evidence, not rerun: [final M3.6 validation](m3-6-final-validation.md),
[G3 corrections](m3-6-g3-corrections.md) (1,343 passed, 4 skipped, 0 failed, and
browser smokes) and the [implementation record](m3-6-implementation.md).

## Distributions and GitHub release

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `reqspindle-0.5.4-py3-none-any.whl` | 2159442 | `31d13f820b4f9a3d72cbeef77cdd560f037deaf3c5c5b445e9d1e7f3767b1ad0` |
| `reqspindle-0.5.4.tar.gz` | 2076188 | `f7e58c1ec2736f115620afca4d6780e0c2efdeb7e46ec21c14da6c8232d8ad6c` |
| `SHA256SUMS` | 190 | `a9894d5e490ecad63742503b0ce2a46a59825d29d3376f307c7c495ca951f065` |

[ReqSpindle v0.5.4](https://github.com/BenoitBouillard/reqspindle/releases/tag/v0.5.4),
published 2026-12-16T21:34:18Z, not a prerelease. The three assets were uploaded
to a draft, downloaded, compared byte for byte, then published; GitHub's asset
digests equal the values above. The release description is the prepared notes
with their relative links made absolute at the tag.

## Official portal publication

The installed v0.5.4 executable built a clean clone of the `v0.5.4` tag with
`--require-publishable`: eligible, no reasons, clean workspace.
`verify_m3_output.py` passed. The consultation check on the real collection
passed at root and nested mounts with all 638 catalogue IDs, including column
selection, reset and compact navigation. A search of the output found no home
directory path, temporary path or owner email address.

- Source: `6d5e32a244c83a38c06925c6fd126a65521d7d1f`, generator 0.5.4.
- Generation ID: `c057ebcd75ab1a1ba0706cab59aeb6cd897c7d9f5fe3b1b56c88ae67b733549f`.
- Content fingerprint: `623f81093f340508deaaf097ff6369f2b52fa208a31633bb75febac7dba7d7f4`.
- Manifest SHA-256: `6c143524c87304406e12f235511ca07a3dbbf8ec4e3cd203518dd5db25c3dd92`
  (686 inventory entries; 687 files with the manifest).
- Pages commit: `55da20b5b1ba14f3f8e82f0cdede78d4a8d00c2f`, a fast-forward of the
  v0.5.3 deployment `64fb9a5e5f0ba92c8bf9757c543a6e30debe6576`. It holds the
  verified output and the existing `.nojekyll`.

The [official portal](https://benoitbouillard.github.io/reqspindle/) was verified
over HTTPS: all 687 published files are byte-identical to the verified output.
Live Chrome consultation confirmed version, generation, search, artifact detail,
global search and a persisted then reset column selection, with no JavaScript
errors or external requests.

## Limitations

One platform and browser. The limitations accepted at G3 remain, including the
temporary Test executions status presentation deviation, deferred to M7; they are
not counted as passes. ApiScale repositories were not modified.

Machine outputs and scripts are in the
[release evidence](m3-6-release-evidence/index.json).
