# M3.2 I5 verification results

RSP-TST-209 and RSP-TST-212 ran on Linux x86_64 with Python 3.12.14, Git 2.56.1, pytest 9.2.0 and headless Google Chrome 159.0.8154.58. The installed I5 wheel had SHA-256 `c897674eb9e7f28dd174f2ca0f7302e2e5be6bb7d8fb7062c26c92fe202ae931`. It included the I5 portal change and the Linux I4 backend. The Windows-only handle correction was tested separately in the [native run](m3-2-i4-results.md#native-execution).

```text
python -m build --no-isolation --wheel --outdir /tmp/rsp-i5
python -m pip install --no-deps --force-reinstall /tmp/rsp-i5/*.whl
python -m pytest -xq --basetemp /tmp/rsp-i5-pytest tests/m32/test_onboarding_portal.py
5 passed in 41.84s
RSP_BROWSER_EXECUTABLE=<Chrome> node frontend/test/m32-empty-smoke.mjs <zero> <nine> <partial> <diagnostic>
8 fixture/mount checks passed
```

- **209.** Set up an isolated reference install from `reqspindle @ git+https://github.com/BenoitBouillard/reqspindle.git@v0.3.1`, resolving `8cb014b81d9d76e8d335f57e81ce8156e78f0e6a`. Used the installed candidate to initialize an unborn project, commit, validate empty input, allocate an actor ID with Git absent from PATH, add two actors and a use case, and build. The policy progression was two not applicable, then one pass and one warning, then an error and finally one info with status override. The packaged French example validated separately. A bounded adoption fixture retained README.md and AGENTS.md bytes.
- **212.** The 24-cell grid crossed two empty input populations, clean/dirty provenance, configured cleanliness on/off and all three publication policies. Cleanliness decisions matched the independent expectation. The blocking waiver gave a complete engineering graph and blocked only the validated policy. Partial input generated an engineering portal, normal invalid input generated diagnostic-only output and the unborn operational fault generated no output. Injection before delivery and after partial stdout preserved generation evidence while failing result delivery.
- **212 browser.** Chrome served installed output over loopback at root and `/nested/project`. Both empty fixture types showed authoritative zeros and accessible empty catalogues, graph and hierarchy. Diagnostic-only showed Unavailable with no graph table. The partial control showed its one actor. Keyboard skip navigation worked, six graph/catalogue states remained distinct across the roots, and the fixture attempted zero external requests. No coverage or progress indicators were present. Existing descriptive proportions are absent from this portal layout.

The author inspected the wheel-installed guides. Quick Start sections Install or update, Start a project, Add your first artifact and Maintain the guides cover pinned installations, supported layouts, CLI prerequisites and exits, offline candidate scope and refusal, the separate French example and potential forced-edit loss. Engineering Guide sections Records and links and Adopt and activate policies incrementally cover typed IDs and links, provenance, explicit approval, obsolete retention, parallel coordination, policy overrides and evidence versus test definitions. Agent Guide sections Work within the approved baseline, Make bounded changes and Leave reviewable evidence cover missing information, untracked and ignored files, project Git governance, source provenance and agent-neutral scope. Independent human review remains a separate gate.
