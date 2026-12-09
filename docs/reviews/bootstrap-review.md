# ReqSpindle bootstrap review

This document records the original review. See the [resolution record](bootstrap-resolution.md) for current dispositions and the refined M1 verdict.

## Verdict

**M1 is not ready for implementation.** The product direction is sound. A local Git-backed validator, one authored direction per edge, and separate test definitions and executions are appropriate foundations. Three decisions need to land before implementation: which records and semantics M1 supports, the public CLI and JSON contract, and the filesystem trust boundary. All 12 M1 requirements have a draft test link, but the linked cases still leave consequential behavior undecided.

This review covers the working-tree baseline, including the project configuration, all catalogues and ADRs, both schemas, the minimal and ApiScale examples, the development baseline, and the acceptance and planning documents. A static check parsed three configurations and 99 artifacts and resolved all 202 authored targets, including four across ApiScale sources. Schema probes used Python's Draft 2020-12 validator. These checks concern the draft data and contracts. Product acceptance executions and requirement approvals are pending.

IDs in the coverage table use the `RSP-REQ-` and `RSP-TST-` prefixes. “Human approval” identifies proposed decisions or baseline changes that need explicit review. All findings are open.

## Findings

### BR-001 · Blocker · M1's supported records and rules are ambiguous

- **Affected:** RSP-REQ-003–007, 010, 013, 015, 024, 032 · RSP-TST-003, 004, 006, 007 · RSP-ADR-001, 002. [Requirements](../requirements/requirements.yaml) · [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Relationship rules](../architecture/traceability.md) · [Roadmap](../planning/roadmap.md)
- **Issue and rationale:** Schema 0.1 defines all ten artifact types. The only positive M1 fixture has a requirement and a use case. Generic endpoint validation appears in M1, decomposition/allocation validation in M2, test definition collection in M4, and evidence in M7. The contract is unclear for valid release records, test definitions and executions, or a decomposition edge encountered in M1. Silently skipping records could produce an apparently valid graph with missing evidence or false missing-target errors.
- **Proposed resolution:** Publish an M1 support table. A conservative option is structural validation of the bundled 0.1 vocabulary and local typed-edge resolution using the existing endpoint table. Defer decomposition cycles, configurable policies, coverage, evidence interpretation, baseline resolution and portal features. If the team prefers a smaller vocabulary, explicitly reject unsupported kinds and publish the supported subset. Add an acceptance case that distinguishes structurally valid later-milestone data from enabled behavior.
- **Human approval:** Yes, before M1.

### BR-002 · Blocker · CLI exits and JSON lack a complete consumer contract

- **Affected:** RSP-REQ-001, 008–012 · RSP-TST-004–010, 011 · RSP-IFC-001. [Verification strategy](../verification/strategy.md) · [Acceptance cases](../../tests/acceptance/m1.yaml)
- **Issue and rationale:** The exit categories and a single JSON document on stdout are useful. Clients still need exact field names and types, version value, required and nullable fields, an explicit graph-presence rule, and failure shapes when provenance or project name is unavailable. Duplicate locations could generate one diagnostic per occurrence or one diagnostic with related locations. CLI usage errors, partial collection failures, warning-only results and stderr behavior are underspecified. RSP-REQ-012 refers to report and graph outputs while the proposed command exposes an embedded graph.
- **Proposed resolution:** Approve one command and define usage handling, stdout/stderr and the 0/1/2 boundary. Adopt a versioned report schema or explicit equivalent contract with example documents for success, validation failure and run failure. Choose one embedded graph on success, define adjacency keys and empty adjacency, fix diagnostic codes and location shape, and settle whether M1 can emit warnings at all. Exercise the installed command with a strict JSON consumer in acceptance.
- **Human approval:** Yes, before M1. The output is a public interface for humans, CI and coding agents.

### BR-003 · Blocker · Repository configuration can expand the filesystem trust boundary

- **Affected:** RSP-REQ-003, 005, 009, 011, 016, 032 · RSP-TST-011 · RSP-RSK-003 · RSP-ADR-001, 003. [Data model](../architecture/data-model.md) · [Configuration schema](../../schemas/config-0.1.schema.json) · [Architecture](../architecture/architecture.md)
- **Issue and rationale:** The authored `sources[].path` can select a sibling checkout. Confining artifacts to that checkout is insufficient if an untrusted repository can choose the checkout itself. The current case covers one escaping file symlink. Directory indirection, Windows path forms, nested repositories, large inputs and non-regular files lack an explicit policy. Raw Git or parser diagnostics can expose host paths or contents. Later renderers and evidence readers introduce additional trust boundaries.
- **Proposed resolution:** For M1, authorize one local root through the invocation and restrict configuration to that root, with any additional checkout authorized explicitly in M5. Define safe path forms, root ownership, link and junction handling and resource limits before reads. Prefer a simple initial policy of regular files without symlink traversal. Specify noninteractive local Git inspection with no network, hook execution, or repository-supplied commands. Add tests for source redirection, directory links when supported, unsafe path forms and bounded reads. Keep repository text inert in JSON and place HTML sanitization, safe link schemes, evidence URI handling and API/agent trust on their respective later gates.
- **Human approval:** Yes, before M1. This sets the supported local workflow and security boundary.

