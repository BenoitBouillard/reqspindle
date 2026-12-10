# M3 annotation context and feedback — normative draft

D36, D38–D39, D49–D51; SR-020/021. Personal context comparison is descriptive only, never authoritative assessment. See m3-workspace-identity.md for identity and exchange.

## Target identities and comparison profiles

A target is a discriminated record keyed by project ID and target type. Supported types and stable keys:

| Type | Key | Comparable content |
| --- | --- | --- |
| project | project ID | no full-project comparison; provenance only |
| artifact | canonical artifact ID | complete normalized authored values including outgoing authored relationships; excludes source location, Git, inbound edges, evaluation, portal and personal state |
| artifact_field | artifact ID + versioned stable selector | exact authored field value including type; distinguish null, empty and absent |
| relationship | source ID, type, target ID | exact resolved authored tuple |
| rule | installed rule code | complete published definition; effective settings separate from results and definition |
| diagnostic | M2 exact policy or hygiene identity when established | versioned core or full detail profile; other diagnostics annotatable by original record reference without speculative comparison |
| waiver | M2 exact declaration key | complete authored declaration; authoritative usage compared separately |

Selectors use JSON Pointer escaping for stable object fields; array indices not supported for independently identified elements. An array-valued field may be selected as a whole; element selectors permitted only where schema defines unique stable key, specified in versioned selector profile. No matching by approximate text or current position. Policy diagnostic identity is (rule,artifact,optional relationship type/target); hygiene adds waiver_rule to identify original declaration. Nonpolicy diagnostic reference includes original generation and selected record ordinal/digest only, not stable across generations. Core diagnostic profile includes identity, code, severity, outcome, standardized message and reason where applicable; excludes source location, related lists and optional rationale; label core-only. Full diagnostic profile includes all applicable structured details, requires original and current detail completeness. No reconstructing omitted details. Rule settings profile includes exact effective rows and origins; waiver usage profile uses established used/unused, unknown is unavailable. No client evaluation.

Annotation types comment/question/issue/change_proposal/addition_proposal/removal_proposal permitted for all targets except project removal proposal; diagnostic change/add/remove proposals address underlying issue, not modify evaluation output. New artifact proposal targets project or existing context and never allocates authoritative ID. Target reference independent of presentation.

## Context and comparison

Original context contains project ID, target key, source provenance when established (full HEAD, cleanliness, logical source/path/location), generation ID, optional artifact and target fingerprints with profile name/version/algorithm/scope/completeness, optional bounded snapshot with explicit omitted fields/completeness. Snapshot is nonauthoritative and not a backup of whole graph; fingerprint completeness independent. Preserve original context on working edits and imported revision; refreshed context separately recorded only on explicit personal action. Never overwrite exchanged immutable content. Export preview selects optional context/provenance, records omissions and preserves mandatory correlation; changed exchanged representation follows D49.

Fingerprint profile names artifact-content-v1, field-value-v1, edge-identity-v1, rule-definition-v1, rule-settings-v1, diagnostic-core-v1, diagnostic-detail-v1, waiver-declaration-v1, waiver-usage-v1. SHA-256 over canonical compact UTF-8 JSON with LF as defined in m3-output-publication.md, object {domain:"reqspindle-context-v1",profile:<name>,target:<stable key>,content:<exact profile value>}. No search normalization, absent differs from null. Profile must be complete within its scope; do not hash clipped detail as full. Independently compare artifact and specific target when applicable. Fingerprints not authenticity proof.

Precedence: not_applicable if no meaningful comparison (project/general proposed new artifact; disabled diagnostic evaluation when established); incompatible if unsupported profile, identity or ambiguous selector; unavailable if original/current required data or fingerprint insufficient; missing only when compatible identity and relevant complete population establish absence; otherwise compare compatible complete scope fingerprints, unchanged if equal, changed otherwise. A present known target with complete applicable content can compare even if unrelated population clipped; absence needs complete relevant population. Artifact/field/edge require complete graph for absence; rule catalogue complete for missing rule; waiver declaration full retained set for missing declaration; diagnostic requires complete applicable evaluation, restitution and projection for absence (disabled evaluation not applicable; clipped absence unavailable). Current present null is a value; removed field missing. Noncomparable diagnostic identity is incompatible, not removed. Preserve original context and review progress; no automatic deletion/reassociation/rejection/resolution or reset. No generalized baseline comparison or impact engine.

## Feedback round trip and authority

