# M3.2 I1 verification results

I1 covers RSP-REQ-203, 204 and the empty-input and compatibility portion of 227. This is execution evidence for RSP-TST-203 and the I1 portion of RSP-TST-213. The acceptance definitions retain their existing lifecycle status.

| Tested input | Identity |
| --- | --- |
| Owner arbitration revision | c8eb0c1789fa77e3827a13b1b1dc6432f37c1a7d |
| I1 tested tree, before adding this evidence file | e25691953ebccc9ab1a2ce38112bc435ef17c70e |
| Installed I1 wheel SHA-256 | 3ad161100cd98a0b7f87dfbcdde00fd398c8bd6912fbcbb1262549cf8cc9bd0a |
| Installed v0.3.1 reference revision | 5d34895ddcc8baf87bba279481fd09f6034d6b5f |
| Environment | Linux x86_64, Python 3.12.14, Git 2.56.1, pytest 9.2.0 |

The reference and I1 packages were built from separate source trees. The I1 wheel was built with `python -m pip wheel --no-deps --no-build-isolation` and installed into the candidate environment with `python -m pip install --no-deps --force-reinstall <wheel>`. I1 retains interim metadata version 0.3.1. The reference interpreter was selected explicitly through `RSP_BASELINE_PYTHON`.

```text
python -m pytest -q -rs tests/m32/test_empty.py tests/m2/test_regression.py tests/m2/test_integrity.py tests/m2/test_cli_m2.py tests/m2/test_output_semantics.py
102 passed, 1 skipped
```

The Windows junction fixture skipped on Linux. A pytest plugin emitted one deprecation warning. The historical discovery successor retained the inclusion, ignore, case, deduplication and path checks. It verified complete empty discovery where the original fixture checked rejection. Malformed structures, Markdown cardinality, unsafe and unreadable input, failed discovery and unresolved HEAD retained their existing classifications.

The installed CLI produced complete graphs for zero or nine processed files with zero artifacts and 15 policy rows. The nonempty control counted one processed file and one artifact. An unmatched waiver produced one warning with reason `artifact_missing`; an error override returned exit 1 with valid integrity and the same complete graph. The 43 rule identities and capability metadata matched the v0.3.1 catalogue. Only the two historical description fields for NO_ARTIFACTS changed, and the candidate emitted no such diagnostic.

The installed schema bytes matched their source files. Structural comparison with the installed v0.3.1 schemas found exactly two deltas, each a removal of `minItems: 1`. The YAML input delta is at `#/properties/artifacts`, and the separately approved report delta is at `#/$defs/graph/properties/artifacts`. The candidate schema accepted valid v0.3.1 reports. Both schemas accepted nonempty and unavailable controls. The v0.3.1 schema rejected both new complete empty reports specifically at the graph artifacts cardinality. The draft release notes disclose both asymmetries.

The installed v0.3.1 validator ran `reqspindle validate --project <ordinary local clone with tested I1 tree> --format json`. It exited 0 with valid integrity, 445 artifacts across 28 files, zero errors and 81 existing warnings. The evidence Markdown file is outside the configured engineering artifact includes.

I1 exit criteria are satisfied. Final suite, native platform, installed distribution and browser evidence remain allocated to the approved later increments.
