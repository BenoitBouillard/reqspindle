# M2 implementation traceability

The verification links below come from the approved M2 acceptance catalogue. Executable
checks and execution evidence are tracked separately in the implementation report and
the GitHub Actions artifacts.

| Requirement | Implementation | Approved verification |
| --- | --- | --- |
| RSP-REQ-013 | Installed CLI and configuration-independent rule evaluation | RSP-TST-019 |
| RSP-REQ-014 | `rules.Rule.settings` | RSP-TST-021 |
| RSP-REQ-015 | `decomposition.check_cycles` | RSP-TST-024 |
| RSP-REQ-044 | `rules.catalogue`, `cli.main` | RSP-TST-020 |
| RSP-REQ-045 | `engine.inspect_policies`, `configuration.resolve_configuration` | RSP-TST-021 |
| RSP-REQ-046 | `configuration.configuration` and offline config schemas | RSP-TST-021 |
| RSP-REQ-047 | `policies.evaluate_policies` ordered adjudication | RSP-TST-022 |
| RSP-REQ-048 | `rules.POLICIES` completeness domains, `policies.evaluate_policies` direct-link predicates | RSP-TST-022 |
| RSP-REQ-049 | `rules.POLICIES` lifecycle domains, `policies.evaluate_policies` source-status predicates | RSP-TST-023 |
| RSP-REQ-050 | `configuration.identity_key`, `policies.evaluate_policies` exact match | RSP-TST-025 |
| RSP-REQ-051 | `configuration.configuration` and config 0.2 typed declarations | RSP-TST-026 |
| RSP-REQ-052 | `policies.evaluate_policies` hygiene pass | RSP-TST-027 |
| RSP-REQ-053 | `policies.record_outcome`, `evaluation.Evaluation.snapshot`, `restitution.validation_report` | RSP-TST-029, RSP-TST-031 |
| RSP-REQ-054 | `policies.evaluate_policies` identities, `restitution.reduce_item` | RSP-TST-025, RSP-TST-029 |
| RSP-REQ-055 | `restitution.validation_report` | RSP-TST-028 |
| RSP-REQ-056 | `restitution.validation_report`, `transport.deliver` | RSP-TST-028, RSP-TST-031 |
| RSP-REQ-057 | `graph.Collection.resolve`, `restitution.validation_report` | RSP-TST-024, RSP-TST-028 |
| RSP-REQ-058 | `configuration.VALIDATORS`, `graph.envelope` | RSP-TST-019, RSP-TST-030 |
| RSP-REQ-059 | `schema.VERSIONED_SCHEMAS`, `restitution`, `cli.main` | RSP-TST-020, RSP-TST-030 |
| RSP-REQ-060 | `restitution.select_diagnostics`, `restitution.reduce_item` | RSP-TST-031 |
| RSP-REQ-061 | `evaluation.evaluate_stages`, `engine`, `restitution.validation_report`, `transport.deliver` | RSP-TST-032 |
| RSP-REQ-062 | `report.render_json`, `restitution.full_order`, normalized stages | RSP-TST-033 |
| RSP-REQ-063 | `filesystem`, `git_source`, `decomposition`, `restitution`, `scripts/m2_resources.py` | RSP-TST-032 |
| RSP-REQ-064 | `configuration.configuration`, `rules.effective_settings`, `restitution.configuration_fields` | RSP-TST-021, RSP-TST-029 |