### BR-004 · Major · Parser rules are more specific than the acceptance oracles

- **Affected:** RSP-REQ-003–005, 008 · RSP-TST-003, 004, 009, 011, 012 · RSP-ADR-001. [Data model](../architecture/data-model.md) · [Architecture](../architecture/architecture.md) · [Acceptance cases](../../tests/acceptance/m1.yaml)
- **Issue and rationale:** Safe loading alone does not enforce duplicate-key rejection, string-only keys, JSON-compatible scalar rules or resource limits. The draft asks authors to quote ambiguous scalars, which leaves loader-dependent interpretation. Markdown front matter has source-specific rules the normalized schema cannot check. The tests omit invalid UTF-8, invalid or missing front matter, multiple records in Markdown, an authored Markdown `body`, and aliases or excessive nesting.
- **Proposed resolution:** Define a small scalar and encoding profile, line-ending and front-matter rules, and whether aliases are supported. Reject custom tags, merge keys, duplicate keys, multiple documents and non-finite numbers. For M1, consider rejecting aliases and limiting bytes, depth and diagnostic count. Add focused parser fixtures and require stable problem codes, including for errors raised before schema validation.
- **Human approval:** Yes, for the input compatibility rules. Implementation can choose the maintained parser.

### BR-005 · Major · Git provenance and deterministic output need a shared input definition

- **Affected:** RSP-REQ-011, 012, 030, 039 · RSP-TST-008–010 · RSP-RSK-004. [Data model](../architecture/data-model.md) · [Verification strategy](../verification/strategy.md)
- **Issue and rationale:** HEAD plus a dirty flag describes checkout state but cannot recover dirty content. In M5 or M8 the config can live outside the artifact revisions it selects. Clean working trees can have different checked-out bytes due to platform line endings or filters. RSP-TST-010 proves only repeated successful runs across two checkout paths, leaving error ordering, ties, Unicode, Markdown newlines and workspace side effects untested. File siblings, ignored artifacts, unborn HEADs and Git-root mismatches can undermine source identity if their behavior varies.
- **Proposed resolution:** Guarantee M1 byte equality for identical normalized inputs, options, tool version and Git state. Read workspace inputs using defined encoding and newline rules, document what Git state counts, and report a deterministic failure for a missing or unresolved HEAD if it is unsupported. Define canonical output and diagnostic tie-breaks using logical paths, normalized messages and stable keys. Test equivalent failures, dirty metadata and platform-sensitive text. Keep dirty runs identifiable as development work, and require versioned configuration and inputs for reproducible releases.
- **Human approval:** Yes, for the reproducibility guarantee and unsupported Git states.

### BR-006 · Major · Relationship precedence and semantics need one authoritative table

- **Affected:** RSP-REQ-006, 007, 010, 015, 024, 029 · RSP-TST-005–007 · RSP-ADR-002 · RSP-IFC-001. [Relationship rules](../architecture/traceability.md) · [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Architecture artifacts](../architecture/components.yaml)
- **Issue and rationale:** Edge shape is structural and endpoint checks are semantic, a sensible division. The rules omit precedence when the target is missing or ambiguous and the author uses an invalid source type, plus what to emit for links to structurally invalid records. Identical edges fail schema uniqueness while self-links are a semantic error. `derives_from` combines refinement and decomposition, and multiple `allocated_to` edges do not distinguish shared responsibility from independent obligations. `connects` is generic participation. It cannot express producer/consumer roles for system interfaces.
- **Proposed resolution:** Version the allowed source/target table with the artifact contract and define deterministic precedence for unknown type, invalid source, missing/ambiguous target and invalid target. Publish representative examples and test all supported pairs, self-links and duplicate edges. Preserve edge direction and ID-only targets. Define decomposition and allocation semantics before deriving hierarchy or ownership views. Keep protocol direction in narrative unless a real query needs structured roles.
- **Human approval:** Yes, for edge semantics and diagnostic precedence.

### BR-007 · Major · Stable IDs need exact matching and an ownership rule

- **Affected:** RSP-REQ-006, 028–030 · RSP-TST-005 · RSP-RSK-001 · RSP-ADR-002. [Conventions](../architecture/conventions.md) · [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Configuration schema](../../schemas/config-0.1.schema.json)
- **Issue and rationale:** Per-source namespace lists define admission without saying who allocates IDs when multiple repositories declare the same namespace. Current duplicate detection cannot prevent reuse of an ID removed in prior history. The supplied validator accepts `RSP-REQ-001` followed by a newline because the patterns use end anchors that can match before a final line break. The numeric suffix policy also leaves `001` and `0001` potentially distinct for the same intended sequence number.
- **Proposed resolution:** Specify exact text matching and a canonical numeric spelling before freezing 0.1. Test namespace mismatches and invalid identifiers. For M5, assign one allocating authority per namespace or an explicit delegation scheme, keep global collision checks, and document how an artifact can move while retaining its ID. Establish retained tombstones or an equivalent reviewed reservation process instead of implying a local scan enforces historical non-reuse.
- **Human approval:** Yes, for ID grammar before M1 and authority policy before M5.

