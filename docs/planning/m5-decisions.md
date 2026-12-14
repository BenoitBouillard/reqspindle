# M5 functional decisions

Baseline: `8ed0923d637f284491b7f064513434425c7af21d`.

M5 concerns generic multi-repository collection with the current engineering model (RSP-REQ-028–030). Hierarchical systems engineering remains [deferred](hierarchical-engineering.md). Functional decisions are recorded individually; this register does not authorize implementation or artifact lifecycle changes.

## M5-D01 — Federated project and local source configuration (approved)

On 2026-12-14, the project owner explicitly agreed ("Je suis d’accord avec cela") to the federated configuration principle presented in the functional discussion against the baseline above.

- A project-level configuration identifies the participating local repositories and their physical locations.
- Each source repository owns and versions its local engineering configuration, including its artifact selection and namespace declarations. The federation does not duplicate those local declarations.
- Repository paths are centralized in the federating configuration. Local configurations need not contain reciprocal physical paths to other repositories.
- Engineering relationships use stable artifact IDs independently of repository location. Incoming relationships are derived from authored outgoing relationships over the collected graph; no reciprocal authored link is required merely for reverse navigation.
- A repository-focused workflow should be able to consult other participating sources through the federation rather than requiring redundant path declarations.

The exact configuration schema and file placement rules, source-root authorization, namespace ownership, explicit logical dependency declarations and their semantics, project-wide and source-focused validation, incomplete collection behavior, and CLI syntax remain open for subsequent decisions. Examples discussed are illustrative and are not an approved interface. Compatibility with existing single-repository projects remains a specification topic.

This is approval of the functional configuration principle only; it is not specification approval or implementation authorization.
