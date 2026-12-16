# M3.4 — Engineering documents: architecture and design contracts

Status: design proposal prepared under the [M3.4 integrated delivery pilot authorization](../reviews/m3-4-integrated-delivery-authorization.md) at starting revision `7103233809e23cc6a9d0db41079796acc75ebc37`. It is not an owner approval. Independent review of this design, the implementation and its evidence is consolidated at the end of the assignment. The governing contract is the approved specification: RSP-REQ-345–354, the amended RSP-REQ-246 and RSP-REQ-152, RSP-TST-325–332 and the amended RSP-TST-232 and RSP-TST-123, with the [functional decisions](../planning/m3-4-decisions.md) and the accepted N1–N2 and D1–D9 obligations of the [approval record](../reviews/m3-4-specification-approval.md). The decision rationale is proposed in [RSP-ADR-014](../decisions/adr-014-engineering-documents.md).

## 1. Solution outline and reuse

Documents are an evaluation fact attached to the validated engineering graph, then a portal projection. No new artifact kind, configuration key, command, renderer, sanitizer, isolation mechanism or storage is introduced.

| Concern | Reused mechanism | M3.4 addition |
| --- | --- | --- |
| Input envelope, dispatch | `graph.envelope`, `ARTIFACT_VALIDATORS`, strict YAML/Markdown profiles | Artifact schema 0.3 (D1) |
| Confined reads | `filesystem.read_input` (no symlinks, nested `.git` refusal, size checks, change detection), federated `RootBinding` | Document reader with a separate document budget (D6) |
| Evaluation and diagnostics | `Evaluation.add`, restitution ordering/limits, rule catalogue | `reqspindle/documents.py` stage; two fixed warning codes (D3) |
| Markdown rendering | `portal/render.py` closed token renderer, Mermaid fences, raster media (`portal/media.py`) | Optional heading identifiers and heading shift; document-relative link and image resolution |
| Provenance, identity, publication | Media committed-match check, generation proof, manifest, inventory, `publication_decision` | Document digests in proof and manifest; `DOCUMENT_NOT_COMMITTED` reason (D7) |
| Portal | `static.py` pages, `status.html`, portal data shards, `search.ts` semantics | Documents catalogue (list, tree), document pages, item references, global search page (D5) |

Affected components: RSP-CMP-002 (collection and validation), RSP-CMP-003 (configuration/rules catalogue), RSP-CMP-007 (portal generation), RSP-CMP-008 (portal consultation), RSP-CMP-001 (CLI/guide delivery).

## 2. Artifact schema 0.3 and mixed versions (D1, N1, N3)

`schemas/artifacts-0.3.schema.json` is artifact schema 0.2 with a new `$id`, `schema_version: "0.3"` and one additional common property on every artifact kind:

```yaml
documents:            # optional, every kind
  - ../architecture/system.md
  - ../architecture/portal.md#security
```

Structural contract: an array of unique strings, each 1–1024 characters and containing a non-whitespace character. A non-array value, a non-string or blank item or a repeated exact string is a malformed field and keeps the existing structural semantics (`ARTIFACT_SCHEMA_INVALID`, blocking integrity error). Everything else about a reference string is evaluated by the document stage and is never a structural error. Schema 0.3 retains every 0.2 capability, including `implementation_refs` on test cases (N1 vector: a 0.3 test case carrying both fields). Files 0.1 and 0.2 are dispatched to their unchanged schemas, so `documents` in either is `ARTIFACT_SCHEMA_INVALID`, and `implementation_refs` remains invalid in 0.1 (N3). Versions 0.1, 0.2 and 0.3 coexist per file in YAML bundles and Markdown front matter; identities, endpoint rules, duplicate detection and `next-id` (which uses the same envelope dispatch, RSP-REQ-208) are version-independent. No input is rewritten.

## 3. Reference grammar and resolution (D2, D4)

A reference is `PATH` or `PATH#FRAGMENT`, split at the first `#`.

- `PATH` is a literal repository-relative POSIX path, not a URL; it is not percent-decoded. It must be non-empty, contain no backslash, control character, `:` or `?`, must not start with `/`, must consist of non-empty segments that are `.`, `..` or safe file names (the existing `safe_segment` rule), must not contain a `.git` segment (any case) and must end in `.md` (any case).
- `FRAGMENT` is percent-decoded as strict UTF-8 and must be non-empty after decoding.
- The path is joined to the directory of the declaring file (YAML bundle or Markdown front-matter file) and lexically normalized. A result that is `.`, absolute or starts with `..` escapes the declaring source and is not read.
- The document identity is `(source key, normalized logical path)`, independent of the fragment. Each identity is read at most once per run through the declaring source's confined root; the same path in different sources is two documents. There is no cross-source syntax.

## 4. Heading anchors (D2)

