# M3 fourth independent review evidence

This directory contains released-tool output, reproduction instructions and read-only review tooling for specification commit `58fbf01004027c4e67a869c969200481729d951f`, tree `4f42e798d4c8faf741f67acdc6aac7c873f19dc8`. See [the fourth report](../../m3-specification-review-round-4.md) for interpretation and limitations.

Use clean ordinary clones of the released and reviewed commits, with Git metadata inside each repository. The audit uses revision history, so retain the release tag and the previous candidate's commit. For local reproduction, place a copy of this evidence directory and a candidate checkout named `spec` side by side under a scratch directory. Keep generated evidence outside all three validated checkouts.

Build/install wheels from the pinned source commits in isolated virtual environments with the versions listed in `packages-m2.txt` and `packages-m1.txt`. The review reused already installed wheels, whose SHA-256 digests are recorded in `wheel-sha256.txt`. A separately rebuilt wheel can have different packaging bytes.

```bash
bash evidence/reproduce-validation.sh "$M2_PYTHON" "$M2_CLONE" "$THIRD_CLONE" spec evidence
"$M2_PYTHON" evidence/audit.py
"$M2_PYTHON" evidence/fixture-probes.py "$M2_CLI" spec evidence
```

The structural audit asserts the exact pinned revision data and records the two known legacy YAML/index reference mismatches. It does not certify semantic coverage. The fixture script clones the candidate into a temporary directory, replaces only fixture input files there, and uses the released executable. Its probes do not exercise an M3 build. Synthetic report bytes include the observed temporary-clone Git commit and dirty status; compare the asserted semantic observations when reproducing them.

For the regression recording, from each clean historical checkout use its matching installed wheel and Python. The previously accepted baselines are release M2 at `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` and release M1 at `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`.

```bash
PYTHONDONTWRITEBYTECODE=1 "$RELEASE_PYTHON" -m pytest -q -p no:cacheprovider --junitxml="$SCRATCH_XML"
```

JUnit evidence retains testcase names, outcomes and timings. Runner hostname and private skip-source paths were omitted. The third-review M1 failure and lock-excluded control are preserved under [round 3](../round-3/).
