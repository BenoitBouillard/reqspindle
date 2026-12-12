# M3.2 I3 verification results

RSP-TST-205–208 ran against the installed wheel on Linux x86_64 with Python 3.12.14, Git 2.56.1 and pytest 9.2.0. Tested implementation tree `402bd0e30a39b40d50071fa49137a53896d70946` before adding this evidence. Wheel SHA-256 `aa77dc52f789b9d1f736a8ee219b0af1967cb7ec9022877a1cb5cf9b66bc3b47`.

```text
python -m build --no-isolation --wheel --outdir /tmp/rsp-i3
python -m pip install --no-deps --force-reinstall /tmp/rsp-i3/*.whl
python -m pytest -q -rs tests/m32/test_next_id.py tests/m3/test_portal_build.py tests/m2/test_output_semantics.py
80 passed in 24.79s
```

- **205** covered all ten type/prefix selections, implicit and explicit namespace selection, exact decimal carry including 1,001 digits, empty YAML, Markdown, duplicates, obsolete and approved declarations, unrelated semantic errors and ignored mentions.
- **206** used the installed entry point with empty PATH and process/marker tripwires at the production command seam. A separate nested-directory fixture returned `DEMO-REQ-008` before and after creating the empty nested `.git` marker. Both exits were 0. Both JSON byte streams had SHA-256 `0f25d531160652f7d13672546db9eb1be1c2ecae0e420e62c96edeca51b75f1c`. The process tests also compared text output and exercised ignored, untracked, overlapping, case-sensitive and excluded paths.
- **207** exercised strict parsing, unavailable inputs and unsafe filesystem entries, including a symlink result with identical refusal with and without a nested marker. Reduced trusted budgets passed at the exact limit and refused one over. The exact enumeration result was unchanged by a case-variant marker. Windows-specific junction behavior was outside this Linux run.
- **208** detected changes to configuration, file population, root and file identity, and same-length bytes. The independent installed-schema and arithmetic oracles covered the wire contract, construction recovery, zero-byte delivery recovery and partial-delivery refusal. The schema rejects over-cap diagnostic arrays and the producer emits at most one reason.

The engineering collection from the approved revision was exported to a fresh ordinary Git fixture and validated with the I3 wheel. Exit 0, valid integrity, 445 artifacts across 28 files, zero errors and 81 warnings. The managed development checkout returned `GIT_INSPECTION_FAILED` under the existing validate backend, so the structural result came from the ordinary fixture. The engineering artifacts are identical to the approved revision.
