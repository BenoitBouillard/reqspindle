# Questions for human review

| Decision | Needed by | Working proposal |
| --- | --- | --- |
| Who allocates namespaces across teams and resolves collisions? | M1 conventions review, required for M5 | Assign ownership per namespace and enforce declared namespaces. |
| What compatibility window should a later format release commit to? | Before a second supported version | M1 explicitly supports input and report 0.1. Migration tooling and cross-version promises remain outside M1. |
| How should maintainers record their designations and lifecycle transition policy? | Before changing that governance process | The owner and explicitly designated maintainers approve normative changes in Git. |
| What policy should govern validation severity and approved requirements with no eligible cases? | M2 and M4 | Make policy diagnostics configurable and keep structural failures as errors. |
| Which accessibility targets, Markdown content policy and publication audience apply to the portal? | M3 | Use keyboard-accessible views, safe Markdown rendering and relative assets deployable under a project subpath. |
| Which actual ApiScale checkouts and revisions can be used, and who can approve access and publication? | M6 | Keep the three-repository examples as synthetic inputs until authorized checkouts are available. |
| Which automated report format should be supported first, and how should results map to case IDs? | M7 | Evaluate JUnit XML from representative test runners and prefer explicit stable-ID mappings. |
| What makes manual evidence trustworthy and which software, hardware and environment changes invalidate a result? | M7 | Record exact tested revisions and hardware identity, require traceable evidence and start with conservative applicability rules. |
| What content changes make links suspect, and where should review dispositions and baseline manifests live? | M8 | Compare selected endpoint fields, exclude path-only moves, and version reviewed dispositions and manifests in Git. |

See the [risk catalogue](../risks/risks.yaml) for tracked risks. The [M1 approval record](../reviews/m1-baseline-approval.md) records the approved scope and the human review and integration gate. Later architecture decisions remain proposed.

See the [bootstrap resolution record](../reviews/bootstrap-resolution.md) for all 18 finding dispositions and future verification obligations.

The owner selected the [Apache License 2.0](../../LICENSE). M1 supports Python 3.11–3.14 on Linux, Windows and macOS. The initial CI matrix covers all four versions on Linux and versions 3.11 and 3.14 on Windows and macOS.
