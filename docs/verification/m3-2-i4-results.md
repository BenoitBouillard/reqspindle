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

## Native execution

The [initial run](https://github.com/BenoitBouillard/reqspindle/actions/runs/49023574471) at `8634562a1ce903063d1193d60280f75f4a271c67` passed on macOS and exposed a Windows ancestor-pinning failure. An attribute-only directory handle permitted the test rename. I4 follow-up `07202c2d9bf100c7347a0c85b015799ac19a2cef` requests directory-list access so the share-delete restriction is enforced.

The [corrected run](https://github.com/BenoitBouillard/reqspindle/actions/runs/49023953603) built and installed the wheel on each runner and executed `python -m pytest -q -rs tests/m32/test_onboarding.py --junitxml=evidence/junit.xml` with CPython 3.12.10 and pytest 9.2.0.

| Native host | Result | Installed wheel SHA-256 |
| --- | --- | --- |
| [macOS 15 arm64, APFS, Git 2.56.1](https://github.com/BenoitBouillard/reqspindle/actions/runs/49023953603/job/150791931796) | 34 passed, one Windows-only sharing assertion skipped | `4f1d76121c14392e20f46e9518799fd2b85ef524321473b224e97fd8fed1ffed` |
| [Windows Server 2025 x64, NTFS, Git 2.56.1.windows.2](https://github.com/BenoitBouillard/reqspindle/actions/runs/49023953603/job/150791932070) | 35 passed, zero skips | `387038231dd3fe82d49427fb33a323536cb10265346cdf0a143048df2efc221c` |

Both hosts exercised the installed operations, exclusive collision and no-clobber publication, repeated guide/manifest checks, hard-linked sibling preservation and process interruption/recovery. The macOS run detected a relocated ancestor and preserved its contents. Windows denied the ancestor rename, rejected the junction and unsafe link targets, and refused replacement with a competing handle denying share-delete. Force preserved externally changed state when detected.
