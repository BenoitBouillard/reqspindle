# M3 fifth independent review evidence

These records support the [fifth review](../../m3-specification-review-round-5.md) of `f923f8579c185fb8707a454774b288882520c8c9`. The released-tool JSON is unaltered. JUnit evidence preserves testcase outcomes and timings with runner hostname and full skip-source paths omitted.

Use clean ordinary Git clones at the three pinned SHAs, with history and the release tag. The command script checks all three revisions and the installed M2 version. Put a copy of this evidence directory and a candidate checkout named `spec` side by side under a scratch directory. Keep generated files outside the validated checkouts. Build/install wheels from the pinned release sources into distinct isolated environments. See the review and the package/version/digest files for the exact wheels used. Independently rebuilt wheel packaging bytes can differ.

```bash
bash evidence/reproduce-validation.sh "$M2_PYTHON" "$M2_CLONE" "$FOURTH_CLONE" spec evidence
"$M2_PYTHON" evidence/audit.py
python evidence/check-oracles.py "$ROUND_4_EVIDENCE"
```

The check-oracles script uses the archived round-four released configuration diagnostic as a field-absence control and the newly collected released rule catalogue. It derives finite specification cases rather than exercising M3 product behavior.

To repeat regression, run from each exact released clone with its matching installed wheel. The M2 source is `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3`; M1 source is `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`.

```bash
PYTHONDONTWRITEBYTECODE=1 "$RELEASE_PYTHON" -m pytest -q -p no:cacheprovider --junitxml="$SCRATCH_XML"
```
