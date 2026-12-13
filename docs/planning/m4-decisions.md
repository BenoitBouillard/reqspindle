# M4 functional decisions

Baseline: `df8e7c0957489c1a4383c32d1e053a1722b8028d`.

## Owner approval — 2026-12-13

Benoît Bouillard, project owner, explicitly accepted the initial functional scope and the requirement test coverage definition in the functional discussion: “Je suis d’accord avec tout cela. En particulier la définition de Requirement test coverage”.

The reviewed proposal was the initial M4 functional analysis against the baseline above, presented in the discussion rather than as a separate Git revision. This record captures the approval; no artifact lifecycle changes or implementation authorization are implied.

## Approved scope

- M4-A: manual and automated test definitions, authoring guidance and source-reference decision.
- M4-B: structural requirement test coverage and eligibility.
- M4-C: configurable coverage policies, independent of coverage facts.
- M4-D: requirement-to-test and requirement-to-allocation matrices.
- M4-E: integration into the existing static Engineering Portal and authoritative reports.
- M4-F: self-hosting coverage review and historical test transitions (RSP-TST-009, RSP-TST-013, RSP-TST-015), preserving unaffected obligations.

Applicable requirements: RSP-REQ-024–027. Review UC-005, UC-008, UC-018, UC-019 and ADR-004 as applicable. Execution import, applicability, evidence quality and verification assessment remain M7; multi-repository collection remains M5; suspect links remain M8. No implementation authorized.

## M4-D01 — Requirement test coverage (approved)

Requirement test coverage expresses the existence of eligible test definitions explicitly linked to a requirement. It does not establish the semantic completeness of the verification procedures, their implementation, their execution, their results, or the satisfaction of the requirement.

Coverage is structural. Semantic adequacy remains an engineering review and approval responsibility. Definition approval is distinct from execution evidence.

## M4-D02 — Test definition eligibility (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved the M4-D02 proposal (“J’approuve”) presented in the functional discussion against decision-register revision `7506a8fa339dfd8748faa1b13ebda26cb0df4dc8`.

A test case is eligible for requirement test coverage if and only if its lifecycle status is approved and it has a valid, explicit verifies relationship to the requirement. Eligibility is independent of test method, level, milestone, implementation, source references, execution evidence and policy configuration.

Only direct resolved relationships from test_case artifacts qualify. Draft, in_review and obsolete test definitions are ineligible. Policy configuration and waivers cannot change eligibility. Requirement assessment populations are a separate decision. This approval does not authorize implementation or artifact lifecycle changes.

## M4-D03 — Decomposed requirements (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved approach C (“Je valide ! Peut être qu’il faudra donner en exemple dans la documentation, le cycle en V ?”) in the functional discussion against decision-register revision `8ed43db168c33564c8ea6ecca57c2efab006393e`.

Requirement test coverage shall not be inherited through requirement decomposition relationships. ReqSpindle shall expose descendant requirement coverage as a separate informational indicator, counting each approved descendant requirement once. Descendant coverage shall not alter direct requirement coverage or missing coverage policy evaluation.

Traverse decomposition descendants at all levels using derives_from relationships in reverse direction; count unique approved descendant requirements and exclude the selected requirement itself. If there are no approved descendants, the indicator is not applicable. A test may explicitly verify requirements at multiple levels. No rigid correspondence between requirement and test levels is imposed.

Documentation follow-up: include an illustrative V-model example showing direct verification traceability at system, subsystem and detailed requirement levels, and why complete descendant coverage does not imply direct parent coverage. Present the V-model as an example, not a mandated development process. Other lifecycle approaches remain supported. The exact documentation placement and presentation remain to be determined.

This approval does not authorize implementation or artifact lifecycle changes.

## M4-D04 — Test definition structure and authoring (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved the M4-D04 proposal (“J’approuve”) presented in the functional discussion against decision-register revision `c8a8b1b01af8ec8c82de8f5b8f62403261fe93ff`.

A test case definition shall describe its verification objective, applicable preconditions, procedure and observable expected outcomes independently of its implementation and execution results.

A test case may verify multiple requirements and may be implemented by multiple executable tests. Each verifies relationship shall be justified by the verification criteria defined in the test case.