One function (`documents.headings`) parses the document with the portal's Markdown parser and is used by validation, portal headings, the table of contents and fragment resolution. For each heading in document order, the text is the concatenation of its inline text, entity and code-span contents (emphasis and link text included; raw HTML and images excluded). The slug follows the GitHub convention: lowercase; remove every character that is not a letter, mark, number, connector punctuation (`_`), hyphen or space; replace each space with `-`. Repeated slugs use the GitHub counter rule (`a`, `a-1`, `a-2`, skipping already used values). A fragment matches when it is exactly equal (case-sensitive) to a slug after percent-decoding, so `#café` and `#caf%C3%A9` select the heading "Café".

Portal element identifiers must remain inside the existing safe local-route alphabet. A slug consisting only of `[a-z0-9_-]` gets the identifier `h-<slug>`; any other slug gets `u-<first 24 hex digits of SHA-256(slug)>`. Generated links always use these identifiers; authors keep writing GitHub anchors. The document title is the text of the first heading of any level, or the file name when there is none or its text is empty.

## 5. Diagnostics and classification (D3)

| Situation | Outcome |
| --- | --- |
| Malformed field shape | Existing `ARTIFACT_SCHEMA_INVALID` integrity error |
| Grammar violation, absolute path, URL, `.git` segment, source escape, symbolic link or non-regular file, nested Git repository on the path, missing file, document limit exceeded, invalid UTF-8 or BOM | Warning `DOCUMENT_REFERENCE_INVALID`; target not read or not included |
| Available document, fragment not matching any heading | Warning `DOCUMENT_SECTION_MISSING`; the whole document remains available |
| Operating-system read failure other than absence, or a file changing while read | Existing operational failure `INPUT_UNREADABLE` (exit 2) |

Each warning carries `artifact_id`, the declaring `location` (source, logical path) and `document: {reference, reason}` with `reason` in `invalid`, `outside_source`, `unsafe`, `missing`, `limit`, `encoding` or `section_missing`. The stable identity for comparison is (code, artifact ID, location, reference). Severity is fixed: both codes are in the installed rule catalogue with category `document`, unit `artifact`, a single built-in `warning` default, `configurable: false`, `waivable: false`. Policy and waiver configuration accept only policy codes, so a document code in `policies` or `waivers` remains `CONFIG_INVALID`. The warnings count in `summary.warnings` and restitution like other warnings; they do not change exit codes, integrity or policy compliance (compliance continues to be derived from policy outcomes, as the report contracts require), and they do not by themselves block generation or publication. Document references never create relationships, graph edges, matrix entries or coverage.

The stage runs in `validate` and `build`, after a valid engineering graph has been established (the same precondition as policies), over the records of the evaluated scope in identifier order and references in authored order. In a federated project the graph is the authoritative graph; in source-local consultation it is the observed source graph. When integrity is invalid or the collection is incomplete, documents are not evaluated, as with policies.

## 6. Limits (D6)

Per document 1 MiB (1,048,576 bytes); per run 16 MiB of document bytes and 1,000 distinct documents, counted in deterministic first-reference order. Exceeding a limit yields `DOCUMENT_REFERENCE_INVALID` with reason `limit`; other documents remain available. These limits are independent of the engineering input budget. Document content then follows the unchanged controlled Markdown, Mermaid and raster rules: images resolve relative to the document and are admitted only through the declaring source's `portal.resources.include` allowlist and existing raster checks; rejected images and failed diagrams keep their existing explanatory states.

## 7. Portal design (REQ-348–352, D4, D5, N2)

- **Routes.** Document page `documents/<sha256 of the canonical JSON array [source, path]>.html`; catalogue list `documents/index.html` and tree `documents/tree.html`; global search `search/index.html`. Routes are deterministic and independent of host paths.
- **Navigation.** "Documents" is added to the Project group of the shared navigation. The header form submits `q` to the global search page (amended REQ-152).
- **Catalogue.** Static list (title, path, source; ordered by title, source, path) and static tree grouped by source then directory, using native disclosure widgets; links between the two views. Only available documents selected by declarations appear, once per identity.
- **Document page.** Title, source and path; then separate collapsible Contents (nested heading links, without added numbering) and Declaring items ("Whole document" or "Section: title" per reference) sections; the complete rendered document; and a collapsed section holding provenance (source, path, revision, workspace state, size, SHA-256, committed-match status, committed links when configured) and the Markdown source. There is no permanent secondary column (M3.6). A genuine leading heading, with no displayed authored content before it, is presented once as the page title, keeping its inline links, formatting and anchor, and is not a Contents entry; a title heading preceded by content stays in place and in Contents. Heading levels preserve the authored hierarchy without introducing a skipped level, and anchors are unchanged. A document whose bytes are not established as committed is labelled accordingly.
- **Item pages.** A "Documents" section lists each declared reference in authored order: linked document title and section title when available, otherwise the literal reference marked unavailable with its reason. The normalized record keeps the authored list.
- **Markdown links.** On item and document surfaces: item IDs using the existing convention; `#fragment` on document pages to a heading of the same document; relative `*.md` links (resolved from the authoring file, percent-decoded as before) to an included document of the same source, with a valid fragment when present; existing links to Markdown artifact files and external HTTP(S) links unchanged. Anything else stays visible as non-clickable "link unavailable" text. Linked files are never collected.
- **Global search (D5).** Artifact rows are built exactly as for the all-artifacts catalogue and matched with the same `search.ts` normalization, conjunction and weighting; document rows use fields title (weight 8), logical path (4), source (2) and Markdown text (1), with an exact logical-path match ranked first like an exact ID. Results are ordered by exactness, rank, identifier/path, then artifacts before documents, then source. Filters All (default), Artifacts and Documents; reset; result type and source shown; state in the URL only (`q`, `type`). An "Open in artifact catalogue" link carries the query to the unchanged catalogue for facets and sorting (N2). The artifact catalogue, its facets and artifact counts are unchanged; documents are not artifacts.

