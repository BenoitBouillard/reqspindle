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
