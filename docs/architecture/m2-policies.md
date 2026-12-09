# M2 policy configuration and evaluation (draft normative contract)

Configuration 0.1 remains accepted with no explicit policies or waivers. Configuration 0.2 adds optional mappings policies and array waivers to the unchanged M1 root configuration. Reject unknown keys, duplicate YAML keys, unknown rules, invalid severities or statuses, forbidden overrides and invalid waiver shapes. Existing root authorization and input limits remain mandatory. No migration or writes.

Policy keys are exact catalogue codes. Policy settings contain severity and/or by_status (nonempty settings and nonempty override map). Allowed values: error, warning, info, off. by_status keys are draft, in_review, approved, obsolete. WAIVER_UNUSED permits only severity. Invariants cannot appear in policies. A global setting replaces all built-in status defaults, including obsolete; a status override replaces the global setting. For relation policies, status means source status. Overrides outside intrinsic applicability have no effect.

Example:

```yaml
policies:
  REQUIREMENT_WITHOUT_ALLOCATION:
    severity: warning
    by_status:
      draft: off
      approved: error
      obsolete: off
waivers:
  - rule: REQUIREMENT_WITHOUT_ALLOCATION
    artifact: SYS-REQ-042
    rationale: System-wide constraint.
  - rule: ACTIVE_ARTIFACT_REFERENCES_OBSOLETE
    artifact: SYS-REQ-042
    relationship:
      type: allocated_to
      target: SYS-CMP-001
    rationale: Historical allocation retained for traceability.
```

## Evaluation

For each candidate, in order: intrinsic applicability (false -> not_applicable); resolve severity (explicit status, explicit global, built-in); off -> disabled; evaluate built-in context unless severity was explicitly configured (false -> not_applicable); evaluate condition (satisfied -> passed); match waiver (matched -> waived; otherwise violated). Each candidate has exactly one final outcome. Explicit activation bypasses context only. Only non-obsolete linked endpoints count for completeness, including incoming links. Candidate types and edges are specified in [m2-rules.md](m2-rules.md).

## Waivers

Require rule, artifact (canonical ID), nonblank rationale. Require relationship with exact type and target ID for edge rules; forbid relationship for artifact rules. Only the fourteen completeness/lifecycle policies are waivable. Reject duplicates by identity (rule, artifact, optional edge type and target). Reject unknown or incompatible relationship type and syntactically incompatible endpoint IDs; do not require existence at configuration inspection. No wildcard, expiry, fingerprint or revision binding. Match only a violation of the exact identity, independent of severity, content and path. A waiver preserves the violation, severity and rationale, removes its blocking effect and cannot affect any other rule or graph. Git review owns authorization; the validator cannot authenticate approvals. Never infer approval from a successful run.

After other policies, classify each unmatched waiver with first applicable reason: artifact_missing, relationship_missing, rule_not_applicable (intrinsic), rule_disabled, rule_not_applicable (context), violation_absent. Candidate type is encoded in the canonical ID; an incompatible ID is invalid configuration even if absent. For a missing edge target use relationship_missing (after artifact_missing for absent source). A waiver may become applicable again after a violation recurs. WAIVER_UNUSED may be configured as error to require cleanup. Its identity is the full declared waiver identity, distinct from the original violation; no waiver on WAIVER_UNUSED.

No policy evaluation or unused-waiver assessment on invalid integrity or incomplete collection. No automatic corrections.

## Declaration validation shared by both commands

Artifact rules require the ID suffix corresponding to the candidate type in the rule table (ACT, UC, REQ, CMP, IFC, RSK, ADR). Edge rules require the following exact typed endpoints: involves UC→ACT; addresses REQ→UC; derives_from REQ→REQ; allocated_to REQ→CMP/IFC; connects IFC→CMP; verifies TST→REQ; executes EXE→TST; documents ADR→REQ/CMP/IFC; mitigates REQ→RSK. ACTIVE_ARTIFACT_REFERENCES_OBSOLETE accepts any listed kind; the three other lifecycle rules accept only their own kind. Both endpoints must have canonical typed IDs, but need not exist or belong to a currently collected namespace. Reject duplicate identity regardless of rationale. Validate declaration semantics before Git or artifact collection. No fixed waiver count ceiling beyond inherited configuration byte/depth limits. Git review must reassess justification when content changes and remove unused declarations; a retained declaration may waive a recurrent violation. No authenticated approval is implied.

Progressive adoption: a single standalone approved requirement has no default warnings. Adding an active use case activates origin guidance; an approved child deriving from a draft parent can warn even without use cases. A project may set REQUIREMENT_WITHOUT_ALLOCATION approved:error before architecture exists, or leave it at its contextual default. A system-wide exception may be declared with exact ID and rationale, reviewed through Git, then removed when an allocation is added. Do not create artificial links to silence warnings.