### BR-008 · Major · Lifecycle is a label, while approval and retirement are processes

- **Affected:** RSP-UC-002, 005 · RSP-REQ-013, 024, 025, 035, 038 · RSP-ADR-004. [Conventions](../architecture/conventions.md) · [Verification strategy](../verification/strategy.md) · [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Agent rules](../../AGENTS.md)
- **Issue and rationale:** Git review plus an authored status is workable, but allowed transitions, who approves a revision, and how an edit affects prior approval remain open. The common tombstone guidance does not fit every artifact type. An obsolete test case with only common fields fails schema validation, and keeping a required `verifies` edge may be confusing for retired definitions. Successors are prose, so automated navigation cannot distinguish a replacement from a mention. The baseline correctly separates implementation progress, coverage and execution outcomes. The rule that only approved cases count toward coverage can hide useful planned links unless the report distinguishes the two.
- **Proposed resolution:** Agree on Git-based approval authority, when a changed requirement returns to review, and how IDs and links survive obsolescence. For the first format, preserve the full obsolete record, use reason/successor prose, and define the handling of active links. Keep planned links browsable and publish the approved-case coverage metric separately. Add structured successor links or a general tombstone variant only after a concrete need.
- **Human approval:** Yes. A change to approval or eligibility semantics affects engineering decisions.

### BR-009 · Major · Automated source references require a second authoritative record today

- **Affected:** RSP-ACT-003, 004, 007 · RSP-UC-005, 008, 011 · RSP-REQ-024, 026, 033 · RSP-ADR-004. [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Verification strategy](../verification/strategy.md)
- **Issue and rationale:** A test case can link to requirements and carry a source-code reference in prose. There is no structured executable identity or locator, and no way to collect an annotation directly from test source. A result adapter can map a runner's test name to a test case under RSP-REQ-033, but that does not make the source annotation authoritative. Repeating test expectations and requirement IDs in both code and YAML creates drift.
- **Proposed resolution:** Before M4 or M7, choose either a concise machine-readable test locator keyed by stable test-case ID or one supported runner-specific annotation adapter that emits normal test artifacts and edges. Pick one authoritative place for each verification link. Reuse the runner's discovery or report mechanism without importing or executing a project's tests during validation. Keep multi-language source scanning and automatic mapping heuristics out of M1.
- **Human approval:** Yes, before a test traceability or result-import format is promised.

### BR-010 · Major · Evidence records identify runs but cannot fully establish applicability

- **Affected:** RSP-REQ-027, 032–036, 038 · RSP-RSK-002 · RSP-ADR-004 · APFW-TST-001, APFW-EXE-001. [Verification strategy](../verification/strategy.md) · [Data model](../architecture/data-model.md) · [Firmware example](../../examples/apiscale/firmware/artifacts/firmware.yaml)
- **Issue and rationale:** Multiple executions can refer to the same test and carry different commits and outcomes. A test-definition commit and tested software do not identify the requirement set or reviewed requirement revision. A requirement in a separate repository can change while both recorded revisions remain constant. Comparing an entire test repository commit also makes unrelated changes potentially stale every result. The schema provides one optional hardware object but cannot express a required setup, calibration or an evidence matrix without prose. The evidence URI says where to look without defining immutable evidence, source-specific URI semantics or who attested it. The status table needs precedence for mixtures of failure, skipped/error, missing and contradictory outcomes.
- **Proposed resolution:** Before M7, agree on the minimum recorded context for target baseline, test definition and required hardware or variants, and whether evidence reuse uses exact commits or reviewed content equivalence. Record which baseline or requirement set was assessed. Define eligibility, recency, ties, aggregation precedence and evidence retention; scope manual attestation to a demonstrated use case. Keep a single execution-to-case direction and retain separate coverage indicators. Clarify the relative `file:` convention and prohibit implicit evidence retrieval.
- **Human approval:** Yes, before deriving verification status.

### BR-011 · Major · A release pins checkout revisions without closing the build inputs

