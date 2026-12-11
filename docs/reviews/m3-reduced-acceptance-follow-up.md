# Reduced M3 acceptance correction follow-up

**B1, N1 and N2 are closed. The corrected baseline is ready for human approval and renewed implementation authorization.**

Reviewed `ac8913517b444853871a25dff8c22310ac6b9965`, tree `be2f41f8866cdec2fc02e0d6d03804bf94631eda`, against its parent `c0a0d052b01e90cff7457e742d7da7be22ee49e5`. The diff changes only the procedure or expected results of six existing acceptance cases. The specification, implementation plan, requirement records, case identities, milestones and trace links are unchanged. The catalogue still has 23 active cases and 66 typed verifies edges covering the 66 active requirements. [Combined review](m3-reduced-combined-review.md) · [Correction commit](https://github.com/BenoitBouillard/reqspindle/commit/ac8913517b444853871a25dff8c22310ac6b9965)

| Finding | Disposition and evidence |
| --- | --- |
| B1 | **Closed.** TST-045 now checks exact diagnostic search results, including artifactless records and a zero-match control, plus ascending and descending order and exact group memberships and counts for each of the six required dimensions. TST-046 now checks exact waiver search and usage-filter results, their intersection, canonical rule and target navigation, and exact matching diagnostic links where available. |
| N1 | **Closed.** TST-049 now checks available released terminal validation facts for corresponding invalid common and engineering inputs. TST-056 checks legacy command exits, report versions and semantics against the applicable release, and distinguishes invalid build-only 0.3 settings from engineering behavior in validate and policies. |
| N2 | **Closed.** TST-048 now checks literal source-link scheme and authority after substitution with reserved characters. TST-059 now checks rejection of an initially nonexistent path matching a source glob, while retaining the occupied-destination sentinel and concurrent-writer checks. |

## Released M2 validation

Built and installed a wheel from `v0.2.0` at `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3`. Wheel SHA-256 `0e3889786f4c363280f0d014e14fe415c2f73034d3d938f82303ee8ff2c5edc1`. Linux 6.18.64 x86_64, CPython 3.12.14, Git 2.56.1, PyYAML 6.0.4, jsonschema 4.26.0. Used clean detached ordinary clones. An initial linked-worktree parent control exited 2 with `GIT_ROOT_INVALID`. The ordinary clone of the same parent passed.

| Installed command | Observed result |
| --- | --- |
| `reqspindle validate --project PATH --format json` | Candidate, candidate repeat and parent all exited 0 and passed the bundled report 0.2 schema. Candidate repeats were byte-identical. |
| `reqspindle policies --project PATH --format json` | Candidate and parent both exited 0, passed the bundled policies 0.1 schema and were byte-identical. |
| `reqspindle rules --format json` | Exited 0 and passed the bundled rules 0.1 schema. |

Candidate validation output SHA-256 `7bfd20d0418b111932e4af2c2a19267e8b63f8e594ae41100eb8fdc412eee602`. Validation reported 339 artifacts from 23 files and 825 resolved relationships, valid integrity, complete evaluation and restitution, zero errors and 86 warnings. Policy remains noncompliant. The complete candidate report equals the fresh parent report after applying only the six reviewed case-text edits and updating the recorded HEAD. All 86 warning records therefore survive unchanged.

This follow-up reviewed the acceptance definitions and validated the engineering baseline. The M3 acceptance cases remain to be executed during implementation verification. Human approval and renewed implementation authorization remain explicit decisions.
