# Engineering conventions

## Identifiers and lifecycle

Use `NAMESPACE-TYPE-NUMBER`, with uppercase ASCII namespace and type code, a letter at the start of the namespace, and a positive decimal suffix padded to a minimum of three digits. For example, `001`, `999` and `1000` are valid. `000`, `01` and `0001` are invalid. Match the entire ID exactly and case-sensitively, without trimming or normalization. Allocate sequentially within each namespace and type. ReqSpindle owns `RSP`. Examples have independent namespaces. Define namespace ownership and delegation before M5. Historical non-reuse is a development governance responsibility. M1 validates the current collection. Allocate a distinct ID for each artifact and keep it through moves and revisions. Never reuse an ID, including one previously assigned to an obsolete artifact.

Lifecycle states are `draft`, `in_review`, `approved` and `obsolete`. Review gates and approvals are represented through the Git review process and explicit status changes. Implementation progress belongs in development tracking. Verification status is derived from evidence. Retain complete obsolete records with their original IDs. Use prose to record the reason and successor IDs. Validation checks lifecycle labels and can diagnose links to obsolete records under the applicable policy. The project owner and explicitly designated maintainers are the approval authorities. AI coding agents may propose revisions. Normative changes to approved requirements require renewed human approval. Record an explicit, attributable human approval in Git before changing an artifact to `approved`. Accepted ADRs carry both `status: approved` and `disposition: accepted`. A push or passing check does not confer approval. A major change in meaning calls for a new ID and a review of incoming links.

### Approval and transition discipline

For ReqSpindle development, apply the [engineering approval process](../engineering-process.md). Its grouped gates change the timing and scope of human decisions, not the artifact lifecycle, approval authority or evidence semantics.

All artifact approvals require explicit, attributable human authorization. An approval may cover a precisely identified group of artifacts and authorize an agent to apply approved review criteria. Record the authorization, reviewed revision, affected artifact IDs and resulting decisions in Git. Passing validation, successful tests or a commit do not independently confer approval.

Before approving an engineering baseline, inspect the lifecycle and semantic consistency of its linked artifacts. Review newly introduced diagnostics and existing unresolved diagnostics. Correct inconsistencies or explicitly document their disposition; do not approve unrelated artifacts solely to eliminate warnings.

When an artifact requires a successor, approve the successor before or simultaneously with the obsolescence of the original artifact. Preserve the original record and ID, document the successor and review affected incoming relationships. During a transition, explicitly document known applicability limitations and preserve unaffected verification obligations.

Artifact approval establishes acceptance of its definition, not implementation completion or successful verification. Historical evidence remains bound to its tested revision and configuration. Reuse it only after documented applicability and change-impact review. Risk definition approval does not establish mitigation effectiveness or residual risk acceptance.

Compare validation diagnostics before and after engineering changes using stable diagnostic identities, not counts alone. Investigate newly introduced errors and warnings. Resolve or explicitly disposition remaining diagnostics before baseline acceptance. Do not weaken policies, acceptance criteria or traceability solely to obtain a clean report.

Keep intentionally deferred artifacts in draft until their scope and definition are explicitly approved. Document the reason for deferral. Approval of an actor, component or interface does not authorize implementation of all future requirements associated with it.

Write one independently verifiable obligation per requirement. Use “shall” for the observable behavior, state relevant constraints, and give acceptance conditions in linked cases. Keep rationale and design trade-offs in the body or a decision record. The [M1 approval record](../reviews/m1-baseline-approval.md) lists the approved requirements. Later-milestone requirements retain their individually approved or draft status according to the applicable baseline and recorded decisions.

## Tests and verification

Assign test definitions IDs such as `RSP-TST-001`. A definition states its method, level, procedure and observable expected outcomes. Use a distinct execution ID such as `RSP-EXE-001` for each evidence record. Link the definition to requirements with `verifies` and each execution to its definition with `executes`. Use stable IDs in automated result mappings. Read the [verification strategy](../verification/strategy.md) for coverage, evidence eligibility and status.

## Versions and decisions

The YAML strings `schema_version` and `config_version` select format contracts. Version `0.1` is part of the [approved M1 baseline](../reviews/m1-baseline-approval.md). Support exact versions listed by the installed tool. Require explicit human review for a new compatibility promise, a breaking contract change or any migration. Version machine-readable outputs separately.

Use Semantic Versioning for product releases. A product version identifies a release, a Git commit identifies repository content, and a schema version identifies a format. Development baselines carry no product version.

Use ADRs for significant decisions. Include context, the proposed decision, alternatives, consequences and a disposition of `proposed`, `accepted`, `rejected` or `superseded`. Keep ADR IDs when dispositions change. Mark both records explicitly when superseding. Artifact lifecycle is independent of ADR disposition.

## Generated data

Generate graphs, matrices, diagnostics and portals from versioned inputs. Record the tool version, configuration and source identities and revisions required to reproduce them. Use stable ordering and logical paths in generated data. Keep authored artifacts and generated outputs in separate locations. Version an output only when publication policy requires it, and regenerate it from source.