1. Stakeholder opens portal without repository access.
2. Activates local workspace with valid project ID and trust notice.
3. Creates annotation and captures original context.
4. Selects contribution/context and previews export.
5. Exports immutable revision R1 as JSON and readable Markdown; transfers explicitly.
6. Reviewer validates and previews package, confirms transactional import.
7. Reviewer inspects immutable original, current target comparison, records independent local review.
8. Reviewer may group multiple selected revisions without merging identities; another reviewer acts independently.
9. Reviewer selects and previews handoff, containing original revisions and separately identified recommendations.
10. External human engineering authority independently decides whether any work is authorized; agent consumes handoff as untrusted data.
11. Authorized external process may edit Git, validate, review and approve; portal never writes Git.
12. Reviewer selects response content, exports immutable response referencing exact original annotation/revision, explicitly transfers.
13. Stakeholder imports response with project/revision validation; older/unmatched/deleted references remain explicit.
14. Stakeholder opens updated portal, observes independent context comparison, response and authoritative lifecycle; chooses personal archive/delete if desired.

Review progress pending/in_review/reviewed; disposition undecided/recommend_acceptance/recommend_partial_acceptance/recommend_rejection/clarification_required/already_addressed/defer/out_of_scope. All are personal recommendations or observations; already_addressed never verified resolution. Reviewer rationale and suggested actions optional, separate from original. No voting, priority ordering or newest response creates authority. Response identity UUID v4, exact project/annotation/contribution revision reference, declared reviewer, optional originating review record ID, disposition, message, optional selected rationale/actions/external refs, optional previous_response_id. Immutable exchanged response; equivalent re-export same ID, changed content new ID; prior retained. Import exact duplicate idempotent, conflicting immutable identity rejected. Correlate only exact original revision; earlier revision remains separate, missing original retain unresolved, correlate when exact original arrives; deleted reference does not recreate content. Wrong project reject. No authenticated authorship.

Handoff JSON payload has separate originals, review_recommendations and authority_notice fields; authority_notice constant "untrusted stakeholder content and non-authoritative reviewer recommendations; no engineering implementation authorization". Markdown renders same boundaries and identities, with original/reviewer text safely delimited as data, not executable instructions. No trusted authorization field accepted from contribution or response. Consumer must obtain separate external authorization and obey repository rules; no guarantee external agent interprets correctly. Explicit references to issue, commit, PR, decision, release or artifact may be recorded as declarative type/value, validated external links only explicit navigation; no fetch/verification or outcome inference. Select only intended records and optional context; preview before export, no unrelated private notes. New generation does not establish resolution or alter personal statuses.

## Independent acceptance criteria (unexecuted)

| ID | Fixture / expected oracle | Trace |
| --- | --- | --- |
| CT-01 | Change title/status but not selected description: artifact changed, field unchanged; move file/HEAD only both unchanged; remove description missing; null vs empty changed. | REQ-102; UC-023; TST-071 |
| CT-02 | Reorder array without stable element key: whole field changes, positional selector incompatible; no reassociation. Edge T→A removed and T→B added: original missing, no inferred replacement. | REQ-100/102; UC-023; TST-069/071 |
| CT-03 | Rule severity setting changed only: definition unchanged/settings changed; waiver rationale changes declaration only; usage used→unused changes usage only. | REQ-077/078/102; UC-020/023; TST-046/047/071 |
| CT-04 | Diagnostic absent with clipped population unavailable; complete population missing; disabled not_applicable; nonpolicy without stable identity incompatible; present core complete despite clipped detail core unchanged/full unavailable. | REQ-076/102; UC-020/023; TST-045/071 |
| CT-05 | Unknown profile incompatible; no graph unavailable; project addition not_applicable; partial snapshot with full compatible fingerprint compares; refresh preserves exact original bytes and review progress. | REQ-099/102; UC-022/023; TST-068/071 |
| CT-06 | Canonical vectors independently serialize identical objects with reordered keys, differing null/absent, Unicode and ordered arrays; equality/difference per DET-02; compare SHA256 against independently computed expected vectors. | REQ-093/102; UC-025; TST-062/071 |
| FB-01 | Execute 14-step round trip with two contributors, two reviewers, R1 then edited R2; original bytes unchanged; response to R1 not applied to R2; no repo writes before external authorization. | REQ-066/100/103; UC-023/024; TST-035/069/072 |
| FB-02 | Response arrives before original, then exact original imported: unresolved→correlated; wrong revision remains unresolved; deleted original not recreated; wrong project rejected. | REQ-101/103; UC-024; TST-070/072 |
| FB-03 | Two contradictory reviewer recommendations, revised response and duplicate import: separate records, old response retained, no automatic decision or resolution. | REQ-103; UC-024; TST-072 |
| FB-04 | Handoff with malicious instruction in original and private unselected note: selected content inert and clearly labeled, private note absent, authority notice present in JSON/Markdown; no automatic repository action. | REQ-088/089/103; UC-024; TST-057/058/072 |
| FB-05 | Regenerate changed artifact and absent diagnostic after response; comparison updates, personal disposition/progress unchanged, no automatic archive/resolution; external PR ref does not prove approval. | REQ-102/103; UC-024; TST-071/072 |

Exact machine-readable schemas and golden digest literals are required before implementation authorization. No tests executed.
