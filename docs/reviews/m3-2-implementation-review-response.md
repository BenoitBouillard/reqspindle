# M3.2 response to independent implementation review

The independent review returned REVISION_REQUIRED on evidence revision `56baecd9f053880e6c6b3bcfe711ab3146afd7ac` and installed implementation candidate `10c5ddd93d41b5d1487c8952811fb29ff5c02f56`. The corrective candidate is `8376f454df8fc9ebc78b1aca5202e7b31352ed31`. Each disposition is proposed for independent targeted closure review. [Executable evidence](../verification/m3-2-closure-results.md)

| Finding and traceability | Proposed disposition |
| --- | --- |
| 1. Unborn Git compatibility. RSP-REQ-201, 209, 226, RSP-UC-026. RSP-TST-200, 201, 202, 209. | Corrected in `git_source.py`. Check a validated local branch name against the confined loose entry and Git's portable head-ref listing, including packed branches and branch-name collisions. The installed tests cover first init, commit and validation with Git 2.39.5 and 2.56.1, alongside invalid and unauthorized repositories. Validate and build still require resolved HEAD. |
| 2. Closed stdout. RSP-REQ-226. RSP-TST-200, 201, 210, 211. | Corrected in `cli.py` and `onboarding.py`. Init and docs stage truthful summary lines and use the existing raw stdout delivery path. With a closed pipe, exit 2 and report the recorded outcomes to available stderr. Installed process tests cover init, export, check, update and force-update, including retained files and valid manifests. |
| 3. Quick Start platform prerequisite. RSP-REQ-209, RSP-UC-026 and 028. RSP-TST-209. | Corrected in bundled `quick-start.md`. The Linux/macOS portal rule appears directly above the build command. The surrounding instructions distinguish the Windows-supported operations. The wheel-installed and exported guide contents match, and the onboarding sequence ran. |
| 4. Windows candidate junction. RSP-REQ-220. RSP-TST-207. | Added an installed-command test in `tests/m32/test_next_id.py` and executed it on a native NTFS junction via the branch workflow. The command refuses the redirected artifact scope, suppresses the candidate and maximum, and preserves the fixture identities and bytes. |

The approved requirements, use cases, acceptance IDs, relationships and lifecycle statuses remain at the M3.2-20 baseline. M3.2-19 and M3.2-20 schemas and behavior are preserved. Formal implementation acceptance remains with the project owner.