## 8. Provenance and publication (D7, REQ-354)

The evaluation reads document bytes once; the build reuses those bytes (no second read). For each included document the build computes the committed-match status as for media (`git ls-tree` blob identity at the observed HEAD of the owning source): `committed_match` or `unknown`. The generation proof binds every included document as `{source, path, size, sha256, provenance}` together with the reference resolution facts; the manifest repeats the document list next to `resources`. Pages are produced from the bound bytes, so identical inputs yield identical output. `publication_decision` adds `DOCUMENT_NOT_COMMITTED` when an included document is not `committed_match`, independent of `publication.require_clean`; technical eligibility never grants publication authority. Untracked or modified documents can still be generated for local consultation and are labelled as not established as committed. Committed source links use only the owning source's configured templates.

## 9. Output versions and compatibility (D8, REQ-297, REQ-083)

A run is **document-aware** when its evaluated graph contains at least one record carrying `documents` (even empty). Document-aware runs use successor versions; all other runs keep the released versions and byte shapes. Successor schemas compose the released definitions by reference and override only the artifact record, diagnostic, catalogue and document members.

| Contract | Released (unchanged) | Document-aware standalone | Document-aware federated |
| --- | --- | --- | --- |
| Artifact input | 0.1, 0.2 | 0.3 | 0.3 |
| `validate` report | 0.3 / 0.4 | 0.5 | 0.6 |
| `build` result | 0.2 / 0.3 | 0.4 | 0.5 |
| Normalized generator input | 2 / 3 | 4 | 5 |
| Generation proof domain | v2 / v3 | `reqspindle-generation-v4` (identities-4) | `reqspindle-generation-v5` (identities-5) |
| Portal data | 0.2 / 0.3 | 0.4 (adds `document` rows) | 0.5 |
| Portal manifest | 0.1 / 0.2 | 0.3 (adds `documents`) | 0.4 |

The context-free `reqspindle rules` command is unchanged (rules 0.3): it has no project and so cannot be document-aware, and its consumers keep their released contract. The two fixed document rules appear in the document-aware rule catalogue carried by normalized input 4/5 (`normalized-input-4#/$defs/catalogue`) and so on the portal rules page of document-aware runs; their codes and fixed severity are also visible in every diagnostic. `policies` 0.2/0.3, traceability exports, `next-id` report 0.1 and configuration formats are unchanged. The browser accepts portal data 0.1–0.5. HTML pages change for every run (navigation, header search target, search and catalogue pages); HTML is not a versioned contract. No migration is required; schemas 0.1 and 0.2 files are byte-identical.

## 10. M5.1 reconciliation (D9)

Not performed here; `work-m5.1` is untouched. When M5.1 incorporates M3.4 it must: accept artifact schema 0.3 wherever it validates mutable fields, selecting the schema from each file's declared version; preserve `documents` in returned artifact details; recognize 0.3 as a change-set destination without silent envelope migration of 0.1/0.2 files; preserve mixed-version collections; reconcile its output schemas with the successor versions above; and keep MCP document retrieval subject to its own authorization (REQ-315, TST-302). A portal document declaration does not authorize MCP document access. Affected: REQ-310, 315, 317–321, 335; TST-298, 302, 304, 305, 307, 316.

## 11. Residual limitations

The heading convention reproduces GitHub's documented slug rule for ordinary text headings; headings built from raw HTML or exotic Unicode may differ from GitHub's rendered anchors. Documents are evaluated only on a valid, complete graph. Document byte limits do not bound Markdown parse or browser rendering time beyond the existing native limits. Search loads the full text of included documents into the browser, bounded by the document budget.
