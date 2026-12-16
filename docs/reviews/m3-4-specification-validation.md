# M3.4 specification validation before independent review

**Disposition — SPECIFICATION_CORRECTIONS_REQUIRED**

Validation ran on 2026-12-15 against candidate `b9e4380ae67cb618f74eee7c0b55603ec3de9a4e` (tree `6d3fbfc079918e0aa2c13f62db2940fc8dc5a6b8`) on `work-m3.4`. Local `work-m3.4` and `origin/work-m3.4` resolved to that commit, and the working tree was clean. The parent revision is `feb22557e6869e1ae02ace8a4d557539e5280fbb` (tree `95ad051c73ac5cb209fcb5b518bf15b254b8ed7f`). The branch base is main at `0603c312a8419a1b006f3d08cedc64b21de2663c`.

The reviewed inputs were the [functional decisions](../planning/m3-4-decisions.md), [draft requirements](../requirements/m3-4.yaml) and [draft acceptance definitions](../../tests/acceptance/m3-4.yaml). The review applied AGENTS.md, the [engineering conventions](../architecture/conventions.md), the [AI execution policy](../ai-execution-policy.md) and the [verification execution policy](../verification-execution-policy.md).

The deterministic checks passed without diagnostics. Three specification corrections are needed before independent review: two amendments and one clarification. The draft artifacts are otherwise consistent with the 25 owner-approved decisions. No artifact was modified or approved.

## Environment and validator

The checks ran on macOS 27.2 arm64 with Python 3.11.7 in the existing project virtual environment. The installed ReqSpindle wheel is version `0.5.1`, the accepted baseline release tagged `v0.5.1`. This version was confirmed by distribution metadata, `reqspindle --version` and the report's `tool_version`. jsonschema 4.26.0 performed the separate schema check.

Each revision was validated in a fresh `git clone --no-local` of the local repository, checked out detached at the exact commit. Both clones had empty `git status --porcelain` output. Stdout and stderr were captured outside the repository.

```sh
reqspindle validate --project . --format json >cand.json 2>cand.err   # at b9e4380
reqspindle validate --project . --format json >par.json  2>par.err    # at feb2255
```

Two preliminary runs were discarded. A run directly in the main checkout reported `workspace: dirty`, probably because of ignored local files such as `__pycache__`, although Git showed no tracked or untracked changes. A run in a linked `git worktree` failed with `GIT_ROOT_INVALID`, the expected behavior for a non-ordinary worktree. Neither run is used as evidence.

## Deterministic validation results

| Check | Candidate `b9e4380` | Parent `feb2255` |
| --- | --- | --- |
| Exit status, stderr | `0`, empty | `0`, empty |
| Report version, status, integrity | `0.3`, `success`, `valid` | `0.3`, `success`, `valid` |
| Policy compliance, evaluation | `compliant`, complete | `compliant`, complete |
| Source provenance | `reqspindle`, exact commit, `clean` | `reqspindle`, exact commit, `clean` |
| Files, artifacts | 41, 632 | 39, 614 |
| Diagnostics (errors/warnings/infos/waived) | 0/0/0/0; detected 0, exported 0, omitted 0 | 0/0/0/0; detected 0, exported 0, omitted 0 |
| Global coverage | 256/256 assessed requirements covered; excluded: 45 draft, 3 obsolete | 256/256; excluded: 35 draft, 3 obsolete |
| Report SHA-256 | `c07ed1e9b1d0c3c95241609566594f47245f34f3ab78e88e61a934b11f83dd6e` | `25c8e1dc6a6a3b7ec75043699429d5887c52ec36e1dda586763c2c217689da3a` |

### Diagnostic identity comparison

Both revisions have an empty set of diagnostic identities: the candidate introduces none and resolves none. The ten additional excluded draft requirements are RSP-REQ-345–354. The assessed coverage population is unchanged.

### YAML and schema conformance

Both new bundles parse as safe YAML and declare `schema_version: '0.1'`. Both validate against `schemas/artifacts-0.1.schema.json` without errors. Neither file uses a `documents` field, so the installed validator could not check the proposed field itself (see F1 and the limitations).

### Artifact identities and preservation

