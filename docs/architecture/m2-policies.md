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

After other policies, classify each unmatched waiver with first applicable reason: artifact_missing, relationship_missing, rule_not_applicable (intrinsic), rule_disabled, rule_not_applicable (context), violation_absent. A present artifact of the wrong candidate type is rule_not_applicable. A waiver may become applicable again after a violation recurs. WAIVER_UNUSED may be configured as error to require cleanup. Its identity is the full declared waiver identity, distinct from the original violation; no waiver on WAIVER_UNUSED.

No policy evaluation or unused-waiver assessment on invalid integrity or incomplete collection. No automatic corrections.
