# Released M2 verification of revised M3 input

| Input | Identity |
| --- | --- |
| Revised specification | `893eac15d9de1cd151ecd72bbd5d7747ccea2831` |
| Exact validated tree | `c5bfab60be5ffd4ac6dcf2ed2216a99030307219` |
| Released M2 source, tag `v0.2.0` | `51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3` |
| Installed `reqspindle-0.2.0-py3-none-any.whl`, SHA-256 | `0d8f0dfb78fd4e82c471732476a172498fc35f505c2be69ac017c846970e2f44` |
| Verification environment | Linux x86_64, CPython 3.12.14, Git 2.56.1, ordinary clean checkout |

Ran the installed `reqspindle validate --project <checkout> --format json` twice, `reqspindle policies --project <checkout> --format json`, and `reqspindle rules --format json` once from outside the checkout. All four commands exited 0. Both validation reports were byte-identical. The installed M2 schemas accepted the three distinct payloads.

Validation reported complete evaluation, valid integrity, non-compliant policy, 339 artifacts from 23 files, 825 resolved relationships, zero errors and 86 warnings. The original approved-baseline report contained 797 relationships and 68 warnings. Every original warning identity survives. The 18 additional identities comprise 11 `APPROVED_REQUIREMENT_FROM_UNAPPROVED` and 7 `APPROVED_REQUIREMENT_UNAPPROVED_USE_CASE`. Review the lifecycle and relationship edits against the warning identities during the combined review. The M2 exit status establishes engineering validation success.

A catalogue check selected milestone `M3` in both requirement files and the acceptance catalogue. It found 66 distinct active requirement IDs, 23 distinct active cases and 66 typed `verifies` links. Each active requirement is covered, and the active cases target only active requirements. This evaluates catalogue integrity and coverage, while execution of the 23 revised acceptance cases remains pending.

[Validation](validate.json) · [Policies](policies.json) · [Rules](rules.json) · [Output SHA-256 digests](outputs.sha256) · [Original approved-baseline report](../../../planning/m3-implementation/evidence/approved-validate-first.json)