| Check | Result |
| --- | --- |
| New artifacts | 18: RSP-REQ-345–354 and RSP-TST-325–332. All are `draft` and tagged `M3.4`. |
| Removed artifacts or changes to existing records | None. Every parent graph record is byte-for-byte identical in the candidate. |
| Changed files, parent to candidate | `docs/planning/m3-4-decisions.md` modified; `docs/requirements/m3-4.yaml` and `tests/acceptance/m3-4.yaml` added. |
| Changed files, branch base to candidate | The same three files. `git diff --check 0603c31 b9e4380` passed. |
| Duplicate IDs across candidate artifact YAML | None (619 YAML IDs, plus 13 ADRs from Markdown). |
| Known M5.1 IDs | Read from `work-m5.1` at `f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`. That branch adds 75 IDs absent from the parent, including RSP-REQ-302–337, RSP-TST-291–318, RSP-UC-029–032 and RSP-ACT-009. None overlaps the new M3.4 IDs. |
| Highest IDs in the candidate | REQ-354, TST-332. The sequence is contiguous after M3.3 (REQ-344, TST-324). |

### Typed relationships and lifecycle

All 62 new relationships resolve to existing, non-obsolete artifacts of the expected kind:

- `addresses` targets approved use cases RSP-UC-001, 002, 017, 018, 021 and 028.
- `allocated_to` targets approved components RSP-CMP-001, 002, 003, 007 and 008.
- `derives_from` targets approved requirements RSP-REQ-069, 070, 071, 079, 088, 093, 121, 170, 171, 172, 295 and 338.
- `verifies` targets draft M3.4 requirements only.

The draft requirements derive from approved parents. No approved artifact depends on a draft one, consistent with a draft bundle.

### Definition coverage of RSP-REQ-345–354

| Requirement | Verified by |
| --- | --- |
| RSP-REQ-345 Document declarations | RSP-TST-325 |
| RSP-REQ-346 Document resolution and identity | RSP-TST-325 |
| RSP-REQ-347 Document reference validation | RSP-TST-326 |
| RSP-REQ-348 Document catalogue | RSP-TST-327 |
| RSP-REQ-349 Document consultation | RSP-TST-327 |
| RSP-REQ-350 Item-document navigation | RSP-TST-326, RSP-TST-327 |
| RSP-REQ-351 Markdown link resolution | RSP-TST-328 |
| RSP-REQ-352 Document search | RSP-TST-329 |
| RSP-REQ-353 Controlled document rendering | RSP-TST-330, RSP-TST-332 (manual guide check) |
| RSP-REQ-354 Document provenance and publication | RSP-TST-331 |

Every M3.4 requirement has at least one `verifies` link from an M3.4 acceptance definition. Every M3.4 acceptance definition verifies at least one M3.4 requirement. Because the requirements are draft, the validator excludes them from the coverage percentage; the coverage above is established by definition links only.

## Specification review observations

### Consistency with the 25 owner-approved decisions

Decisions M3.4-01 to M3.4-25 map to the draft requirements as stated in the decision record's mapping table. Each decision is reflected without contradiction or added scope:

- **Field and model (01, 02, 13):** an optional list field with no titles, no DOC kind and no document lifecycle.
- **Resolution and identity (03, 07, 20, 21):** relative paths confined to the declaring repository, identity by source and logical path, and deduplication.
- **Anchors and validation (04, 10, 22):** GitHub-compatible anchors, non-blocking warnings, and evaluation by both `validate` and `build`.
- **Titles and page (05, 06, 19):** automatic titles with filename fallback, complete document inclusion, a table of contents and section navigation.
- **Catalogue and navigation (08, 09, 12, 18):** a declaration-driven catalogue with list and tree views, bidirectional links, and no engineering relationships.
- **Links (14, 15, 16):** no recursive collection, explicit ID links only, and non-clickable unresolved local links.
- **Search (17):** title, path and content, with an item/document filter.
- **Rendering, media, limits and provenance (11, 23, 24, 25):** M3.3 rendering reused, local raster handling reused, documented size limits, and existing provenance and publication mechanisms.

The proposed elaborations listed in the decision record do not introduce new mechanisms beyond the decisions. These are authored references preserved in normalized inspection, Engineering Guide coverage and digest binding.

### Findings requiring correction before independent review

**F1 — Artifact format version for `documents` is unspecified (amendment needed).** RSP-REQ-345 requires every existing artifact kind to accept an optional `documents` field. The bundled artifact schemas 0.1 and 0.2 are closed (`additionalProperties: false`), and the following approved obligations bind the recognized versions:

- RSP-REQ-005 requires structural validation against bundled schemas for recognized versions.
- RSP-REQ-246 requires concurrent acceptance of schema 0.1 and 0.2.
- Format 0.1 belongs to the approved M1 baseline.

The conventions require explicit human review for any new compatibility promise. The M4 precedent (`implementation_refs`) introduced artifact schema 0.2 by owner decision, retained 0.1 and gave no forward-compatibility promise. The decision record lists the exact schema as open.