Semantic adequacy shall be assessed through engineering review and approval, not inferred from structural validation.

Retain the existing artifact structure for these authoring rules. The engineering guide shall explain clear objectives, applicable preconditions and configurations, implementable procedures, observable and unambiguous expected results, relevant nominal, boundary and error scenarios, justification of each verifies link, and independence from execution outcomes. Include manual and automated examples. These are engineering review criteria, not automatic semantic checks.

Retain stable IDs for editorial corrections, procedure refinements, framework changes and additional scenarios addressing the same verification obligation, with appropriate review. Fundamental changes in verification purpose require a new ID. Approve successors before or simultaneously with obsolescence, preserving historical records and unaffected obligations.

Automated source references remain M4-D05. This approval does not authorize implementation or artifact lifecycle changes.

## M4-D05 — Automated test source references (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved approach B (“Oui pour B”) presented in the functional discussion against decision-register revision `e9e3f7d8427f6de8d5ec44b3ec93d9d46d3f13be`.

Test case definitions may contain optional structured references to their executable implementations. Each reference shall identify a source-relative file path and may provide an opaque test selector.

ReqSpindle shall remain independent of programming languages and test frameworks. Implementation references shall not affect requirement test coverage or imply implementation completeness, execution or successful verification.

The test case artifact shall remain the authoritative source of its verification relationships.

Support multiple optional references. The proposed field name is implementation_refs, with required path and optional selector per reference; final schema naming, versioning and compatibility are subject to M4-D10. Paths are relative to the owning source repository root. Validate reference structure and syntactic path safety; display references in the portal and provide source navigation only when allowed by the existing provenance configuration. Do not inspect source code, execute tests, or require files or selectors to exist. Do not introduce source annotation adapters in M4. Mapping automated execution results remains an independent M7 decision.

This approval does not authorize implementation or artifact lifecycle changes.

## M4-D06 — Coverage policies, severities and waivers (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved the M4-D06 proposal, including contextual default activation (approach B), with the statement “Je suis d’accord” in the functional discussion against decision-register revision `c3d1b9bb0dae76ec96287a74d3e5eb62e3b977b2`.

ReqSpindle shall provide a configurable and waivable policy identifying approved requirements without eligible test cases.

The default policy severity shall be warning. Default activation shall require the presence of at least one non-obsolete test case in the project. Explicit configuration shall override contextual activation in accordance with the existing policy evaluation mechanism.

Policy configuration, activation, severity and waivers shall not alter requirement test coverage or coverage indicators.

Introduce one new completeness policy, REQUIREMENT_WITHOUT_TEST_COVERAGE, with one candidate per requirement and intrinsic applicability restricted to approved requirements. Draft, in_review and obsolete requirements remain outside its intrinsic domain, irrespective of configuration. An applicable, enabled policy passes if at least one eligible direct test exists; otherwise it violates or is waived according to the existing evaluation contract. Reuse existing severity configuration, exact artifact-level waivers with rationale, unused-waiver hygiene and evaluation precedence. Explicit severity configuration bypasses contextual activation, not intrinsic applicability. A disabled or contextually inactive policy does not disable coverage calculation. Neither descendant coverage nor waivers establish direct coverage. Existing policies remain applicable.

This approval does not authorize implementation or artifact lifecycle changes.

## M4-D07 — Coverage indicators and assessment populations (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved the M4-D07 proposal (“Oui”) in the functional discussion against decision-register revision `438bf627cda7baf6263185673881ee0a77871573`.

ReqSpindle shall calculate requirement test coverage using the population of approved requirements, counting each requirement once regardless of the number of eligible test cases or relationships.

ReqSpindle shall expose exact covered and uncovered requirement counts, coverage percentages, requirements outside the assessed population, and the distinction between absent test definitions and exclusively ineligible test definitions.

Coverage indicators shall support filtered populations and test method breakdowns without implying implementation or execution status.

Empty assessment populations shall be reported as not applicable. Unavailable or incomplete authoritative graphs shall not produce misleading coverage indicators. Policy settings and waivers shall not affect coverage calculations.

