# ReqSpindle Engineering Guide

## Records and links

Use the approved artifact types: actor, use case, requirement, component,
interface, decision, risk, test case, test execution and release. A canonical
ID binds the authorized namespace, type prefix and positive numeric suffix.
Use typed relationships and canonical IDs for links, for example an
`involves` link from a use case to an actor, an `addresses` link from a
requirement to a use case, or a `verifies` link from a test case to a
requirement. Keep test definitions separate from executed evidence, including
the tested revision, environment, commands, observed outcomes and omissions.

Start with draft records, record source provenance and mark open questions
explicitly. Move records through review using project governance. Record
explicit, attributable human approval before promoting records to approved.
Record the authorization, reviewed revision, affected IDs and resulting
decisions in version control. An authorization may cover a defined group
under documented review criteria. Seek renewed approval for normative changes.
Keep deferred records in draft and record the reason.

Review linked artifacts for lifecycle and semantic consistency before approving
a baseline. Approve a required successor before or together with obsolescence.
Retain the complete historical record, original ID and relevant links,
identify the successor, and review incoming links. Document applicability
limits and preserve unaffected verification obligations.

Approval accepts a definition. Implementation, verification, mitigation
effectiveness and residual risk acceptance each need their own evidence or
decision. Reuse earlier test evidence after reviewing the tested revision,
configuration and impact of the change.

`reqspindle next-id` scans current configured files only and returns an
advisory candidate without reservation. IDs absent from that scope may already
exist in other branches or history. Never reuse historical IDs even if a
candidate suggests one. Coordinate allocation across parallel branches and
contributors. Successful structural validation does not establish historical
non-reuse or engineering completeness.

## Adopt and activate policies incrementally

Start with a bounded collection in an ordinary existing project. Inventory
the directories and include patterns, preserve unrelated content and check
which files are untracked or ignored. Validate with the default policies
before adding overrides. Inspect the resolved settings with `reqspindle policies`
and population and outcomes with `reqspindle validate --verbose`. A complete
empty input can validate successfully while describing nothing about the
system under development.

For a concrete progression, add two actor records in status `in_review`, each
with a title and description. With no use cases, `ACTOR_UNUSED` is not
applicable to either. Then add an in-review use case with an `involves` link to
the second actor. The rule has one pass and one warning against the first
actor with its default settings. Switch the root configuration to
`config_version: "0.2"` and add a global severity:

```yaml
policies:
  ACTOR_UNUSED:
    severity: error
```

The same violation is now an error. Add a status-specific setting to phase in
enforcement by lifecycle status:

```yaml
policies:
  ACTOR_UNUSED:
    severity: error
    by_status:
      in_review: info
```

The status override takes precedence for the in-review actor, so the same
violation is now an info. Recheck effective settings and validate before
expanding scope. Compare diagnostics by stable identity across revisions.
Investigate new findings and record the disposition of unresolved findings
before baseline acceptance. Preserve policy strength, acceptance criteria
and traceability when resolving diagnostics. Record the rationale for policy changes and the actual
verification results.

## Independently versioned sources

Use config version `"0.4"` with context `federated-source` in each ordinary
local Git checkout. Keep the existing single source entry, set its path to
`.`, and declare the namespaces that the checkout owns. The source key must
match the key in the integration configuration.

For a synthetic system source, place this configuration in
`controller-system/reqspindle.yaml`. Use matching keys and distinct owned
namespaces for the server and firmware.

```yaml
config_version: "0.4"
context: federated-source
project: Controller system
sources:
  - key: system
    path: .
    namespaces: [SYS, AUX]
    include: [records/*.yaml]
```

Place a separate `reqspindle.yaml` in the integration directory. For example:

```yaml
config_version: "0.4"
context: federated-project
project: Controller
sources:
  system: ../controller-system
  server: ../controller-server
  firmware: ../controller-firmware
```

All declared roots are required. Relative paths start at the integration
directory. Each source supplies its own selectors, policies and waivers. Transfer
a whole namespace by moving its records and ownership together. Existing artifact
IDs and authored typed references continue to identify the transferred records.
For example, to transfer SYS to the server, keep AUX in the system
configuration, add SYS to the server configuration, and move all SYS records
into files selected by the server. Validate the integration after changing
both configurations, then query the moved ID and compare source ownership.

```sh
reqspindle validate --project integration --source system --format json
reqspindle policies --project integration --source server
reqspindle traceability --project integration --source system --matrix source-verification --format json
reqspindle next-id --project controller-firmware --type requirement --namespace FW
```

Validation filters displayed diagnostics after collection. Traceability filters
requirement owners while keeping targets from other sources. Consult a
federated-source directory directly for local observations. Local consultation
can identify external references and observed verification links. Global
coverage requires a complete, structurally valid project collection.

