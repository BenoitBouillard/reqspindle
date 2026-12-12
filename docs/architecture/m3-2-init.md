# M3.2 initialization and write safety

Draft M3.2 normative proposal; effective only after explicit owner approval. Accepted v0.3.1 contracts remain unchanged except for the explicit successor obligations in [transition](m3-2-transition.md).

## Starter layout (REQ-201, 202, 214, 218, 219)

Use the selected ordinary Git worktree root (default current directory), including unborn HEAD. The root must meet existing local-input authorization except for HEAD resolution. Generate reqspindle.yaml with config_version: '0.1', project: supplied name, sources: one entry with key: project, path: '.', namespaces: [supplied namespace], and the include list below. Validate name and namespace using existing configuration rules before writing. Default policies apply; do not generate policy overrides.

| Default directory | Custom root R directory | File | Include patterns in directory |
|---|---|---|---|
| docs/actors | R/actors | actors.yaml | *.yaml, *.md |
| docs/use-cases | R/use-cases | use-cases.yaml | *.yaml, *.md |
| docs/requirements | R/requirements | requirements.yaml | *.yaml, *.md |
| docs/architecture | R/architecture | components.yaml | *.yaml, *.md |
| docs/decisions | R/decisions | decisions.yaml | *.yaml, *.md |
| docs/risks | R/risks | risks.yaml | *.yaml, *.md |
| docs/verification | R/verification | verification.yaml | *.yaml, *.md |
| tests | R/tests | tests.yaml | *.yaml, *.md |
| releases | R/releases | releases.yaml | *.yaml, *.md |

Each listed include is prefixed by its directory, with no recursive glob. Each starter YAML file contains only schema_version: '0.1' and artifacts: []. The architecture collection can contain components and interfaces; verification and tests may contain test definitions or execution records as allowed by the general artifact model. All ten types remain supported. No fictitious records. Guides and manifest always use docs/reqspindle independently of R (see [guides](m3-2-guides.md)). Reject any custom layout that selects guide files or overlaps forbidden destinations. R is a nonempty safe root-relative literal path with existing M1 segment restrictions, not a glob. Root configuration stays fixed. Existing unrelated eligible files remain subject to normal validation; init does not certify their contents.

## Write safety (also applies to guide operations)

Authorize every destination before any writes. Reuse safe directories; reject existing generated-file destinations for init and ordinary export, including manifest. Preserve unrelated content and AGENTS.md. No writes through links, junctions or equivalent redirects, to nested Git repositories or Git metadata, or outside the authorized boundary. Recheck authorization and file identity at write/replacement time; concurrent conflicts fail safely. For managed replacement also re-establish the observed guide contents or absence and the manifest contents/identity used for authorization, classification and each manifest update. Detected concurrent changes must stop the operation without overwriting the changed state, including in force mode; see guides contract. Never overwrite an existing destination in init/export. Managed guide replacements must not change unrelated files via hard links or shared identities. Fail closed if guarantees cannot be met. No project execution, network, Git initialization, staging, commits, branches or ref modifications.

## Failure behavior

Preflight rejection creates or modifies nothing. Unexpected write failure stops the invocation immediately; retain files/directories already created, report created paths and known incomplete outputs, and provide manual recovery guidance. Do not roll back, remove existing content or claim success. No global atomicity, persistent journal, or init --force. Abrupt termination may prevent reporting; a later invocation still rejects conflicts. Users must inspect and manually move/remove partial generated output before retrying; Git cannot recover never-committed content.