The coverage ratio is covered approved requirements divided by all approved requirements. Parent and descendant requirements are assessed individually. Non-approved requirements remain consultable with their relationships and are excluded from the denominator; expose their lifecycle counts. Distinguish no directly linked test cases from directly linked but exclusively ineligible test cases among uncovered approved requirements. Distinguish eligible manual-only, automated-only, and both-method coverage from uncovered requirements; this is planned coverage, not an automation implementation rate. The final specification must account for the complete supported method vocabulary.

Support filtered requirement populations by namespace, milestone, tags, directly allocated component or interface, and directly addressed use case. Count each selected requirement once; distinguish global and filtered indicators. Filters select requirements, not their eligible tests. A complete graph with no approved requirements yields not applicable, whereas a nonempty approved population without eligible tests yields zero percent. Invalid or incomplete authoritative graphs yield unavailable, not zero or not applicable. Retain the independent descendant indicator from M4-D03.

This approval does not authorize implementation or artifact lifecycle changes.

## M4-D08 — Traceability matrices and exports (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved the M4-D08 proposal (“Oui”) in the functional discussion against decision-register revision `9ae7be1bd18268d582a74f62796b8e102e8e0333`.

ReqSpindle shall generate requirement-to-test and requirement-to-allocation traceability matrices from explicit, valid typed relationships.

Matrices shall preserve requirements without relationships and expose linked artifacts independently of their lifecycle status, while distinguishing eligible test coverage from other traceability links.

The portal shall provide both a scalable list representation and a bounded cross-matrix representation, with filtering and artifact navigation.

Traceability matrices shall support deterministic CSV and JSON exports. Presentation filters shall not alter authoritative coverage or allocation facts.

The list is the default representation; the cross-matrix is bounded and intended for selected populations. Requirement-to-test data includes requirement ID, title and status, directly linked tests and their statuses and eligibility, direct coverage and descendant coverage. Requirement-to-allocation uses only explicit allocated_to edges to components and interfaces, without inherited allocations. Preserve unlinked requirements and links to non-eligible or obsolete artifacts. Reuse D07 requirement population filters and existing portal search, sorting and navigation; support artifact status, test method and level, coverage and allocation target filters. Hiding test columns or links must not change coverage facts.

CSV uses normalized relationship rows, retaining a row with an absent target for requirements without relationships. JSON and CSV exports identify their scope and distinguish complete from filtered exports. Exact export contracts, display limits and CLI interfaces remain to be specified. Prefer reusable internal matrix construction without user-defined matrix engines or additional matrix types in M4.

This approval does not authorize implementation or artifact lifecycle changes.

## M4-D09 — Engineering Portal integration (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved the M4-D09 proposal (“Oui”) in the functional discussion against decision-register revision `98da2f5f8fb6090bfd1a57d5b9d5af1c8a9acdc9`.

The Engineering Portal shall expose requirement test coverage through its existing dashboard, requirement catalogue, requirement detail pages and test case detail pages.

The portal shall provide a dedicated traceability section containing requirement-to-test and requirement-to-allocation matrices, including their associated filters and exports.

Coverage policy diagnostics and waivers shall be integrated into the existing project health and policy views.

All portal coverage information shall derive from authoritative ReqSpindle evaluation facts. Presentation, filtering and aggregation shall not introduce independent eligibility or policy evaluation semantics.

The portal shall clearly distinguish requirement test coverage from execution-based verification assessment.

Keep the dashboard concise, with global coverage and navigation to covered/uncovered requirements. Reuse the requirement catalogue, including configurable columns, sorting and filters for coverage, eligible test counts and reasons for missing coverage. Requirement details distinguish direct coverage, linked tests and their eligibility, descendant coverage and policy outcomes. Test case details expose procedures, expected outcomes, linked requirements and declared implementation references without claiming their existence or execution. The dedicated Traceability navigation section contains both approved matrices and the detailed D07 indicators. Reuse existing project health and policy views for diagnostics, severity configuration information and waivers.

Preserve M3/M3.1 static hosting, offline consultation, responsive layouts, light/dark themes, accessibility, navigation and provenance. Browser-side filtering, sorting and aggregation may operate on authoritative facts without recomputing eligibility or policies. Exports and indicators must remain consistent with those facts. The illustrative mockups are not normative visual designs. No standalone test-management module or general portal redesign is authorized.

This approval does not authorize implementation or artifact lifecycle changes.

