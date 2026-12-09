# M2 CLI contract (draft)

```text
reqspindle rules [--format text|json]
reqspindle policies [--project PATH] [--format text|json]
reqspindle validate [--project PATH] [--format text|json]
```

Default format text, default project current directory. Preserve M1 usage error and help behavior. rules rejects --project; it does not inspect a project or Git. policies authorizes the project root and validates the root configuration and safe Git provenance under M1 rules, but does not discover or parse artifact files; it resolves severities and describes context, not actual context satisfaction or waiver usage. validate performs configuration, Git, collection, M1 structural integrity, M2 decomposition integrity, policy evaluation, waiver hygiene and reporting in that order. Dependent stages stop after invalid prerequisites. Operational failure takes precedence over invalid data. No implicit migration, network, code execution or writes. All commands are noninteractive and use the same installed catalogue.

For parsed invocations JSON stdout contains exactly one document; no logs or progress. Usage errors exit 2 with stderr and no stdout. Help exits 0. rules exits 0 on success, 2 on failure; policies exits 0 on valid configuration and provenance, 1 for invalid project configuration and 2 for operational failure. validate follows the outcome table in m2-report.md. Text presents equivalent outcomes, key settings, counters and logical locations in readable form; exact wording is not an API.

M2 accepts artifacts 0.1 and configurations 0.1/0.2, emits validation report 0.2 only and rules/policies outputs 0.1. Consumers check the output version independently of the installed package version. Pin the tool in CI; default checks may change across releases. M1 approved contracts remain historical and are not rewritten.
