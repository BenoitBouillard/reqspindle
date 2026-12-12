# M3.2 I4 verification results

The targeted Linux run exercised RSP-TST-200/201/202/210/211 against the installed I4 wheel. Tested tree before adding this evidence `ba88ec6a427ff7c4b4f745fb18e0822695036f85`. Wheel SHA-256 `cf2e048c187e194e819f265ef213ed9fd08559aeb14154cb31cf4504dd83f446`. Linux x86_64, Python 3.12.14, Git 2.56.1, pytest 9.2.0.

```text
python -m build --no-isolation --wheel --outdir /tmp/rsp-i4
python -m pip install --no-deps --force-reinstall /tmp/rsp-i4/*.whl
python -m pytest -q -rs tests/m32/test_onboarding.py tests/m32/test_cli.py
55 passed, 1 skipped in 17.96s
```

The skip was the Windows handle-sharing assertion on Linux. Default and custom starter trees, unborn and committed worktrees, malformed CLI invocations, nested and redirected destinations, operation boundaries for exclusive collisions and partial writes, manifest validation, no-Git guide export/check/update, mixed and forced updates, concurrent guide/manifest interference, no-clobber publication, hard-linked sibling preservation and real interruption/restart all ran. Fixtures compare expected paths, bytes, fingerprints and relevant file identities independently.

RSP-TST-209's cross-feature and guide reading checks continue in I5. The branch-scoped native write workflow schedules installed-wheel tests on macOS and Windows. Native feasibility and conformity remain an acceptance gate until the runner results are recorded.