## M4-D10 — CLI interfaces and format compatibility (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved M4-D10 including the artifact-ID selection extension (“Oui”) in the functional discussion against decision-register revision `7ee93b08bad6a3cceccef8015ce2d968df0ff0a9`.

ReqSpindle shall preserve existing CLI command syntax and supported input formats while introducing a dedicated traceability command supporting text, CSV and JSON output.

Traceability generation shall be independent of policy compliance when a complete, integrity-valid graph is available.

ReqSpindle shall support artifact schema versions 0.1 and 0.2 within the same project, without requiring migration of existing artifacts.

Machine-readable output contracts shall be independently versioned. New output contracts shall be documented, deterministic and explicitly validated.

Traceability operations shall preserve existing read-only, offline, security, provenance and resource-boundary guarantees.

Retain validate, rules, policies, build, init, next-id and docs command syntax; extend relevant outputs and guidance. The traceability command writes to stdout, with proposed --project, --matrix (requirement-to-test by default, or requirement-to-allocation), --format (text by default, csv or json) and scope filters. Exit 0 for successful consultation even when coverage is missing or policy compliance fails; exit 1 for invalid graph or rejected input; exit 2 for invocation or operational failure. Never represent interrupted generation or export as complete. Address spreadsheet formula injection in CSV exports.

Artifact schema 0.2 introduces optional implementation_refs on test_case only; retain 0.1 and allow mixed-version files. No mandatory migration or forward-compatibility promise for older tools. Preserve configuration versions 0.1, 0.2 and 0.3. Proposed output versions: validation report 0.3, traceability report 0.1, portal data 0.2; rules/policies and next-id reports remain 0.1 where compatible. Confirm exact output contracts and versions during detailed design. Do not maintain multiple historical validation report generators; consumers check output versions and may pin the tool version.

### Artifact-centred traceability extension

The traceability command shall support selecting a requirement population from a canonical artifact identifier, using predefined typed relationship paths appropriate to the selected artifact type.

The command shall optionally include descendant requirements. Each selected requirement shall be counted once.

The selected scope shall be explicitly identified in the generated report. Artifact-based selection shall not alter requirement test coverage semantics.

Proposed CLI options: --id, --include-descendants and --coverage. Default selection paths (relationship directions refer to authored edges):
- ACT: incoming involves to use cases, then incoming addresses to requirements.
- UC: incoming addresses.
- REQ: the selected requirement itself.
- CMP and IFC: incoming allocated_to.
- TST: outgoing verifies.
- RSK: incoming mitigates.
- ADR: outgoing documents to requirements only.

Include all directly selected requirements irrespective of status; use D07 for assessment population. Optional descendant expansion follows D03 decomposition semantics, deduplicating the selected population. No arbitrary graph traversal or impact analysis in M4. EXE and REL selection remain deferred to M7/M8 consideration. Provide a View traceability entry from supported artifact detail pages in the portal. Exact option names, path contracts, filter combinations, error cases and report schemas remain to be formalized in detailed specification/design.

This approval does not authorize implementation or artifact lifecycle changes.

## M4-D11 — Historical test transitions and self-hosting coverage (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved M4-D11 (“Oui”) in the functional discussion against decision-register revision `c1c845851c467bb071f66a0baabf6256215dd6c2`.

The ReqSpindle project shall review the historical test definitions deferred to M4 and preserve all applicable verification obligations during their transition.

Successor definitions shall be approved before or simultaneously with the obsolescence of historical definitions. Structural coverage continuity and semantic adequacy shall be reviewed independently.

All missing coverage affecting approved ReqSpindle requirements shall be resolved or explicitly dispositioned through human-approved waivers before M4 acceptance.

Historical definitions, identifiers, relationships and execution evidence shall be preserved.

Review RSP-TST-009, RSP-TST-013 and RSP-TST-015 against their documented applicability limits and the current approved contracts. Inventory individual obligations; classify retained, superseded and no-longer-applicable assertions with rationale; identify successor definitions and gaps; propose revisions or additional definitions as needed; obtain independent review and explicit human approval before lifecycle transitions. Compare before/after coverage by requirement identity, not merely aggregate percentages. Retain unaffected regression obligations and disclose outstanding execution limitations. The [owner platform amendment](../reviews/m4-windows-platform-scope-approval.md) withdraws the former direct native Windows validate obligation from current M4 acceptance. Do not equate definition approval with execution evidence. Do not reopen the completed TST-002/TST-203 transition without justification.

