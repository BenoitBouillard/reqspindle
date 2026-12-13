# ReqSpindle Engineering Guide

## Records and links

Use the approved artifact types: actor, use case, requirement, component,
interface, decision, risk, test case, test execution and release. A canonical
ID binds the authorized namespace, type prefix and positive numeric suffix.
Use typed relationships and canonical IDs for links, for example an
`involves` link from a use case to an actor, an `addresses` link from a
requirement to a use case, or a `verifies` link from a test case to a
requirement. Keep test definitions separate from executed evidence, including
the tested revision, environment, commands, observed outcomes and omissions.

Start with draft records, record source provenance and mark open questions
explicitly. Move records through review using project governance. Record
explicit, attributable human approval before promoting records to approved.
Record the authorization, reviewed revision, affected IDs and resulting
decisions in version control. An authorization may cover a defined group
under documented review criteria. Seek renewed approval for normative changes.
Keep deferred records in draft and record the reason.

Review linked artifacts for lifecycle and semantic consistency before approving
a baseline. Approve a required successor before or together with obsolescence.
Retain the complete historical record, original ID and relevant links,
identify the successor, and review incoming links. Document applicability
limits and preserve unaffected verification obligations.

Approval accepts a definition. Implementation, verification, mitigation
effectiveness and residual risk acceptance each need their own evidence or
decision. Reuse earlier test evidence after reviewing the tested revision,
configuration and impact of the change.

`reqspindle next-id` scans current configured files only and returns an
advisory candidate without reservation. IDs absent from that scope may already
exist in other branches or history. Never reuse historical IDs even if a
candidate suggests one. Coordinate allocation across parallel branches and
contributors. Successful structural validation does not establish historical
non-reuse or engineering completeness.

## Adopt and activate policies incrementally

Start with a bounded collection in an ordinary existing project. Inventory
the directories and include patterns, preserve unrelated content and check
which files are untracked or ignored. Validate with the default policies
before adding overrides. Inspect the resolved settings with `reqspindle policies`
and population and outcomes with `reqspindle validate --verbose`. A complete
empty input can validate successfully while describing nothing about the
system under development.

For a concrete progression, add two actor records in status `in_review`, each
with a title and description. With no use cases, `ACTOR_UNUSED` is not
applicable to either. Then add an in-review use case with an `involves` link to
the second actor. The rule has one pass and one warning against the first
actor with its default settings. Switch the root configuration to
`config_version: "0.2"` and add a global severity:

```yaml
policies:
  ACTOR_UNUSED:
    severity: error
```

The same violation is now an error. Add a status-specific setting to phase in
enforcement by lifecycle status:

```yaml
policies:
  ACTOR_UNUSED:
    severity: error
    by_status:
      in_review: info
```

The status override takes precedence for the in-review actor, so the same
violation is now an info. Recheck effective settings and validate before
expanding scope. Compare diagnostics by stable identity across revisions.
Investigate new findings and record the disposition of unresolved findings
before baseline acceptance. Preserve policy strength, acceptance criteria
and traceability when resolving diagnostics. Record the rationale for policy changes and the actual
verification results.
