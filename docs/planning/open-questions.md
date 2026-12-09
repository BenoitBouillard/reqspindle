# Questions for human review

| Decision | Needed by | Working proposal |
| --- | --- | --- |
| What license and contribution terms should the project adopt? | Before licensing or public distribution | Leave license selection to the project owner. |
| Who approves requirement revisions, and how should review and obsolescence be recorded? | M1 baseline review | Use Git review and an explicit lifecycle change. Keep obsolete IDs discoverable. |
| Who allocates namespaces across teams and resolves collisions? | M1 conventions review, required for M5 | Assign ownership per namespace and enforce declared namespaces. |
| Which supported interpreter versions and runners should the release matrix exercise? | M1 acceptance | Python 3.11 is the proposed minimum. Exercise it and a current supported Python across Windows, macOS and Linux. Confirm support window and runner availability. |
| Can the refined M1 baseline be approved for implementation? | M1 | Review the draft CLI/report, trusted local input, vocabulary and acceptance changes together. |
| What compatibility window should a later format release commit to? | Before a second supported version | M1 explicitly supports input and report 0.1. Migration tooling and cross-version promises remain outside M1. |
| What policy should govern validation severity and approved requirements with no eligible cases? | M2 and M4 | Make policy diagnostics configurable and keep structural failures as errors. |
| Which accessibility targets, Markdown content policy and publication audience apply to the portal? | M3 | Use keyboard-accessible views, safe Markdown rendering and relative assets deployable under a project subpath. |
| Which actual ApiScale checkouts and revisions can be used, and who can approve access and publication? | M6 | Keep the three-repository examples as synthetic inputs until authorized checkouts are available. |
| Which automated report format should be supported first, and how should results map to case IDs? | M7 | Evaluate JUnit XML from representative test runners and prefer explicit stable-ID mappings. |
| What makes manual evidence trustworthy and which software, hardware and environment changes invalidate a result? | M7 | Record exact tested revisions and hardware identity, require traceable evidence and start with conservative applicability rules. |
| What content changes make links suspect, and where should review dispositions and baseline manifests live? | M8 | Compare selected endpoint fields, exclude path-only moves, and version reviewed dispositions and manifests in Git. |

See the [risk catalogue](../risks/risks.yaml) for tracked risks. The architecture and ADRs are proposed. Review the ID rules, M1 command and contracts, platform support, and acceptance criteria before implementation begins.

See the [bootstrap resolution record](../reviews/bootstrap-resolution.md) for all 18 finding dispositions and future verification obligations.