- **Affected:** RSP-UC-010 · RSP-REQ-020, 030, 039, 040 · RSP-REL-001 · RSP-ADR-003. [Development baseline](../../releases/baselines.yaml) · [Data model](../architecture/data-model.md) · [Artifact schema](../../schemas/artifacts-0.1.schema.json)
- **Issue and rationale:** The release record can list exact source commits and a product version. Source keys resolve only through an external configuration. The identities and revisions of the configuration and manifest, included files, output/tool version, and how the builder obtains exact checkouts are absent from the model. In a single repository, the manifest can pin a prior commit of its own repository, but it may be unavailable from the input checkout without a separate plan. A clean checkout is an incomplete guarantee if discovery accepts ignored files that can differ between machines.
- **Proposed resolution:** Before M8, define a release build as a checked-in manifest and identified configuration plus clean, tracked inputs from exact source revisions. Record manifest and configuration provenance separately from the input commit set. State whether users supply pinned checkouts or the tool stages them, and produce a publication manifest naming the tool and output contract. Test a single-source self-pin, a wrong commit, an omitted or duplicated key, and a dirty or invisible untracked input.
- **Human approval:** Yes, before promising reproducible releases.

### BR-012 · Major · Actors are reachable, but key workflows have no verifiable outcome

- **Affected:** RSP-ACT-001–007 · RSP-UC-001–011 · RSP-REQ-001, 013, 023, 024, 033, 039. [Actors](../actors/actors.yaml) · [Use cases](../use-cases/use-cases.yaml) · [Vision](../vision/vision.md)
- **Issue and rationale:** All seven actors participate and all eleven use cases have incoming requirement links. Local validation and automated consumption are useful distinct goals, but UC-001 covers successful invocation with no error recovery narrative, UC-002 blends authoring and approval, and UC-007 combines a CI gate and deployment. The model omits the repository maintainer's first-run onboarding and does not assign approval or namespace stewardship. Source-annotated tests and revised requirements are only indirect in UC-005 and UC-009. Adding a person for every role would add little value if the same team performs them.
- **Proposed resolution:** Clarify primary actors, trigger, success outcome and relevant failure or recovery for M1 use cases. Assign onboarding to a named maintainer role or an existing developer role, and assign approval to a named reviewer responsibility. Make gates and publication boundaries explicit. Add or refine later use cases for source traceability, change review and release reproducibility after validating need. Existing `involves` and `addresses` directions are sufficient for this refinement.
- **Human approval:** Yes, for role responsibilities and catalogue changes.

### BR-013 · Major · Acceptance links overstate coverage

- **Affected:** RSP-REQ-001–012 · RSP-TST-001–012. [Requirement catalogue](../requirements/requirements.yaml) · [Acceptance cases](../../tests/acceptance/m1.yaml) · [Verification strategy](../verification/strategy.md)
- **Issue and rationale:** Twelve cases provide a useful spine, but several edges point to requirements asserted only in part. TST-009 lacks a provenance assertion for REQ-011, TST-011 probes configuration version rather than artifact schema dispatch for REQ-005, and TST-010 proves equivalence for one successful fixture without checking the JSON fields in REQ-008. TST-011 also leaves the symlink exit code implicit. No installed-package fixture proves full operational handling of the parser and discovery corner cases.
- **Proposed resolution:** Update the assertions and links using the M1 matrix below. Add focused negative cases and a stable success/failure JSON fixture. Exercise a case-sensitive and portable include match, overlap, no-match, bad source count, unavailable Git/HEAD, invalid Unicode or YAML, mixed edge failures and deterministic error ordering. Run from an installed wheel on explicitly supported environments. Keep shape and parser coverage mostly in focused tests and process-level cases for public behavior.
- **Human approval:** Yes, for changing the acceptance baseline or supported environments.

### BR-014 · Major · Schema, format validation and compatibility need different guarantees

- **Affected:** RSP-REQ-005, 008, 013, 032 · RSP-TST-004 · RSP-ADR-001. [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Configuration schema](../../schemas/config-0.1.schema.json) · [Architecture](../architecture/architecture.md) · [Conventions](../architecture/conventions.md)
- **Issue and rationale:** Configuration allows multiple sources structurally, while M1 limits them semantically. Unknown relationship types are likewise structurally valid with a conforming spelling. These are reasonable layers when documented. A local probe showed that the installed format checker lacks `date-time` and `uri`. It accepted an execution timestamp of `yesterday` with that configuration. The draft requires a format version but gives no explicit compatibility matrix or rules for mixing format versions across a collection. Closed object shapes mean even an added field can break older readers. Markdown source constraints cannot be guaranteed by the normalized schema alone.
- **Proposed resolution:** Document parse, schema, semantic and milestone-policy checks with one owner each. If M1 structurally accepts executions, explicitly supply and test the required format checkers. Bundle local schemas and disable remote schema resolution. Support exact versions explicitly, reject unknown ones predictably, and settle when 0.1 becomes a supported input contract. Treat report format and product version independently; defer migration tooling until a second supported version exists.
- **Human approval:** Yes, for supported-version and compatibility policy.

### BR-015 · Minor · Basic authoring requires metadata with limited M1 value