Federated validation uses report 0.4, policies discovery uses 0.3, traceability
uses 0.2 and build results use 0.3. Standalone commands keep the released formats,
including for explicit config 0.4 standalone. Context-free rules discovery uses
0.3 and includes federation diagnostic codes.

A federated traceability exit 1 can deliver a qualified unavailable or invalid
collection result. Exit 2 can deliver a qualified result for an operational
collection failure. Require empty stderr, the expected version and outcome, and
a complete rendition before consuming such results. JSON requires a complete
schema-valid document with its final LF. CSV requires the versioned header,
metadata, the prescribed number of records and the terminal end record followed
by LF. Text ends with `End of traceability result (rows=N)` followed by LF.
A result cut short during transport is unusable, including one ending on a data
row boundary.

A federated build takes shared presentation and publication options from the
integration config. Each source authorizes its own resource paths and committed
source link templates. The Sources page shows observed revisions, workspace
state, collection outcomes and directed source dependencies. Serve output
statically over HTTP, including on nested routes.

```sh
reqspindle build --project controller-firmware --output-dir build/local --format json
reqspindle build --project integration --output-dir build/unified --format json --require-publishable
```

In CI, keep the validation and build result files outside selected engineering
inputs. Check the process exit and the indicated validation, generation and
publication states. Use a fresh output directory for each build. Local
consultation can succeed with external references and unavailable global
coverage. A source-local portal is ineligible for official federation
publication. On Linux and macOS, agents can rehearse these commands with
independently committed local fixtures and an integration directory outside
Git. Existing standalone projects can keep their current configuration.

Official federation publication requires complete collection, known clean
sources and the selected publication policy. A complete invalid collection can
qualify under `diagnostic_allowed` when its diagnostic-only generation verifies
and the other gates pass. Baseline acceptance and publication authorization are
separate. Authorization binds the verified payload and the SHA-256 of the exact
integration configuration bytes. Changing a comment changes those authorization
bytes even when generated content is identical.

## Engineering documents

Use artifact schema 0.3 to attach repository Markdown documents to any item
type with the optional `documents` list. Files using 0.1 and 0.2 stay valid
and unchanged; 0.1, 0.2 and 0.3 files can be mixed in one collection. Schema
0.3 keeps every 0.2 field, including `implementation_refs`. In this example
the item is declared in `artifacts/requirements.yaml` and the document is
`docs/architecture/audit.md`:

```yaml
schema_version: "0.3"
artifacts:
  - id: DEMO-REQ-001
    type: requirement
    title: Audit trail
    status: draft
    description: The service shall record every configuration change.
    documents:
      - ../docs/architecture/audit.md
      - ../docs/architecture/audit.md#retention-period
```

Each entry is `PATH` or `PATH#FRAGMENT`. `PATH` is a relative POSIX path to a
`.md` file, resolved from the directory of the file that declares the item and
never percent-decoded. It must stay inside the declaring source; absolute
paths, backslashes, `:`, `?`, control characters, `.git` segments and links
are refused. Entries must be unique and non-blank. A fragment selects a
heading with the GitHub convention: lowercase the heading text, drop
characters other than letters, marks, numbers, `_`, `-` and spaces, and
replace spaces with `-`; repeated headings get `-1`, `-2`. Fragments are
percent-decoded UTF-8 and compared exactly, so `#café` and `#caf%C3%A9` both
select "Café". Only a document named by an item declaration is included; a
section reference includes the whole document once.

Keep documents outside the `include` patterns of the source: a Markdown file
matched by `include` is read as an artifact file and fails without artifact
front matter. A project created by `reqspindle init` includes
`docs/<kind>/*.md`, so place documents in another directory such as
`docs/design/` and, from `docs/requirements/requirements.yaml`, refer to
`../design/audit.md`.

`reqspindle validate` and `reqspindle build` check every reference after a
valid graph has been established. An unusable reference produces the warning
`DOCUMENT_REFERENCE_INVALID` with a reason: `invalid`, `outside_source`,
`unsafe`, `missing`, `limit` or `encoding`. A fragment without a matching
heading produces `DOCUMENT_SECTION_MISSING`. Both report the declaring file;
in JSON output they also carry the item as `artifact_id` and a `document`
object with the literal `reference` and the `reason`. They have fixed warning severity, cannot be configured
or waived, do not change policy compliance or exit codes, and do not by
themselves block generation. A malformed `documents` field (not a list,
blank or repeated entries) remains the structural error
`ARTIFACT_SCHEMA_INVALID`. An unreadable document after a successful
existence check is the operational failure `INPUT_UNREADABLE`.

