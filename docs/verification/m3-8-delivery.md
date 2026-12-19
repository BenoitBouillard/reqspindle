# M3.8 / v0.5.7 delivery evidence

The owner accepted candidate `7d9befd55bee52433f95d9c492e077bd69b9d87a` and authorized integration and release in the [G3 record](../reviews/m3-8-g3-release-authorization.md). The independently reviewed acceptance evidence is recorded in the [G3 closure](../reviews/m3-8-g3-independent-closure-review.md) and [implementation record](m3-8-implementation.md).

The accepted branch was integrated into `main` at `ae543649e62211aebebab1802daa4e2b1cd12e5d`. Release preparation is `108d1ef73eeb3e3244234a2dc4ff7bd7dd7280ed`; annotated tag `v0.5.7` resolves to that revision. The wheel and source distribution were built from its Git archive on macOS using Python 3.11 and `python -m build --no-isolation`; the wheel was built from the source distribution. All 68 application source files were compared byte-for-byte against both archives without mismatches.

The installed release wheel reported version 0.5.7 and validated the clean release checkout with 644 artifacts and zero diagnostics. The installed-wheel run of `tests/m4/test_boundaries.py` and `tests/m3/test_portal_build.py` passed 46 tests. Prior M3.8 verification remains bound to its recorded revisions and was not repeated in full.

The [GitHub release](https://github.com/BenoitBouillard/reqspindle/releases/tag/v0.5.7) was published on 2026-12-19 with the wheel, source distribution and SHA256SUMS. The three assets were downloaded from the published release; the downloaded checksum file matched the original and both archive checks passed. The remote annotated tag was verified to resolve to the release revision.

| Asset | SHA-256 |
| --- | --- |
| `reqspindle-0.5.7-py3-none-any.whl` | `a8a84e0ef6fd542d7e969cd34921b213f4af4f9372d1500808e9443b246954c7` |
| `reqspindle-0.5.7.tar.gz` | `4783ff36f0201a1c454ae63f3379cbd7d602f7cf158d124be3fc0b662e933856` |
| `SHA256SUMS` | `67c495c0dc1b5eec9fb2733113a381be1dff9ee23e88aee7d7df8b1e6c74a16e` |

The official Engineering Portal was neither regenerated nor published.
