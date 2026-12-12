# M3.2 — Project onboarding and usability

Owner agreed to introduce M3.2 on 2026-12-11 after the ApiScale onboarding pilot. This is a draft functional proposal, not individual artifact approval or implementation authorization.

## Motivation and source observations

ApiScale is a new system with separate system, server and firmware repositories. The initial pilot used ReqSpindle v0.2.0 (51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3) in the system repository only. The owner supplied an agent report and four onboarding documents. The agent reported NO_ARTIFACTS until the first actor, a requirement for a resolvable Git HEAD, rejection of empty YAML artifact lists, absent init and --version commands, text policy violations displayed without severity, the wording "A actor needs", repeated full policy tables, and no next-ID aid. French content worked. The agent had to reconstruct installation and activation rules from multiple documents; the multi-source example could not be validated. These are reported observations, not independently reproduced defects or acceptance evidence.

The [JJAB Maps pilot feedback](https://github.com/BenoitBouillard/reqspindle/blob/cd34fe25692d73a1e6a67f8934d7022e251342e0/docs/reviews/jjabmap-pilot-feedback.md) independently motivates version-pinned guidance, ordinary Git checkout instructions, agent instructions, bounded incremental adoption and version discovery. Its verification-specific proposals remain assigned to later milestones.

## Engineering artifacts

- [Use cases](../use-cases/m3-2.yaml): RSP-UC-026–028.
- [Requirements](../requirements/m3-2.yaml): RSP-REQ-200–227, all draft. Existing IDs retained; new IDs follow 217.
- Reuse existing validation, policy and authoring use cases. M3.1 accepted artifacts remain unchanged.

## Owner functional decisions (2026-12-12)

The owner accepted the following functional decisions in discussion. This record is not formal approval of individual requirements or implementation authorization.

1. **M3.2-01 — Standard initialization.** `reqspindle init --name "My Project" --namespace MYPROJ` includes installed --version discovery and creates root configuration, starter artifact layout and version-matched guides, without fictitious artifacts or edits to AGENTS.md.
2. **M3.2-02 — Git prerequisites.** Init requires an authorized ordinary Git worktree root but permits unborn HEAD. Validate and build retain resolvable HEAD requirements. No Git initialization, commits or branches are created by ReqSpindle.
3. **M3.2-03 — Empty bundles.** Materialize starter artifact collections as YAML envelopes with schema_version '0.1' and artifacts: []. No .gitkeep or fake records are needed.
4. **M3.2-04 — Conflicts and layout.** Reuse safe existing directories, preserve unrelated files, refuse any existing generated-file destination or unsafe path. Preflight all destinations before writes. Default layout uses docs/actors, docs/use-cases, docs/requirements, docs/architecture, docs/risks, docs/decisions, docs/verification, tests and releases. Support --artifacts-dir engineering to customize the artifact root; configuration remains at repository root. Exact file mapping and rollback on unexpected write failure require contract review.
5. **M3.2-05 — Candidate IDs.** next-id --type requirement [--namespace MYPROJ] supports text and JSON. Select the sole authorized namespace by default; require explicit selection when ambiguous. Return maximum observed numeric suffix plus one (001 if none), never fill gaps. Inspect eligible current working-tree records including uncommitted records, obsolete records and deleted records in history reachable from all local refs including local branches, remote-tracking refs and tags. No fetch, reservation or writes. Disclose scope and uncertainty; refuse a candidate when required inspection is incomplete. Exact historical discovery and resource bounds require contract review.
6. **M3.2-06 — Validation presentation.** Concise text is default; --verbose includes detailed policies. Preserve emitted diagnostics, original severity, waiver distinction, rule IDs, locations, outcome, integrity/evaluation/diagnostic completeness, counts, JSON and exit codes. Color is optional and never conveys information alone. English messages remain actionable; rules and policies commands remain unchanged.
7. **M3.2-07 — Guides.** Ship version-matched Quick Start, Engineering Guide and Agent Guide offline in the package. Init exports them; docs exports independently, with --output-dir for a custom destination. Never edit AGENTS.md. Guidance is agent-neutral and does not impose project Git governance.
8. **M3.2-08 — Guide maintenance.** docs --check compares local guides to installed versions; docs --update replaces previously exported unmodified guides and restores missing guides, preserving locally modified guides with warnings. docs --update --force explicitly replaces modified managed guides and reports replacements. Force is valid only with update; no prompts or automatic backups. Document potential loss of uncommitted edits. Track version and fingerprints in a manifest; preserve unrelated files and AGENTS.md, enforce path safety even with force. Export and check work outside Git, offline. Exact manifest, default destination and check/partial-update exit semantics require contract review.
9. **M3.2-09 — Empty and incremental portal.** Build a valid empty or partial collection under existing integrity and publication rules. Keep empty catalogues accessible, show explicit empty graph states and N/A for undefined coverage (historical wording superseded by decision 15; no coverage indicators). Do not equate validation success with engineering completeness or synthesize records. Preserve accepted M3.1 behavior elsewhere.

## Owner review-resolution decisions (2026-12-12)

10. **M3.2-10 (D01/D14):** retain schema 0.1 with explicit empty YAML relaxation, historical inactive NO_ARTIFACTS identity, other integrity rules and explicit successor/regression mapping.
11. **M3.2-11 (D02–D06):** use historical configurations, count recoverable canonical IDs, fail closed for incomplete history, include index and unignored working-tree records, permit unborn HEAD. Check feasibility before plan approval.
12. **M3.2-12 (D07):** preflight and write-time safety; stop on write failure and retain created output, report residuals and manual recovery; no rollback (owner selected option A), journal or init force.
13. **M3.2-13 (D08–D10):** refuse missing/invalid manifest even with force; all docs modes independent of Git; exits 0/1/2; per-guide successful updates retained, no global transaction; conservative interruption recovery.
14. **M3.2-14 (D12):** exact default layout and custom root including tests/releases; fixed root config and independent docs/reqspindle guides, explicit discovery patterns, default policies.
15. **M3.2-15 (D11/D13):** replace earlier coverage wording in decision 09 with existing descriptive undefined values only; no coverage/progress indicators. Empty valid collection may qualify under unchanged publication gates; official publication separately authorized. Allocate portal requirement to CMP-007/008.
16. **M3.2-16:** command prerequisites, exit conventions, candidate text/JSON, verbose text only and semantic report equivalence, three-guide content mapping, split composite obligations, preserve IDs and draft status, explicit --version onboarding.

17. **M3.2-17 (A1–A3, second review):** A1: ignore all historical commits without fixed root configuration, even after adoption, while traversing all required ancestry; present invalid/unsupported configurations cause refusal. Explicitly accept the risk of missing IDs used only in configuration-free revisions. A2: independently inspect working tree, index and history; apply the union of current and valid indexed include scopes to the index, use current scope alone when indexed configuration is absent regardless of adoption, and refuse invalid indexed configuration or any unresolved index merge conflict. A3: use strict supported envelope parsing; count canonical declaration IDs by their own namespace/prefix even if other fields or authored type are invalid; deduplicate, ignore noncanonical IDs and non-declaration mentions, refuse malformed or unsupported relevant envelopes. These eligibility refinements supersede conflicting details of decisions 05 and 11. No other owner decision is reopened.

## Draft normative contracts

- [Transition](../architecture/m3-2-transition.md)
- [CLI](../architecture/m3-2-cli.md)
- [Initialization](../architecture/m3-2-init.md)
- [Candidate IDs](../architecture/m3-2-next-id.md)
- [Guides](../architecture/m3-2-guides.md)

[Review findings and proposed dispositions](../reviews/m3-2-specification-review-response.md). The [second review response](../reviews/m3-2-specification-review-2-response.md) records independent closure of earlier findings and proposed responses to F22–F31. The latest corrections require targeted independent closure review. Detailed historical test inventory, structural validation, historical-search feasibility and independent re-review remain outstanding. Exact resource bounds and command-local diagnostic inventory remain design review obligations. No implementation authorization.

Preserve offline/read-only guarantees for existing commands, supported platforms, package constraints and French content. No localization, multi-repository resolution, external placeholders, structured source-reference or semantic coverage assessment, evidence import/assessment, release/change impact, linked-worktree support, automatic engineering records or AGENTS.md edits, project Git workflow management or portal redesign.

## Acceptance planning (not executed)

Exercise the installed candidate package in an ordinary independent Git checkout. Demonstrate pinned installation, version discovery without project context, non-destructive initialization, empty collection validation, first actor and use case, context-driven policies, readable and detailed reports and deterministic candidate IDs. Include negative examples for existing files, unsafe paths, unresolved HEAD, malformed inputs, unresolved links, incomplete identifier history and obsolete IDs. Demonstrate a bounded existing-product adoption workflow using the versioned agent guide. Exercise guide export, check, update and forced update, including modified, missing and unrelated files, unsafe paths and manifest failures. Verify JSON result invariants and bounded restitution, deterministic historical eligibility (including configuration-free commits and index scope union), concurrent guide/manifest edits, and empty graph versus file/diagnostic counts. Verify portal behavior for clean and dirty empty collections under all supported publication gates and relevant nonempty regression fixtures. Define actual test artifacts after owner review of scope and contracts; record real results only.

ApiScale can continue on v0.2.0 without waiting for M3.2.