- **Affected:** RSP-REQ-004, 005, 024 · RSP-ADR-001, 004. [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Data model](../architecture/data-model.md) · [Minimal example](../../examples/minimal/)
- **Issue and rationale:** Markdown records require a singleton list nested inside front matter. Every record needs both a title and description even when the body supplies the whole summary. All automated cases need procedural steps and expectations in YAML even when code is authoritative. Global `status` and ADR `disposition` can appear redundant unless each has a distinct lifecycle purpose. The type code in the ID duplicates type metadata and creates a consistency check, but retaining it supports readable references.
- **Proposed resolution:** Demonstrate value for each mandatory field with a real authoring example. Consider optional descriptive prose where a type can be understood from its title or body, and reserve explicit steps for manual cases once automation has a locator. Keep deliberate type-code redundancy and allow the versioned envelope to stay uniform for M1 unless authoring feedback justifies a format change.
- **Human approval:** Yes, for changes to required fields or source shape.

### BR-016 · Suggestion · Defer architectural separation until independent behavior exists

- **Affected:** RSP-CMP-001–006 · RSP-REQ-002, 005, 010, 016, 022, 026, 033, 037–040 · RSP-RSK-005 · RSP-ADR-001–004. [Architecture](../architecture/architecture.md) · [Roadmap](../planning/roadmap.md)
- **Issue and rationale:** The pipeline supports incremental development. Turning every documented component into a plugin or service would introduce interfaces before the core data contracts settle. Python is justified as the distribution choice, and using JSON Schema is defensible for interchange. Mandating a particular graph representation, framework, Git host or duplicate model layer would not improve M1 acceptance.
- **Proposed resolution:** Use a single package with thin command orchestration, parse/validation functions, stable ID maps and one serializer. Reuse Git for revision/status, an established strict-capable YAML loader, a Draft 2020-12 validator, standard CLI and packaging tooling, and the standard JSON library. Defer graph libraries, template stacks, release engines, plugins, impact views and custom migration tooling. Evaluate libraries against behavior, licenses and portability when each capability is needed.
- **Human approval:** No for compatible implementation choices. Changes to agreed interfaces or milestone scope need approval under BR-001 or BR-002.

### BR-017 · Major · Project-specific types and relationships have no supported path

- **Affected:** RSP-REQ-005, 007, 028 · RSP-ADR-001, 002. [Artifact schema](../../schemas/artifacts-0.1.schema.json) · [Configuration schema](../../schemas/config-0.1.schema.json) · [Relationship rules](../architecture/traceability.md)
- **Issue and rationale:** Closed artifact variants and the built-in edge table are appropriate for M1. A custom type fails structural validation, while a well-spelled custom edge can pass structural validation and then fail semantic validation. Neither the scope nor roadmap states whether projects may extend those vocabularies. Using a generic risk and tags approximates some use cases without providing typed custom fields or edges.
- **Proposed resolution:** Explicitly document extension as unsupported in the first public contract. Revisit only with a real case needing custom fields or queries. If accepted later, use a small versioned declarative extension profile and define merging, ownership, validation and cross-repository compatibility. Keep executable plugins and remote schemas out of the loading path.
- **Human approval:** Yes, for any commitment to extensibility. It need not delay M1 once the boundary is explicit.

### BR-018 · Minor · Later requirements mix obligations, demonstrations and duplicate capabilities

- **Affected:** RSP-REQ-013, 015, 021–023, 026, 031, 037, 040 · RSP-UC-004, 006, 007, 010. [Requirements](../requirements/requirements.yaml) · [Roadmap](../planning/roadmap.md)
- **Issue and rationale:** REQ-015 joins endpoint rules and cycle detection, REQ-026 joins two independent matrices, REQ-023 joins noninteractive compatibility and GitHub-specific documentation, and REQ-040 joins generation and navigation. REQ-031 largely demonstrates REQ-028–030 in ApiScale. REQ-022 and REQ-037 both ask for graph traversal without a clean distinction between browsing and impact analysis. M3 issue display also needs an explicit policy on publishing when M1 provides a graph only for error-free validation.
- **Proposed resolution:** Keep product requirements observable and separate independent acceptance outcomes when they can ship independently. Treat ApiScale as the acceptance demonstration of provider-neutral multi-source support. Document GitHub as a deployment recipe after generic static output exists. Define what analysis adds beyond adjacent navigation, and decide whether an invalid collection gives a standalone report or a portal view before M3. Retain the current staged prioritization of verification and released-baseline features.
- **Human approval:** Yes, before revising later requirements or milestones.

## Usage scenarios against format 0.1

The snippets use the current draft. A fragment labeled as a replacement or edit applies to the named existing record. Synthetic IDs, revisions and outcomes are illustrative.

### 1. Small project with requirements and tests in one repository · Representable

Add this YAML artifact within an included directory of the [minimal project](../../examples/minimal/). The existing Markdown requirement supplies the target. An installed package can ultimately discover both files from one checkout. One edge records the planned check. Approval and execution evidence remain separate.

```yaml
schema_version: "0.1"
artifacts:
  - id: DEMO-TST-001
    type: test_case
    title: Check the health response
    status: draft
    description: Exercise the health endpoint of an operational service.
    method: automated
    level: integration
    steps: [Send a valid HTTP health request.]
    expected: [The service returns HTTP 200.]
    relationships:
      - {type: verifies, target: DEMO-REQ-001}
```

