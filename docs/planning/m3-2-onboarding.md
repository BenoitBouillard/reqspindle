# M3.2 — Project onboarding and usability

Owner agreed to introduce M3.2 on 2026-12-11 after the ApiScale onboarding pilot. This is a draft functional proposal, not individual artifact approval or implementation authorization.

## Motivation and source observations

ApiScale is a new system with separate system, server and firmware repositories. The initial pilot used ReqSpindle v0.2.0 (51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3) in the system repository only. The owner supplied an agent report and four onboarding documents. The agent reported NO_ARTIFACTS until the first actor, a requirement for a resolvable Git HEAD, rejection of empty YAML artifact lists, absent init and --version commands, text policy violations displayed without severity, the wording "A actor needs", repeated full policy tables, and no next-ID aid. French content worked. The agent had to reconstruct installation and activation rules from multiple documents; the multi-source example could not be validated. These are reported observations, not independently reproduced defects or acceptance evidence.

The [JJAB Maps pilot feedback](https://github.com/BenoitBouillard/reqspindle/blob/cd34fe25692d73a1e6a67f8934d7022e251342e0/docs/reviews/jjabmap-pilot-feedback.md) independently motivates version-pinned guidance, ordinary Git checkout instructions, agent instructions, bounded incremental adoption and version discovery. Its verification-specific proposals remain assigned to later milestones.

## Engineering artifacts

- [Use cases](../use-cases/m3-2.yaml): RSP-UC-026–028.
- [Requirements](../requirements/m3-2.yaml): RSP-REQ-200–217, all draft. Existing IDs retained; new IDs follow 213.
- Reuse existing validation, policy and authoring use cases. M3.1 accepted artifacts remain unchanged.

## Owner functional decisions (2026-12-12)

The owner accepted the following functional decisions in discussion. This record is not formal approval of individual requirements or implementation authorization.

1. **M3.2-01 — Standard initialization.** `reqspindle init --name "My Project" --namespace MYPROJ` creates root configuration, starter artifact layout and version-matched guides, without fictitious artifacts or edits to AGENTS.md.
2. **M3.2-02 — Git prerequisites.** Init requires an authorized ordinary Git worktree root but permits unborn HEAD. Validate and build retain resolvable HEAD requirements. No Git initialization, commits or branches are created by ReqSpindle.
3. **M3.2-03 — Empty bundles.** Materialize starter artifact collections as YAML envelopes with schema_version '0.1' and artifacts: []. No .gitkeep or fake records are needed.
4. **M3.2-04 — Conflicts and layout.** Reuse safe existing directories, preserve unrelated files, refuse any existing generated-file destination or unsafe path. Preflight all destinations before writes. Default layout uses docs/actors, docs/use-cases, docs/requirements, docs/architecture, docs/risks, docs/decisions, docs/verification, tests and releases. Support --artifacts-dir engineering to customize the artifact root; configuration remains at repository root. Exact file mapping and rollback on unexpected write failure require contract review.
5. **M3.2-05 — Candidate IDs.** next-id --type requirement [--namespace MYPROJ] supports text and JSON. Select the sole authorized namespace by default; require explicit selection when ambiguous. Return maximum observed numeric suffix plus one (001 if none), never fill gaps. Inspect eligible current working-tree records including uncommitted records, obsolete records and deleted records in history reachable from all local refs including local branches, remote-tracking refs and tags. No fetch, reservation or writes. Disclose scope and uncertainty; refuse a candidate when required inspection is incomplete. Exact historical discovery and resource bounds require contract review.
6. **M3.2-06 — Validation presentation.** Concise text is default; --verbose includes detailed policies. Preserve emitted diagnostics, original severity, waiver distinction, rule IDs, locations, outcome, integrity/evaluation/diagnostic completeness, counts, JSON and exit codes. Color is optional and never conveys information alone. English messages remain actionable; rules and policies commands remain unchanged.
7. **M3.2-07 — Guides.** Ship version-matched Quick Start, Engineering Guide and Agent Guide offline in the package. Init exports them; docs exports independently, with --output-dir for a custom destination. Never edit AGENTS.md. Guidance is agent-neutral and does not impose project Git governance.
8. **M3.2-08 — Guide maintenance.** docs --check compares local guides to installed versions; docs --update replaces previously exported unmodified guides and restores missing guides, preserving locally modified guides with warnings. docs --update --force explicitly replaces modified managed guides and reports replacements. Force is valid only with update; no prompts or automatic backups. Document potential loss of uncommitted edits. Track version and fingerprints in a manifest; preserve unrelated files and AGENTS.md, enforce path safety even with force. Export and check work outside Git, offline. Exact manifest, default destination and check/partial-update exit semantics require contract review.
9. **M3.2-09 — Empty and incremental portal.** Build a valid empty or partial collection under existing integrity and publication rules. Keep empty catalogues accessible, show explicit empty graph states and N/A for undefined coverage. Do not equate validation success with engineering completeness or synthesize records. Preserve accepted M3.1 behavior elsewhere.

## Remaining contract and transition review

- Specify starter file mapping, guide filenames/default destination, manifest trust and recovery, write-failure handling and command exit/output contracts.
- Specify historical configuration/path handling, shallow or missing objects, malformed historical records and bounded inspection for next-id. No claim of global uniqueness.
- Record successor behavior for NO_ARTIFACTS and empty YAML arrays without silently changing historical approved contracts; assess schema/report compatibility and regression mapping. No new nonempty CI gate is authorized by these decisions.
- Preserve offline/read-only guarantees for existing commands, supported platforms, package constraints and French-authored content. No diagnostic localization, multi-repository resolution, external placeholder references, structured source-reference or semantic coverage assessment, evidence import/assessment, release/change impact, linked-worktree support, automatic engineering artifact creation, automatic AGENTS.md edits, project Git workflow management or portal redesign.

## Acceptance planning (not executed)

Exercise the installed candidate package in an ordinary independent Git checkout. Demonstrate pinned installation, version discovery without project context, non-destructive initialization, empty collection validation, first actor and use case, context-driven policies, readable and detailed reports and deterministic candidate IDs. Include negative examples for existing files, unsafe paths, unresolved HEAD, malformed inputs, unresolved links, incomplete identifier history and obsolete IDs. Demonstrate a bounded existing-product adoption workflow using the versioned agent guide. Exercise guide export, check, update and forced update, including modified, missing and unrelated files, unsafe paths and manifest failures. Verify JSON and portal behavior on a legitimate empty collection and relevant nonempty regression fixtures. Define actual test artifacts after owner review of scope and contracts; record real results only.

ApiScale can continue on v0.2.0 without waiting for M3.2.
