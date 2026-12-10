# Round-one independent review evidence

All files refer to plan candidate `2ac40db37e6d0c2fa39b161428a4bebba7ab9973` unless a different revision is named in the file. The report is [here](../../m3-implementation-plan-review-round-1.md).

- `git.txt` records remote refs, actual commit/tree/parent identities, ancestry and the allowed path audit. The specification archive was merged via an integration commit, so the specification candidate and archive are separate ancestors of the explicit human approval.
- `released-structure.txt` records exact commands, environment, exits and hashes of repeats. The first recordings of engineering and candidate validation and candidate policies/rules are retained. The official GitHub release-asset lookup returned 404. The wheel was built from the released tag, so its digest identifies this independently built artifact.
- `m1-pytest.txt`, `m2-pytest.txt` and the JUnit files record new historical regressions from each exact tagged checkout. From each clean checkout the command was `PYTHONDONTWRITEBYTECODE=1 <release-venv>/bin/python -m pytest -q -p no:cacheprovider --junitxml=<new report>`.
- `planning-probes.txt` contains new runs of the author's isolated planning scripts. `audit.py` and `independent-results.txt` contain review checks and synthetic contradictions. The full criterion-by-criterion ledger is `criterion-audit.tsv`.
- `platform-docs.txt` captures the native API clauses and selected acquisition metadata. `toolchain.txt` captures proposed package metadata and Python ABI/platform wheel downloads. No native codec, browser, accessibility or M3 performance run is represented in these files.

## Reproduction assumptions

Create four ordinary clean detached clones at the pinned release, normative specification, engineering and plan revisions. Use the same HTTPS origin in each clone. Git alternates from a shared local clone are intentionally refused by released Git inspection. An initial attempt using alternates returned exit 2 with GIT_INSPECTION_FAILED; the recorded successful executions used self-contained ordinary clones. Keep evidence outside the checked-out project roots during released validation.

Create separate virtual environments for each historical release. The M2 wheel was built from a `git archive v0.2.0^{commit}` extraction with `SOURCE_DATE_EPOCH` set to the tag's peeled commit timestamp using `python -m build --no-isolation --wheel`, with build 1.6.1, setuptools 82.0.1 and wheel 0.47.0. The installed package versions are in `released-structure.txt`. M1 used the same build tools, its exact tag source and separately resolved tagged dependencies. The audit takes a report directory with capture filenames `{release,specification,engineering,plan}-{validate,policies,rules}-{1,2}.json` and a scratch output directory. Set `PYTHONDONTWRITEBYTECODE=1` when running the planning probes and review scripts.

The current candidate has no M3 runtime acceptance evidence. The review scripts run only Git, the released validator, and planning fixtures and validators.