### 2. System requirement allocated to components in multiple repositories · Representable with a convention

In the [ApiScale system record](../../examples/apiscale/system/artifacts/weighing.yaml), a possible replacement for `APS-REQ-001.relationships` is:

```yaml
relationships:
  - {type: addresses, target: APS-UC-001}
  - {type: allocated_to, target: APS-IFC-001}
  - {type: allocated_to, target: APSV-CMP-001}
  - {type: allocated_to, target: APFW-CMP-001}
```

The [configuration](../../examples/apiscale/reqspindle.yaml) maps APSV and APFW to independent source checkouts. Allocation targets are components or interfaces. The owning repository can be derived from provenance. When the firmware and server have different concrete obligations, use the existing child requirements with `derives_from` and allocate the children individually, avoiding duplicate parent allocations that carry no additional meaning. Direct repository accountability and primary versus contributing allocations have no dedicated representation. See [BR-006](#br-006--major--relationship-precedence-and-semantics-need-one-authoritative-table) and [BR-007](#br-007--major--stable-ids-need-exact-matching-and-an-ownership-rule).

### 3. Requirement references in automated test source · Inadequate for authoritative source references

A test author could write:

```python
def test_health(client):  # DEMO-TST-001 verifies DEMO-REQ-001
    assert client.get("/health").status_code == 200
```

The current structured format can express the mapping only by also authoring the test case in scenario 1, for example editing its fields as follows:

```yaml
description: The executable check is tests/test_health.py::test_health.
relationships:
  - {type: verifies, target: DEMO-REQ-001}
```

The description carries a human-readable locator. A change to the source annotation can leave the YAML edge stale, and the schema cannot resolve or validate the locator. See [BR-009](#br-009--major--automated-source-references-require-a-second-authoritative-record-today).

### 4. Manual hardware verification procedure · Representable for a simple bench

The [firmware example](../../examples/apiscale/firmware/artifacts/firmware.yaml) ties `APFW-TST-001` to `APFW-REQ-001`. Its procedure fields are:

```yaml
method: manual
level: production
steps:
  - Apply a calibrated 100 g reference mass to the device.
  - Observe the first stable measurement on the bench interface.
expected:
  - The published measurement uses grams and lies between 99 g and 101 g inclusive.
relationships:
  - {type: verifies, target: APFW-REQ-001}
```

An execution can identify a bench and load cell using `configuration.hardware`. Include preconditions, instrument setup or calibration instructions in the test's prose for a basic procedure. A machine-checkable hardware matrix or calibration requirement remains an evidence-policy decision.

### 5. Multiple executions against different product versions · Records fit, version association is partial

This bundle can sit in the firmware source alongside `APFW-TST-001`. The two observed outcomes have separate IDs, the same test definition, and different tested revisions.

```yaml
schema_version: "0.1"
artifacts:
  - id: APFW-EXE-002
    type: test_execution
    title: Bench run for candidate A
    status: draft
    description: Illustrative run on candidate A.
    outcome: fail
    executed_at: "2026-01-02T10:00:00Z"
    test_definition_commit: "0123456789abcdef0123456789abcdef01234567"
    configuration:
      software: [{key: firmware, commit: "1111111111111111111111111111111111111111"}]
      hardware: {identity: Bench A, revision: "2"}
    evidence: https://example.invalid/evidence/candidate-a
    relationships: [{type: executes, target: APFW-TST-001}]
  - id: APFW-EXE-003
    type: test_execution
    title: Bench run for candidate B
    status: draft
    description: Illustrative run on candidate B.
    outcome: pass
    executed_at: "2026-01-03T10:00:00Z"
    test_definition_commit: "0123456789abcdef0123456789abcdef01234567"
    configuration:
      software: [{key: firmware, commit: "2222222222222222222222222222222222222222"}]
      hardware: {identity: Bench A, revision: "2"}
    evidence: https://example.invalid/evidence/candidate-b
    relationships: [{type: executes, target: APFW-TST-001}]
```

A product version can be inferred when a complete recorded configuration uniquely matches an external release definition. The current record cannot explicitly reference a release, and builds that reuse commits or depend on a configuration variant can be ambiguous. See [BR-010](#br-010--major--evidence-records-identify-runs-but-cannot-fully-establish-applicability).

### 6. Requirement changes after tests are defined · Editing fits, review state is inadequate

For a reviewable tightening of the same publication obligation, edit `APFW-REQ-001`:

```yaml
status: in_review
description: The firmware shall publish each valid calibrated mass measurement in grams within 100 ms of calibration.
```

`APFW-TST-001` still targets `APFW-REQ-001`, but its current assertions only check grams and mass tolerance. Git shows that the requirement changed. There is no authored reviewed revision or disposition for the edge and no explicit evidence applicability to the updated requirement. The test should be reassessed before it can establish coverage of the tightened behavior. See [BR-008](#br-008--major--lifecycle-is-a-label-while-approval-and-retirement-are-processes) and [BR-010](#br-010--major--evidence-records-identify-runs-but-cannot-fully-establish-applicability).

### 7. Requirement removal or obsolescence · Retention fits, hard deletion loses traceability

Retain `DEMO-REQ-001` in its existing Markdown front matter and update its fields, assuming `DEMO-REQ-002` has been assigned and published:

```yaml
status: obsolete
description: Retired with the original health endpoint. DEMO-REQ-002 specifies the replacement.
```

An old test still resolves the obsolete ID and preserves historical intent. Hard deletion makes its target missing in the current collection and leaves ID reuse undetectable by a local validation run. The reason and successor are human-readable. Automated successor navigation and obsolete-target policy remain unresolved.

### 8. Publish a released engineering baseline · Source pins fit, publication inputs are incomplete

A future single-source release could add this record alongside the development baseline:

```yaml
schema_version: "0.1"
artifacts:
  - id: RSP-REL-002
    type: release
    title: ReqSpindle 1.0.0
    status: draft
    description: Illustrative release definition for a pinned source revision.
    kind: released
    product_version: "1.0.0"
    sources:
      - key: reqspindle
        revision_policy: pinned
        commit: "0123456789abcdef0123456789abcdef01234567"
```

The source key resolves through `reqspindle.yaml`. The release manifest can live at a later revision than the input it pins. The record cannot identify the exact config and tool inputs, or request a location for published output. See [BR-011](#br-011--major--a-release-pins-checkout-revisions-without-closing-the-build-inputs).

### 9. Project-specific types and relationships · Inadequate by design of the current draft

A project can already describe a hazard as a risk with a tag:

```yaml
schema_version: "0.1"
artifacts:
  - id: APS-RSK-004
    type: risk
    title: Stale mass is displayed
    status: draft
    description: An old reading can be mistaken for the current load.
    severity: high
    tags: [hazard]
```

An `APS-HAZ-001` with `type: hazard` and custom safety fields has no valid artifact variant. A custom `controls` edge on `APS-REQ-001` targeting `APS-RSK-004` passes the generic edge shape when correctly spelled but has no entry in the relationship table. The current alternative is an existing `mitigates` edge if its meaning suffices. See [BR-017](#br-017--major--project-specific-types-and-relationships-have-no-supported-path).

### 10. ReqSpindle manages its own development · Representable with staged semantics

The [root config](../../reqspindle.yaml) selects source `reqspindle` at `.` with namespace `RSP`. One ordinary record already uses the following linkage:

```yaml
# On RSP-TST-007, in tests/acceptance/m1.yaml.
relationships:
  - {type: verifies, target: RSP-REQ-010}
```

`RSP-REQ-010` also links to the architecture component and its use cases. Four Markdown ADRs and the development baseline can use the same file and edge conventions. No special-case behavior is needed. Full policy checks are an M2 goal. The acceptance case is a draft definition, with no associated execution in the self-hosted catalogue.

## Requirement coverage and M1 readiness

The ReqSpindle catalogue contains 40 requirements and 12 draft acceptance cases. All 12 M1 requirements have at least one authored `verifies` link, with 29 links total. The 28 later requirements have no test case links in the current self-hosted catalogue. All 40 requirements address a use case and are allocated to a component or interface. The seven actors and eleven use cases have no unreferenced entries. These counts establish connectivity. Under the draft policy, the catalogue currently has no approved requirements or eligible approved test cases, and none of the acceptance procedures has executed.

| M1 requirement | Linked tests | Verifiability and adequacy of the current cases |
| --- | --- | --- |
| 001 · Local CLI | 001, 002 | Verifiable through the installed command. The cases establish local success and alternate working directory. Define required flags, usage handling, stdout and stderr together with 008–009. |
| 002 · Installable package | 001 | Verifiable once minimum Python, Git and supported OS runners are selected. Require a wheel installed in a fresh environment and validate from outside the source tree to prove the entry point and packaged schemas are present. |
| 003 · Versioned config and selection | 002, 011 | Verifiable after discovery rules are settled. Existing cases prove exclusion and some invalid config behavior. Add overlapping patterns, a partly unmatched pattern versus no files, version/count checks, portable case matching and the approved source-root policy. |
| 004 · YAML and Markdown normalization | 003, 012 | Verifiable with field-level normalized fixtures. The current cases show that two inputs load and a duplicate key fails. Compare equivalent YAML and Markdown values and exercise framing, body collisions, encoding and line endings. |
| 005 · Schema validation and dispatch | 004, 011, 012 | Verifiable for a declared version and invalid fields. TST-004 targets both behaviors. TST-011 tests configuration versions and TST-012 tests pre-schema parsing. Add representative type constraints and unsupported-version precedence. Narrow the test links or add explicit schema assertions. |
| 006 · Duplicate IDs | 005 | Verifiable. The repeated file is a useful case for all-location reporting. Add duplication within one bundle, distinguish it from overlapping globs, and assert the chosen diagnostic multiplicity and missing/ambiguous target behavior. |
| 007 · Relationship validation | 006 | Verifiable after precedence and scope are fixed. The three basic categories are exercised. Add endpoint coverage for each supported pair, self-links and a target with ambiguous identity or invalid metadata. |
| 008 · Versioned JSON diagnostics | 004, 005, 006, 009, 010, 012 | Partly specified. Existing tests assert parseability and selected codes or fields. They cannot establish full conformance until types, presence rules and exact error shapes exist. Validate all three report outcomes against the public contract and assert diagnostic severity and locations. |
| 009 · Exit statuses | 004, 005, 006, 009, 011, 012 | The core 0/1/2 split is verifiable and covered. Assert usage errors, invalid Git/HEAD, the selected unsafe-file status and warning-only behavior if warnings are in scope. |
| 010 · Reverse relationships | 007 | Verifiable and covered for one edge. Add fan-in and an isolated artifact to prove direction, lack of duplicate edges, and the empty-adjacency convention. |
| 011 · Provenance | 008, 009, 010 | Verifiable after Git state and path rules are fixed. TST-008 checks clean and modified content. TST-009 does not check provenance, and TST-010 verifies only part of it. Add exact path and commit assertions and cases for untracked content, detached HEAD and unsupported Git states as applicable. |
| 012 · Deterministic output | 010 | Verifiable within a defined equivalence class. The happy-path check is useful. Compare error output across two roots and vary traversal order; assert actual bytes, including newline and encoding, under the selected portability policy. |

The initial negative cases cover malformed YAML, duplicate keys and IDs, unsupported versions, missing metadata, the basic relationship errors, missing config, a traversal include and one escaping symlink case. Priority gaps for the first implementation are source authorization, full parser failure modes, combined relationship faults and failure-output determinism. The milestones can be independent once M1 explicitly defines how it treats later artifacts encountered in a local collection. See [BR-001](#br-001--blocker--m1s-supported-records-and-rules-are-ambiguous) through [BR-006](#br-006--major--relationship-precedence-and-semantics-need-one-authoritative-table), and [BR-013](#br-013--major--acceptance-links-overstate-coverage).

## Proposed minimal M1 scope

- Ship one locally installable wheel and one public validation command. Use the existing command spelling as a starting proposal. Exercise it from outside the checkout on the agreed Python and operating system targets.
- Use one explicitly selected Git root, one configuration version and the existing YAML and Markdown forms. Declare exactly which artifact kinds are structurally accepted. Validate metadata, stable IDs and local typed edges, and compute incoming edges. Make the minimal example usable and use a representative slice of the self-hosted baseline to expose schema coverage.
- Emit one deterministic JSON document with diagnostics, logical provenance and, when valid, an embedded normalized graph. Deliver exact examples for success and both failure categories. Test the public process contract with installed-package fixtures.
- Stage M2 and later work behind explicit milestones. Configurable policy severity, decomposition cycle rules, full self-hosting gates, portal generation, coverage assessment, external source collection, source annotation adapters, result imports, project extensions and release processing can wait. A multi-source config can be rejected with a documented unsupported result without implementing source assembly.

## Open decisions and review order

| Priority | Decision for explicit human review | Related findings |
| --- | --- | --- |
| P0 · Before M1 | Freeze the supported input kinds, relation rules and structural versus semantic boundary. Choose whether 0.1 is experimental at first release and how unsupported versions behave. | BR-001, 006, 014 |
| P0 · Before M1 | Freeze the command, exit and stream behavior, versioned JSON shape, diagnostic codes and graph presence. Agree on deterministic input equivalence, Git states and canonical output. | BR-002, 005 |
| P0 · Before M1 | Approve the local source trust boundary, accepted file types and path forms, encoding, YAML profile and resource limits. Encode them in acceptance criteria. | BR-003, 004 |
| P1 · Before M1 acceptance | Choose the Python and OS support matrix, exact identifier grammar and approval authority. Review the corrected test assertions and trace links before treating the baseline as agreed. | BR-007, 008, 012, 013 |
| P1 · Before public distribution | Choose the license and publication terms and confirm whether stable schema compatibility begins at that release. | BR-014, [open questions](../planning/open-questions.md) |
| P2 · Before M3–M5 | Resolve safe and accessible portal publishing, authoring metadata, test-source mapping, namespace authority, configurable severity and the extension boundary. Confirm the role of GitHub-specific deployment guidance. | BR-003, 007, 009, 015, 017, 018 |
| P2 · Before M6–M8 | Confirm actual ApiScale access, the first result adapter, evidence applicability and retention, review disposition storage, and reproducible release assembly. | BR-010, 011, [open questions](../planning/open-questions.md) |

Use the P0 decisions and the revised acceptance oracles as the M1 entry gate. The open catalogue, ADRs and schemas are available as review inputs. This report proposes changes for approval.
