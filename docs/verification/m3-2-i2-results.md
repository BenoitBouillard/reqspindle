# M3.2 I2 verification results

I2 implements RSP-REQ-200, 205, 206 and 213 as allocated and exercises the applicable CLI and transition portions of 226 and 227. I1 supplied the complete result authority. RSP-TST-200 was verified for the commands exposed in I2, with init, docs and next-id cases allocated to their own increments. RSP-TST-204 covered validation presentation, and RSP-TST-213 covered preservation of schema and catalogue capabilities.

- I1 entry commit d0356bf60f21d67f59db24fbd0c03a74797ddd9f.
- Tested I2 tree before adding this evidence file `96aa1c468482a231cd5832be2e4477cbdb2feff1`.
- Installed I2 wheel SHA-256 `c1cf8c01c568a881e49098b78a7fbd882295a9cad0960310b6d55a4258345801`.
- Linux x86_64, Python 3.12.14, Git 2.56.1, pytest 9.2.0. Installed v0.3.1 reference from 5d34895ddcc8baf87bba279481fd09f6034d6b5f. Interim wheel metadata still declares 0.3.1.

The I2 wheel was built from an ordinary local clone overlaid with the exact staged tree using `python -m pip wheel --no-deps --no-build-isolation` and installed with `python -m pip install --no-deps --force-reinstall <wheel>`. The process tests invoked the installed CLI. `RSP_BASELINE_PYTHON` pointed to the installed v0.3.1 interpreter.

```text
python -m pytest -q -rs tests/m32/test_cli.py tests/m32/test_empty.py::test_installed_v031_compatibility tests/m2/test_cli_m2.py tests/m2/test_restitution.py tests/m2/test_output_semantics.py tests/m3/test_portal_build.py
102 passed
```

One pytest plugin deprecation warning was emitted. Version, help, rules and config-only policies succeeded outside Git with empty PATH. Malformed invocations exited 2 with stderr usage and empty stdout. The installed text and JSON comparisons covered warning, blocking policy error, waived error, invalid artifact, exactly clipped diagnostics and operational HEAD failure. The modes agreed on selected diagnostic order, codes, severity, waiver state, logical locations, evaluation and diagnostics completeness, counts and outcomes. Only verbose text exposes full settings and results. The actor diagnostic and catalogue wording changed at the producer. The same article correction applies to the two interface rules. Report and catalogue schemas and rule capabilities were preserved. Existing transport recovery and portal build checks passed.

The accepted v0.3.1 validator ran `reqspindle validate --project <ordinary local clone with tested I2 tree> --format json`. It exited 0 with valid integrity, 445 artifacts across 28 files, zero errors and 81 existing warnings. The evidence Markdown file is outside the configured engineering artifact includes.