A document may hold at most 1 MiB of UTF-8 without a byte-order mark; a run
includes at most 1,000 documents and 16 MiB of document text, counted in
reference order. Documents never create relationships, coverage or
traceability. In a federated project each reference stays inside the source
that declares the item; documents of another source are not reachable.

Runs whose items declare `documents` emit successor output versions: report
0.5 (federated 0.6), build result 0.4 (0.5), generator input 4 (5), portal
data 0.4 (0.5) and manifest 0.3 (0.4). Other runs keep the released versions.

The portal lists documents under Documents, as a list and as a source and
directory tree. A document page shows a table of contents, the content with
linked headings, the declaring items with the selected section, provenance
and the Markdown source. Item pages list their declared documents in authored
order and mark unavailable ones with the reason. Document content follows
the same rules as item Markdown: no raw HTML, Mermaid fences render as
diagrams, and PNG, JPEG or WebP images resolve relative to the document and
appear only when listed in `portal.resources.include`. Links to item IDs,
`#fragment` headings of the same document and relative `.md` links to an
included document of the same source become portal links; other links stay
visible as unavailable text, and linked files are never collected.
Publication eligibility reports `DOCUMENT_NOT_COMMITTED` when an included
document's bytes do not match the committed revision.

The header search opens the Search page, which finds items and documents by
title, path, source and text with All, Artifacts and Documents filters. Use
"Open in artifact catalogue" for artifact facets and sorting.

## Project documents

Select whole documents for the project, without inventing an item, with a
`documents` list at the root of the source's own `reqspindle.yaml`. The list
needs configuration version 0.5 with an explicit `context` of `standalone` or
`federated-source`; configurations 0.1 to 0.4 keep their contracts and reject
the key, and existing projects need no migration. Version 0.5 otherwise
accepts exactly the 0.4 settings.

```yaml
config_version: "0.5"
context: standalone
project: Demo
sources:
  - key: demo
    path: .
    namespaces: [DEMO]
    include: [artifacts/*.yaml]
documents:
  - docs/engineering-process.md
  - docs/system-scope.md
```

Each entry is a path to a `.md` file relative to the repository root, using
the same rules as item references, without a `#fragment`: a fragment makes
the entry an invalid target. `..` segments are allowed only while the path
stays inside the repository. Entries must be unique, non-blank strings; any
other list shape is the configuration error `CONFIG_INVALID`. There is no
globbing, recursion or title, and ordinary links never add documents. As for
item references, keep these documents outside the source's `include`
patterns; in a project created by `reqspindle init`, use a directory such as
`docs/design/` and add `context: standalone` when changing `config_version`
to `"0.5"`.

In a federation, each source declares its own documents in its
`federated-source` configuration; a `federated-project` integration
configuration (0.4 or 0.5) cannot contain the key. Sources using 0.4 and 0.5
can be mixed. A source can only select its own files.

A document selected by the configuration and by items is included once, and
item pages, backlinks and section scopes stay as declared. Both mechanisms
share the 1 MiB, 1,000-document and 16 MiB limits, counted first over
configuration entries in source order, then over item references.
Unusable entries produce `DOCUMENT_REFERENCE_INVALID` with the same reasons
and fixed, non-configurable, non-waivable warning severity. They are located
at the source's `reqspindle.yaml` and carry `artifact_id: null` and the
literal `reference`.

When documents are evaluated and at least one evaluated source configuration
contains `documents`, even an empty list, runs emit report 0.7 (federated
0.8), build result 0.6 (0.7), generator input 6 (7), generation proof v6 (v7)
and portal data 0.6 (0.7); manifests stay 0.3 (0.4). Otherwise, runs whose
items declare documents keep the versions above, and runs that evaluate no
documents, such as a rejected configuration, keep the released versions.

The overview shows a Project documents section, grouped by source in a
federation, with a link to each available document and the unavailable
entries without links. It is hidden when no entry is declared and never lists
documents selected only by items. Project documents appear in the Documents
catalogue and the Search page, and their pages are marked "Project document".
Rendering, image authorization through the source's
`portal.resources.include`, provenance and `DOCUMENT_NOT_COMMITTED` apply
unchanged.

## Authored Mermaid diagrams

The portal bundles Mermaid **12.4.1** locally. Put a diagram in a standard
`mermaid` fenced Markdown block in any artifact body, in any source repository:

````markdown
```mermaid
flowchart LR
    R[Requirement] --> T[Verification test]
    T --> E[Execution evidence]
```

```mermaid
sequenceDiagram
    Owner->>Portal: Consult requirement
    Portal-->>Owner: Source and traceability
```
````

Diagram labels (including artifact IDs) are documentary text. They do not create
artifact links, typed relationships, lifecycle states or verification evidence.
The ordinary Markdown renderer and raster image admission rules still apply.

