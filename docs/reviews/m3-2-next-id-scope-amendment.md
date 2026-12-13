# M3.2-18 — Candidate identifier scope amendment (pending specification approval)

Previous approved specification: edcf2f5bf7a97e3e96e9ee639c4def2665f381d1. Approved engineering baseline: 3d2a7e8a0f8a93541a749e94901ce91d094b1952. Previous approval records remain unchanged and apply to those revisions only.

## Owner arbitration

The owner proposed replacing exhaustive ancestry traversal with selected commit snapshot inspection and accepted the residual risk of identifiers absent from all inspected populations. Following the independent targeted review (RECOMMENDED_WITH_CHANGES), the owner explicitly accepted A4 and A5 ("J’accepte les arbitrages"). The owner subsequently requested formalization in a dedicated commit. This records functional decisions, not renewed specification approval or implementation authorization.

- A4: required named refs are refs/heads/*, refs/remotes/*, and refs/tags/* resolving to commits; include detached HEAD. Exclude stashes, notes, pull/custom refs, reflogs and unselected ancestors. Deduplicate selected commits, not the observed named-ref inventory.
- A5: shallow ancestry is permitted if required snapshot objects are available locally; unavailable unselected ancestors are irrelevant. Missing required objects prevent success; no network or lazy fetch.

The prior approval is historically valid. The amendment supersedes only exhaustive ancestry aspects of decisions 05, 11 and 17/A1, and updates decision 16 candidate inspection metadata. Other owner decisions, including 17/A2 and A3, remain unchanged.

## Independent review findings and proposed dispositions

| Finding | Severity | Proposed disposition |
|---|---|---|
| F33 | OBSERVATION | Explicitly accepted residual historical reuse risk; distinguish structural integrity from governance. REQ-208/221, UC-027 and guides. |
| F34 | MINOR | Exact selected ref namespaces and exclusions specified; A4. |
| F35 | MINOR | Snapshot completeness metadata, no ancestry traversal, shallow success when required objects available; A5. |
| F36 | OBSERVATION | Explicit obsolete retention, historical non-reuse, branch coordination and advisory limitations in all applicable guides. |
| F32 | OBSERVATION | Maintain design and acceptance obligation; recheck detached HEAD identity and resolution state explicitly. |

This is a summary of the owner-supplied targeted review and proposed dispositions, not a new independent review or formal closure.

## Change and approval boundary

Retain the existing artifact IDs: the underlying responsibilities (candidate calculation, scope, completeness, advisory behavior and author workflow) are unchanged; only the breadth of inspection changes. No new artifact types, policies, registries or requirements. Only REQ-208, 220 and 221 and UC-027 have revised descriptions. REQ-207, 209, 212, 226 and 227 have unchanged descriptions but affected referenced normative behavior (candidate calculation, guide contents, CLI outcomes or transition). These eight requirements and UC-027 are moved to in_review so the new revision does not imply premature approval. The other 20 requirements and two use cases remain approved. Review incoming traceability and any additional indirect impact during independent amendment review.

The candidate report is unreleased; retain version 0.1, replace local_ref_history with selected_commit_snapshots, add scope discriminator selected_commit_snapshots, retain exact decimal maximum, output limits and completeness/restoration distinctions. The scope discriminator and status treatment are explicit formalization choices for review, not additional owner arbitration.

## Revised design and verification obligations

Replace exhaustive history feasibility, ancestry-depth/population limits and ancestor-only discovery assertions with selected-snapshot feasibility, required-ref/snapshot/object/artifact bounds and a test proving ancestor-only IDs are excluded. Retain historical acceptance-test inventory for the other M3.2 transition obligations. Verify many ancestors with few selected snapshots, duplicated refs and many distinct snapshots, configuration changes, excluded refs, old tags, detached/unborn HEAD, shallow success, missing required objects and deterministic bounded refusal. Preserve index union and conflict semantics, strict declaration extraction, obsolete records, offline safety, concurrent observed-state rechecks and bounded report restitution. No optional exhaustive mode or persistent registry.

No production implementation, historical requirements/contracts, schemas, tests or approval records are changed. Structural validation with v0.3.1, targeted independent review of the exact amended revision and renewed explicit owner approval are outstanding. Review the suspended implementation plan against the newly approved baseline before resuming planning. No implementation authorization is granted.
