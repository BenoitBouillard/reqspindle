# M3.2 bundled guides and maintenance

Draft M3.2 normative proposal; effective only after explicit owner approval. Accepted v0.3.1 contracts remain unchanged except for the explicit successor obligations in [transition](m3-2-transition.md).

## Managed destination and content (REQ-209–212, 215, 216, 222–225)

Default destination docs/reqspindle relative to current directory (init uses project root). docs --output-dir selects an explicitly authorized destination, including outside Git. All modes work offline without Git prerequisites. Explicit destination selection authorizes only the selected directory and managed children, not prohibited identities or redirects. Resolve relative paths in the caller's context and check existing destination ancestors, the destination itself and its managed children without following unauthorized links or junctions. Reject destinations inside Git metadata (including .git paths), unsafe redirected ancestors, or traversal into a nested repository below the authorized destination; an ordinary repository worktree is not itself prohibited. Detect prohibited filesystem identities using local filesystem inspection without requiring a Git executable or a valid repository; fail closed if safe authorization cannot be established. Apply [write safety](m3-2-init.md). Ordinary export preflights all four files and never overwrites; on write failure stop and report partial output without rollback.

| Filename | Required content |
|---|---|
| quick-start.md | Supported Python/Git/layouts, pinned Git URL and local checkout install/update, --version, init, first commit, validate/build, CLI prerequisites and exits, guide maintenance and forced-edit loss, separate runnable French draft actors/use cases example |
| engineering-guide.md | Artifact types, canonical links, namespace/ID governance, lifecycle and explicit approval, progressive policy activation with before/after example (context, overrides, status), policies inspection, provenance, existing-project adoption, tests versus executed evidence, empty validity versus completeness |
| agent-guide.md | Canonical links and IDs, draft/human approval boundaries, source provenance, missing information and untracked behavior, bounded adoption, impact review, obsolete retention, linked tests versus evidence, project Git governance and agent-neutral instructions |
| manifest.json | Versioned managed-file inventory |

Explain that ordinary Markdown documents directly inside generated artifact directories are selected by discovery and must satisfy the artifact envelope contract. The Quick Start shall describe next-id as selected-snapshot discovery, including shallow support subject to required local objects and the absence of ancestor traversal. The Engineering Guide and Agent Guide shall explicitly require retention of complete obsolete records with original IDs, historical non-reuse even if an old ID is suggested, and coordination across parallel branches. Explain that next-id assists allocation but does not allocate or reserve an ID, does not inspect ancestor history, and cannot discover IDs absent from all inspected populations. Successful structural validation does not establish historical non-reuse. No tombstone format, registry or additional enforcement policy is introduced. The example is not part of init; future multi-source examples clearly illustrative. Ship guide bytes in the installed package matching tool version. No AGENTS.md edits or agent-specific integration.

## Manifest contract

Manifest version "0.1"; JSON object with manifest_version and guides object keyed by exactly the three fixed basenames above. Each entry has exported_version (nonempty valid product version) and sha256 (64 lowercase hexadecimal digits of last exported exact bytes). No paths from manifest other than the fixed keys; reject duplicate keys, missing or extra entries, invalid fields, unsupported versions and unsafe identities. Different exported versions per guide are valid. Manifest records last successful export, not arbitrary local bytes; never rebaseline a local edit. Fingerprints detect changes, not authenticate a hostile manifest; the explicitly selected destination and fixed allowlist are the authorization boundary. Do not treat manifest as authority to modify unrelated paths. The fingerprint algorithm and field names are proposed stable contract details.

Missing or invalid manifest: refuse check, update and force without modifying anything. Give recovery instructions: move old managed files and manifest aside (preserving edits), then export anew. No automatic adoption or repair of untrusted state.

## State and operation

Compare local bytes to last exported fingerprint first; if different, mark modified even if bytes match installed guide, conservatively preserve unless force. For unmodified existing files compare installed version and bytes to determine current/outdated. Missing is distinct.

| State | check | update | update --force |
|---|---|---|---|
| Current | current | unchanged | unchanged |
| Outdated unmodified | outdated | replace | replace |
| Missing | missing | restore | restore |
| Modified | modified | preserve, warn | replace, report |
| Invalid/missing manifest or unsafe path | fail | refuse | refuse |

Check is read-only. Report per-guide outcome and aggregate result. Force valid only with update; it performs ordinary update behavior and additionally permits replacing recognized locally modified guides. It bypasses only protection based on differences from the last exported fingerprint, not protection against concurrent changes. Before restoring/replacing a guide, re-establish that its observed contents or absence, destination identity and manifest contents/identity still match the state used for the decision. Before updating the manifest, re-establish the relevant manifest and newly installed guide state. If concurrent changes are detected, stop with operational failure (exit 2), preserve the conflicting content and manifest rather than overwriting them, and report completed/remaining work and the conflict. Earlier successful changes remain; no rollback. Do not claim perfect atomicity against undetectable external modifications. Technical mechanisms are design obligations. No prompts or backups; explicitly document permanent loss of uncommitted edits. Preserve unrelated files, AGENTS.md and unchanged manifest entries for preserved edits. Update manifest for each successfully installed guide with its installed version and fingerprint. Replace guide safely before recording its new fingerprint; interruption between these operations leaves old fingerprint and causes conservative modified classification (or invalid manifest refusal), never silent adoption. Stop on operational failure, report completed and remaining work; no global transaction or rollback. A missing guide may be restored with the valid manifest. Do not claim all guides current unless all match managed installed state. See CLI for exit codes.