Required correction: state in RSP-REQ-345 which artifact format version carries `documents`, for example a new version alongside 0.1 and 0.2, or an extension of an existing version. Obtain the owner's decision on that compatibility promise. If a new version is chosen, propose a revision of RSP-REQ-246, or a successor, to cover concurrent acceptance of the additional version. Extend RSP-TST-325 to cover mixed-version bundles accordingly.

**F2 — Path base for artifacts authored in Markdown front matter (clarification needed).** RSP-REQ-345 covers every existing artifact kind, including decisions authored as Markdown front matter. RSP-REQ-346, following decision M3.4-03, resolves paths "relative to the YAML file declaring the item". Required correction: in RSP-REQ-346, resolve relative to the source file declaring the artifact, whether a YAML bundle or Markdown front matter. This applies decision 03 unchanged to Markdown-authored artifacts. RSP-TST-325 already exercises every kind.

**F3 — Global search destination conflicts with approved RSP-REQ-152 (amendment or clarification needed).** Approved RSP-REQ-152 requires global search to navigate to the unified catalogue with the query applied. RSP-REQ-069 and RSP-REQ-162 define that catalogue in terms of artifacts, with filters, sorting and pagination. RSP-REQ-352 adds documents to global search and states that documents are not engineering artifacts for counts or filters. It does not derive from RSP-REQ-152 or state where mixed results are presented.

Required correction: state in RSP-REQ-352 where global search results that include documents are presented. If the destination or the unified catalogue population changes, propose the corresponding revision of RSP-REQ-152, plus RSP-REQ-069 or RSP-REQ-162 where applicable. Add the `derives_from` link to RSP-REQ-152. RSP-TST-329 should then check the global search entry and destination.

### Existing requirements reviewed without a necessary amendment

- **Markdown rendering and links (RSP-REQ-088, 170, 171, 338).** RSP-REQ-170 already anticipates "internal artifact or document links where an authorized generated destination exists" and non-invented routes for unavailable targets. RSP-REQ-088 and RSP-REQ-171 apply unchanged through `derives_from` links from RSP-REQ-353. RSP-REQ-171's wording "configured project source" is applied per declaring source under the existing M5 provenance model; this is design detail, not an amendment.
- **Provenance and publication (RSP-REQ-079, 093, 172, 295).** RSP-REQ-354 mirrors the RSP-REQ-172 media pattern for document content: logical identity, digest, inventory, committed-matching official publication and separate owner authority. No relaxation and no amendment.
- **Validation, rules and output versions (RSP-REQ-005, 044, 059, 297).** New document-reference diagnostics will change the rules catalogue and the report vocabulary. Normalized inspection, portal data and the manifest will gain document data. Approved RSP-REQ-297 already requires a version for each changed machine-readable output, so no amendment is needed. Detailed design should name the affected output versions.
- **Normalized generator input (RSP-REQ-083).** Collecting documents in the same evaluation (allocated to RSP-CMP-002) and consuming them in the generator is consistent. No amendment.
- **Detail fields and copy (RSP-REQ-125).** `documents` applies to all kinds, so the absent and type-inapplicable distinction is unaffected.

### Non-blocking observations for design and acceptance

- **O1 — Rule classification.** M3.4-10 and RSP-REQ-347 require non-blocking warnings. If the new diagnostic is a configurable policy rule, a project could raise it to error and make it blocking. Design should state whether it is a fixed-severity integrity warning or a policy with constrained severity. Owner: design. Verification: RSP-TST-326.
- **O2 — Traceability matrices.** Decision M3.4-12 mentions engineering traceability matrices. RSP-REQ-350 names requirement-to-test traceability and coverage, and graph edges. The requirement-to-allocation matrix derives from graph edges and is therefore covered, but naming it explicitly in RSP-TST-326 would make the check unambiguous. Optional wording.
- **O3 — Accessibility evidence.** RSP-REQ-349 requires the shared accessible presentation. RSP-TST-327's expected outcome mentions responsive consultation but not keyboard or assistive navigation of the catalogue tree, table of contents and section anchors. Consider an explicit accessibility assertion, or reuse of the existing portal accessibility checks. Owner: acceptance definition.

## Verification limitations

- The installed v0.5.1 does not implement `documents`. Validation therefore checks the draft artifacts only, not the proposed schema, diagnostics or example syntax in the decision record.
- No software tests or browser checks ran. Under the verification execution policy, the requirements phase is limited to ReqSpindle validation.
- M5.1 IDs were taken from the local `work-m5.1` branch at the commit above. A later remote update to that branch would need rechecking.
- Coverage is by definition only. No implementation or execution evidence exists or is claimed.
- Semantic consistency was assessed by this reviewer and does not replace the independent specification review or owner approval.