The bundled release includes flowcharts, sequence, class, state, entity
relationship, requirement, Gantt, pie, user journey, Git, mindmap, timeline,
quadrant, XY, block, packet, architecture, Kanban, C4, radar, Sankey and treemap
diagrams. Beta/experimental syntax can change in future pinned versions; use the
syntax supported by 12.4.1 rather than assuming the latest online examples apply.
External icon packs, remote fonts and image references are unsupported. ZenUML
requires an additional upstream integration and is not included. See the
[Mermaid syntax documentation](https://mermaid.js.org/intro/) for detailed syntax.

Rendering needs JavaScript and starts when a diagram becomes visible. The engine
loads only when needed. Build and validate do not run Mermaid or check diagram
syntax; invalid syntax alone does not affect publication eligibility. A failed,
unsupported or rejected diagram shows a local explanation and preserves its
source; other content remains usable.

Use Diagram source to inspect the authored text. The … (Diagram actions) menu
contains Copy source, Export SVG and Export PNG. Open it with Enter or Space,
use Tab to reach its actions, and press Escape to close it. In narrow views, the
diagram toolbar uses icons with accessible names and hover tooltips; menu actions
retain their labels to distinguish the export formats.
Enlarge diagram opens a full-screen dialog; Escape or Close diagram returns to
the page. Drag to pan. Scroll the mouse wheel or pinch the trackpad over the
diagram to zoom around the pointer; scrolling outside the diagram keeps normal
page scrolling. You can also use the zoom buttons, or focus the diagram and use arrow
keys to pan, plus/minus to zoom and zero to reset. Light and dark themes follow
the portal theme. Export SVG or Export PNG prepares a local download of the full
diagram, independent of the current zoom/pan. Exports are available only after a
supported, image-free diagram renders successfully. A theme update invalidates
previous downloads and rerenders the diagram.

The engine uses native strict mode, protected configuration, text labels, a
50,000 UTF-16 code-unit raw source guard (including comments) and the native
50,000 text/500 edge limits. Oversized source is rejected before rendering;
reported native errors, including replacement error diagrams, cannot be
exported. Native limits are not execution-time or memory guarantees.

There is no iframe or separate rendering isolation. Native rendering can retrieve
authored same-origin images, including SVGs and paths outside the portal directory
on the same origin, before detecting unsupported output. The owner accepted this
residual risk for the current trusted-project usage. Detected image-bearing output
is discarded and cannot be exported; the simple output check is not an exhaustive
resource detector or a general sanitizer. Off-origin automatic retrieval remains
blocked by the portal CSP. Strict mode does not disable every user-activated HTTPS
link; follow diagram links only when you trust their destination. Do not treat
strict mode as a guarantee against engine defects or expensive layouts. Reconsider
the trust assumptions before hosting untrusted projects for other users.

## Regenerate and preview a portal

`reqspindle build --project PATH --output-dir DEST` writes to a safe new or
empty destination or replaces a complete verified ReqSpindle portal. The
previous portal may come from another project. The command refuses modified,
incomplete or unrelated contents and protects source and configuration paths.
A failed generation preserves the previous verified portal. A publication
gate rejection still leaves a complete local portal. Keep ordinary output in
an ignored directory or outside the project when using clean-workspace gates.

`reqspindle serve --project PATH --port 8000` generates in private temporary
storage and serves the latest successful portal on loopback. Open the URL
printed by the command. The service coalesces changes to relevant standalone
or federated project inputs, then refreshes open pages at their current URL.
An operational error displays an unavailable or stale state until a later
successful build. Use Ctrl+C to stop. Use an ordinary static host with
`build` output for sharing and continue to apply the usual publication gates.

## Portal presentation preferences

The portal remembers two presentation preferences in the reader's browser:
whether the navigation sidebar is expanded or compact on wider screens, and
the optional columns chosen in each catalogue and in the Diagnostics table.
Use the Compact navigation button at the top of the sidebar to switch modes;
in compact mode each destination keeps its icon, its accessible name and a
tooltip. Reset in a catalogue or in the Diagnostics table restores its default
columns and forgets its stored selection, together with clearing its search and
filters. ID and title columns cannot be hidden.

These values are kept only in the browser's local storage, under keys scoped
to the location where the portal is hosted. Portals hosted under different paths
of one origin keep separate preferences, and regenerating a portal at the same
location keeps them. Nothing else is stored: no engineering data, identifiers,
search queries, filters or results. Preferences are never sent to a server,
synchronized, added to shared URLs or written to generated output. When nothing
is stored, the portal uses its defaults; invalid or obsolete stored values are
ignored; when browser storage is unavailable the controls still work for the
current page. Clear the site data in the browser to remove them.
