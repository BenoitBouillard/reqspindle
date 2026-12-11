# M3.2 — Project onboarding and usability

Owner agreed to introduce M3.2 on 2026-12-11 after the ApiScale onboarding pilot. This is a draft functional proposal, not individual artifact approval or implementation authorization.

## Motivation and source observations

ApiScale is a new system with separate system, server and firmware repositories. The initial pilot used ReqSpindle v0.2.0 (51f4ea1c5afc25bf4b76c7aa85d80220eb5b5ee3) in the system repository only. The owner supplied an agent report and four onboarding documents. The agent reported NO_ARTIFACTS until the first actor, a requirement for a resolvable Git HEAD, rejection of empty YAML artifact lists, absent init and --version commands, text policy violations displayed without severity, the wording "A actor needs", repeated full policy tables, and no next-ID aid. French content worked. The agent had to reconstruct installation and activation rules from multiple documents; the multi-source example could not be validated. These are reported observations, not independently reproduced defects or acceptance evidence.

The [JJAB Maps pilot feedback](https://github.com/BenoitBouillard/reqspindle/blob/cd34fe25692d73a1e6a67f8934d7022e251342e0/docs/reviews/jjabmap-pilot-feedback.md) independently motivates version-pinned guidance, ordinary Git checkout instructions, agent instructions, bounded incremental adoption and version discovery. Its verification-specific proposals remain assigned to later milestones.

## Engineering artifacts

- [Use cases](../use-cases/m3-2.yaml): RSP-UC-026–028. Reuse existing validation, policy and authoring use cases.
- [Requirements](../requirements/m3-2.yaml): RSP-REQ-200–213. All draft. Tags M3.2 follow M3.1 because the current milestone field accepts integer milestone labels only.
- Proposed parallel ID allocation: leave RSP-REQ-186–199 available to M3.1 completion and allocate M3.2 from 200. This is a proposed reservation, not a global lock; coordinate with the M3.1 agent and recheck all IDs at integration. No existing records are modified.

## Candidate delivery order

1. Documentation, version discovery, severity and wording corrections (200, 205, 209–213).
2. Empty collections and safe initialization (201–204).
3. Concise text reports and identifier discovery (206–208).
4. Independent review, installed-wheel onboarding demonstrations and relevant regression checks.

## Open design questions and transition obligations

- Define exact init inputs, output layout, conflict handling and rollback behavior, including behavior before the first Git commit. Do not implicitly initialize Git, create a commit or change the current HEAD/provenance prerequisite.
- Define the empty-collection contract for validate, JSON reports and build/portal consumers. Explicitly decide whether a configurable CI nonempty gate is needed and what report/schema version changes are warranted. NO_ARTIFACTS is an existing M1 input-rejection contract; empty arrays are invalid in the current artifact schema. Record approved successor behavior and regression mapping rather than silently editing historical M1/M2 contracts. Distinguish legitimate emptiness from missing configuration, malformed artifacts, missing relationship targets, unsafe paths and discovery/read failures.
- Define concise text default versus an explicit option and retain access to full policy details. Keep JSON contracts and stable identities unless a reviewed transition explicitly changes them.
- Define next-ID CLI syntax, identifier scope (working tree, reachable history, local refs, deleted artifacts, shallow history) and conservative behavior when Git inspection is incomplete. Do not fetch, execute repository-controlled code, modify Git or promise global reservation. Preserve bounded safe inspection; historical non-reuse and branch coordination remain governance responsibilities.
- Check whether versioned agent guidance should be a standalone skill in addition to reusable project instructions. Do not mandate a particular coding agent or external service.
- Preserve the read-only and offline guarantees of validate, rules, policies and build; init is a separately authorized write operation. Preserve supported platforms and package/runtime constraints.
- No multi-repository resolution or placeholder external references (M5), structured source-reference or semantic coverage assessment (M4 and subsequent milestones), evidence assessment (M7), release/change impact (M8), diagnostic localization, or linked-worktree support in this proposal. French-authored content must continue to work.

## Acceptance planning (not executed)

Exercise the installed candidate package in an ordinary independent Git checkout. Demonstrate pinned installation, version discovery without project context, non-destructive initialization, empty collection validation, first actor and use case, context-driven policies, readable and detailed reports and deterministic candidate IDs. Include negative examples for existing files, unsafe paths, unresolved HEAD, malformed inputs, unresolved links, incomplete identifier history and obsolete IDs. Demonstrate a bounded existing-product adoption workflow using the versioned agent guide. Verify JSON and portal behavior on a legitimate empty collection and relevant nonempty regression fixtures. Define actual test artifacts after owner review of scope and contracts; record real results only.

ApiScale can continue on v0.2.0 without waiting for M3.2.
