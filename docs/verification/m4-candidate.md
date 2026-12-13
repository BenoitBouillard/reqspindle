# M4 candidate verification

## I1 Mixed-version authoring

Baseline 2544ec11346ad46774a5fca27dbd1c6dcfa59fe0. On Cloud Linux x86_64, Python 3.12.14, installed the source-built wheel in an isolated virtual environment. Ran `python -m pytest -q -rs tests/m4/test_authoring.py tests/m2/test_integrity.py tests/m32/test_next_id.py`. Result 99 passed, one native Windows junction case skipped under the approved platform amendment. The authoring cases cover mixed typed endpoints, duplicate identity across versions, YAML/Markdown precedence, ordered references and representative syntax refusals, and installed next-id 0.1. The separate historical `tests/unit/test_parsing.py` could not collect because it imports the removed `Report` class. It is outside the adopted M2/M3/M3.2 regression inventory.

Pending integration assertions for RSP-TST-217/218/228/232: I3 owns current graph serialization and readback of mixed records; I5 owns portal procedure presentation, configured links, dirty HEAD disclosure, inert reference behavior, and no-probe/no-prefetch evidence. I6 owns final wheel and baseline compatibility evidence.
