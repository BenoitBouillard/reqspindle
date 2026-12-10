# Historical M1 installed-wheel execution

- Tested revision: `2951b8b4fb3fc594e91dedef84fec1ca6606ba3f`
- Environment: Linux 6.18.64 x86_64, CPython 3.12.14, Git 2.56.1, pytest 9.2.0
- Wheel SHA-256: `d945f676eba08341236228f1801921374aeff185930660c64aa21f7567d68286`
- Command: `python -m pytest -q -ra --junitxml=/tmp/reqspindle-m1.xml` in the detached historical checkout, using the separate wheel environment
- Result: 79 passed, 1 skipped in 7.97 s. The Windows junction case requires Windows.
- Raw JUnit SHA-256: `ea10cf0f1d4ab9fcc73b2aa056744f4ffcd3916cef2fc71e84d01454c6a6ab48`
