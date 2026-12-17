# M3.7 — ReqSpindle v0.5.5 delivery and official publication

Date: 2026-12-17. **The v0.5.5 GitHub release and the official Engineering Portal
are published and verified.**

Authority: [G3 acceptance and release authorization](../reviews/m3-7-g3-release-authorization.md)
(`92f0ce5ce7cb469a494e5a863cced0fda1b9b979`). Independent G3 review was omitted
under the owner-approved tailoring; no independent G3 verdict is claimed.

## Source identity

| Item | Value |
| --- | --- |
| Integrated source pin (RSP-REL-008) | `92f0ce5ce7cb469a494e5a863cced0fda1b9b979` |
| Accepted product implementation | `7c331c361bf1c247a609826d55937b6dbcf1b6f8` |
| Release revision | `c8022db051ca80c3cd428c5c217b68ea8b6e3ef2` (tree `926b1f49c2be3976a0dab81945ecdee1d8ed4fc4`) |
| Annotated tag `v0.5.5` | object `d4df20636c56b7f3fe3ae003c9ac8b535f8abf99`, peels to the release revision |

`origin/work-m3.7` was verified at the authorized revision, and `main`
(`77d4731`, v0.5.4) fast-forwarded to it. Release preparation then changed the
version, README and roadmap and added the release notes and the draft record
RSP-REL-008 (`next-id` reported it as the next available ID). `main` and the tag
were pushed atomically as fast-forwards. No v0.5.5 tag or release existed
beforehand. `work-m5.1` remains at `f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`;
M5.1 reconciliation remains outstanding. The commit adding this record is
documentary and does not move the tag or the portal source.

## Verification

Environment: local macOS 27.2 arm64, Python 3.11.7, Node 26.15.0, Google Chrome
159.0.8154.59. Executed by the implementing agent, using the installed 0.5.5
wheel (built from the sdist of a clean clone) in a fresh environment.

- **Change impact:** after the authorized revision only version, README, roadmap,
  release notes and the release record changed; no product source, schema,
  template or bundle changed.
- **Distribution contents:** all 129 packaged files are identical across source,
  sdist, wheel and installed package.
- **Targeted tests** on the installed wheel: `tests/m36`, `tests/m32/test_onboarding.py`,
  `tests/m2/test_cli_m2.py`: 62 passed, 1 skipped (Windows only); `tests/m3`: 81 passed.
  The full Python regression was **not** repeated; its 1,343 passed / 4 skipped
  result remains attributed to `202e7b2`, as recorded at G3.
- **Browser smokes** against fixtures built by the installed wheel: M3.6 smoke 15
  groups and M3.7 smoke 19 groups passed; `portal-smoke` passed on the plain,
  paginated and clipped portals (56, 184 and 54 files, no external requests).
- **Guides:** `docs` and `docs --check` report all three guides current (the
  first attempt was refused because the destination was inside the repository;
  repeated outside).
- **Engineering baseline** (installed executable, clean clone of the release
  revision): success, integrity valid, compliant, 48 files, 639 artifacts, no
  diagnostics, 267/267 assessed requirements covered by definitions (not
  execution results). Against the accepted baseline `77d4731` (47 files, 638
  artifacts) and against the starting revision, the only addition is
  RSP-REL-008; RSP-REQ-167 and RSP-TST-135 differ from the starting revision
  only by the authorized M3.7 amendments and are unchanged from the baseline.
  Diagnostics, coverage, policy results and the policy report are identical;
  the only graph difference is the empty incoming entry of the new record.

Reused, not repeated: [specification validation](m3-7-specification-validation.md)
and [implementation evidence](m3-7-implementation.md).

## Distributions and GitHub release

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `reqspindle-0.5.5-py3-none-any.whl` | 2161730 | `c26bf1312eaf0574fd6f32006cecf9aab9b7b803d598d18ada79a0a781b5d69c` |
| `reqspindle-0.5.5.tar.gz` | 2078517 | `01d675409d575b8bf2fe900251389ec8bf31e9aed13468ab52b566d24e4ae237` |
| `SHA256SUMS` | 190 | `58d50a4c8a7179fc79c83dd8327634a8408b73ee52e3461e27afda92b98d9d66` |

[ReqSpindle v0.5.5](https://github.com/BenoitBouillard/reqspindle/releases/tag/v0.5.5),
published 2026-12-17T20:25:16Z, latest, not a prerelease. The assets were
uploaded to a draft, downloaded and compared byte for byte, then published;
GitHub's asset digests equal the values above. The description is the release
notes with relative links made absolute at the tag.

## Official portal publication

The installed v0.5.5 executable built a clean clone of the `v0.5.5` tag with
`--require-clean --require-publishable`: verified, eligible, no reasons, no
diagnostics. `verify_m3_output.py` passed. The consultation check on the real
collection passed at root and nested mounts with all 639 catalogue IDs. A search
of the output found no home directory path, temporary path or owner email.
(A first build into the repository's `build/` directory was rejected by the
output-destination guard and repeated outside.)

- Source: `c8022db051ca80c3cd428c5c217b68ea8b6e3ef2`, generator 0.5.5.
- Generation ID: `0483865b839cd38e238a65486c4d49ba9e6b8aad60e5c319dcbe02b435aa4c90`.
- Content fingerprint: `71a119ccb786866b1b7f97461def7385e8242a70b95324684629d1fb674e4767`.
- Manifest SHA-256: `16c37ec50a3db3ee5e5177343075de309bc961befaa3c0b3323dc369623b33a2`
  (687 inventory entries; 688 files with the manifest).
- Pages commit: `8af4524e616521f1f2f1c906e6a7309b1c0ae48f`, a fast-forward of the
  v0.5.4 deployment `55da20b5b1ba14f3f8e82f0cdede78d4a8d00c2f`, holding the
  verified output and `.nojekyll`.

The [official portal](https://benoitbouillard.github.io/reqspindle/) was verified
over HTTPS: all 688 published files are byte-identical to the verified output
and the live generation ID and generator version match. Live Chrome consultation
confirmed version, generation, search, artifact detail, global search and
persisted then reset column selection, with no JavaScript errors or external
requests. The live check did not specifically exercise the M3.7 print and
filter-removal behavior, which was verified on fixtures above.

## Limitations

One platform and browser. The limitations accepted at G3 remain (Chrome-only
print checks, omitted native print dialog and other smokes, clipped exploration
print, best-effort direct browser printing, active diagram theme); they are not
counted as passes. ApiScale repositories were not modified.

Machine outputs and scripts are in the
[release evidence](m3-7-release-evidence/index.json).
