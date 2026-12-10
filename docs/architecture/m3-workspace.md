# M3 personal workspace contract — draft

See [M3-D35–D39](../planning/m3-decisions.md). Model separate from artifact schema 0.1 and generated portal. One active workspace per stable logical project within browser storage context; project identity must be defined collision-safely, not by revision or URL alone. Author identity declarative. Storage abstraction; IndexedDB candidate, in-memory degraded mode with warning and export. No server/sync.

## Conceptual entities

Workspace: schema version, stable workspace ID, project identity, preferences, favorites, saved views, ordered explicit review lists, annotations, received contributions, local review records, responses and handoff groups. Favorites reference canonical IDs. Saved views retain parameters, reevaluate current results. Lists retain membership, personal pending/in_progress/reviewed independent of current content and lifecycle. Stable IDs for independently exchanged records. No automatic deletion on absence or graph unavailability.

Annotation: stable ID, project, declared author, type, target, optional title, required nonblank body, optional proposed content/rationale/priority/secondary artifact references, creation/update metadata, active/archived state, original context. Types comment/question/issue/change_proposal/addition_proposal/removal_proposal. Targets project/artifact/artifact_field/relationship/rule/diagnostic/waiver. Candidate field paths JSON Pointer; relationship identity canonical authored source/type/target. Diagnostic identity only when stable M2 identity available; otherwise preserve context and mark comparison unavailable. No new official IDs for additions; no binary attachments. Controlled Markdown.

## Context and comparison

Original source key/full HEAD/cleanliness, portal fingerprint, artifact and target fingerprints with versioned profiles, bounded snapshot and completeness/omission state. Artifact profile candidate canonical authored normalized fields including outgoing edges, excluding Git state, diagnostics and rendering; field profile canonical value; incoming relationship context separate. Preserve meaningful order. Compare only compatible profiles and complete applicable populations. States unchanged/changed/missing/unavailable/incompatible (not_applicable where no meaningful comparison). Missing diagnostic never proves resolution. Dirty HEAD alone not content identity. Explicit new review context separate from immutable original. Snapshots non-authoritative; user chooses inclusion in feedback exports. No signature/authorship proof or M8 analysis.

## Exchange and persistence

Versioned JSON discriminated kinds: workspace backup (restore/merge), feedback (selected annotations, import/export), handoff (selected original contributions + local review, JSON/Markdown export), feedback response (structured import/export referencing original ID, Markdown readable export candidate). Explicit preview and confirmation; validate project/version/structure/size/depth; atomic transaction, idempotent identical entities, explicit conflict disposition; never last-write-wins by timestamp. Preserve original received content, author and context; local notes/disposition separate. Reject wrong project, preserve absent targets, unsupported schema and failed migration never reset workspace. Multi-tab concurrency must prevent silent lost updates. No automatic transmission, no encrypted/signed format. Browser storage eviction possible; backup recommended.

## Recipient review

Received view filters by author/package/target/type/priority/review/context. Local status pending/in_review/reviewed; candidate dispositions undecided/recommend_acceptance/recommend_partial_acceptance/recommend_rejection/clarification_required/already_addressed/defer/out_of_scope. Record rationale and suggested actions, group without merging originals. Handoff explicitly labels untrusted contributions and non-authoritative recommendations; no implementation authorization. Responses reference original identity, preserve declared reviewer and optional external process references; duplicate/conflict rules apply. New artifact content never proves resolution. Git changes external and subject to human approval.

Exact JSON schemas, identity scope, merge algorithms, limits, snapshot/fingerprint canonicalization and migration policy are pending specification review and implementation plan; this document is conceptual, not an implemented serialization contract.