Adopt approach B: review and disposition every missing coverage item rather than require an unconditional 100% structural coverage rate. At M4 closure configure REQUIREMENT_WITHOUT_TEST_COVERAGE with severity error for the ReqSpindle project itself; this does not change the generic product default. Any remaining missing coverage requires an exact, justified, explicitly human-approved waiver; do not create artificial tests or links to improve the metric. Use coverage exports for before/after comparisons; no new baseline-comparison command in M4.

Add a test-replacement example to the engineering guide alongside the V-model example from M4-D03.

This approval establishes the process and acceptance criterion, not approval of any particular successor, waiver, obsolescence, configuration edit or implementation.

## M4-D12 — Final requirements and acceptance criteria (approved)

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved M4-D12 (“Oui”) in the functional discussion against decision-register revision `2776aabe3708a7e39a8e8e70575926a6861bff05`.

The M4 functional specification shall be derived from the approved M4 decisions and maintain explicit traceability between requirements, use cases, architecture and test definitions.

Functional acceptance criteria shall cover normal behavior, boundary conditions, failure cases, compatibility, security and the independence of coverage from execution evidence.

Specification approval, implementation authorization, implementation acceptance and release authorization shall remain distinct engineering gates.

Retain RSP-REQ-024–027 as high-level requirements and derive independently verifiable detailed obligations, with appropriate links to existing cross-cutting requirements, use cases and architectural components. Inventory existing IDs before assigning new ones; never reuse IDs. Prepare draft specification artifacts and acceptance definitions in English. Review UC-005, UC-008, UC-018, UC-019 and ADR-004 in accordance with the approved scope and lifecycle rules.

The preliminary acceptance families are: direct coverage; test eligibility and lifecycle; decomposition; test definition structure and compatibility; implementation references; policy activation and severity; waivers and coverage independence; counts and assessment populations; filtered populations and method breakdown; requirement-to-test matrix; requirement-to-allocation matrix; CSV/JSON exports; portal integration; artifact-ID selection; CLI and exit/error behavior; format compatibility and mixed versions; security, determinism and resource boundaries; independence from execution evidence; documentation and engineering examples. Group or subdivide these into appropriate test definitions based on independently verifiable obligations. Include synthetic fixtures for lifecycle transitions, multiple relationships, decomposition, allocation, waivers, ID selection and inert execution evidence.

Proposed documentation organization: docs/requirements/m4.yaml, docs/architecture/m4-traceability.md, tests/acceptance/m4.yaml, followed by docs/planning/m4-implementation-plan.md, versioned schemas and updated engineering/CLI guides. Exact file subdivision, acceptance case IDs and release version remain subject to later review.

The next step is draft functional specification authoring, followed by independent specification review, correction and explicit human baseline approval. Detailed design and implementation planning, independent plan review and explicit implementation authorization follow separately. Implementation verification includes applicable M1–M3.2 regressions, M4 acceptance tests, historical test transitions and self-hosting coverage closure per D11. Preserve the existing independent final review, human acceptance, integration and separate release/publication authorization gates. Document unresolved limitations and dispositions.

All twelve functional decisions are now owner-approved. This closes the functional decision discussion, not specification approval. No implementation, artifact status transitions, individual waivers or release are authorized by this decision.

## Decision register

| ID | Topic | Status |
| --- | --- | --- |
| M4-D02 | Test definition eligibility | Approved |
| M4-D03 | Decomposed requirements | Approved |
| M4-D04 | Test definition structure and authoring | Approved |
| M4-D05 | Automated test source references | Approved |
| M4-D06 | Policies, severities and waivers | Approved |
| M4-D07 | Indicators and calculation populations | Approved |
| M4-D08 | Traceability matrices and exports | Approved |
| M4-D09 | Portal integration | Approved |
| M4-D10 | CLI and format compatibility | Approved |
| M4-D11 | Historical test transitions | Approved |
| M4-D12 | Final requirements and acceptance criteria | Approved |

Detailed decisions require explicit human approval. Specification approval and implementation authorization remain separate gates.
