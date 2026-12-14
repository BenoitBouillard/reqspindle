# Deferred evolution — hierarchical systems engineering

## Status and scope decision

On 2026-12-14, during the M5 functional discussion, the project owner agreed to keep the current scope for now and record hierarchical systems engineering as a future evolution.

M5 remains focused on generic multi-repository collection with the existing engineering model (RSP-REQ-028–030). M6 remains the application of the generic workflow to ApiScale. A possible M5.1 milestone was discussed, but its number, priority, placement and detailed scope have not been approved. The evolution is also useful for single-repository projects and is not a prerequisite for M5 or M6.

This note captures design ideas, not normative requirements or approved architecture. It does not authorize implementation, schema changes, new relationship types, portal features, or lifecycle transitions. A later milestone requires explicit scope and specification approval.

## Motivation and example

Consider the ApiScale system use case in which a beekeeper consults the weight of a hive remotely. At the system boundary the beekeeper is an external actor and the scale, controller, server and web interface are internal components. Opening that black box reveals responsibilities and interfaces. Each component may in turn be studied as a black box with its own boundary, actors, use cases, requirements, architecture and verification.

| Scope | Illustrative external participants | Illustrative use cases |
| --- | --- | --- |
| ApiScale | Beekeeper | Consult hive weight remotely |
| Scale | Controller; physical environment | Provide a weight-related measurement |
| Controller | Scale, server | Acquire and transmit measurements |
| Server | Controller, web interface | Receive, process and provide measurements |
| Web interface | Server, beekeeper | Retrieve and display weight |

The example is illustrative, not the approved ApiScale model. Actor roles depend on the functional boundary; a component in the parent architecture may be an actor in a sibling context. Reuse an existing actor when the role and meaning are the same; where a distinct contextual role is needed, consider explicit correspondence rather than accidental duplication.

Git repository, identifier namespace and functional scope are independent dimensions. Several scopes can share one repository; a scope need not coincide with a repository. Recursion should be optional and proportionate, not a mandatory systems-engineering methodology.

## Candidate views

Multiple complementary views could be derived from one explicitly authored engineering model:

- Black-box context: functional boundary, external actors and use cases.
- White-box architecture: components, decomposition, interfaces and allocations.
- Functional view: contribution of subsystem use cases to higher-level use cases.
- Dynamic view: interaction scenarios and message sequences across components, including degraded scenarios.
- Requirement decomposition and verification traceability, including integration and system-level obligations.
- Configuration view: repositories, source revisions and workspace state, independent of functional boundaries.

For the example, periodic measurement acquisition and transmission precede the beekeeper's consultation. A separate consultation scenario retrieves a stored measurement from the server through the web interface. Missing or stale measurements illustrate why nominal component behavior alone is insufficient to establish system behavior.

## Candidate modeling extensions (not approved)

The existing requirement decomposition, allocation, interface connections, actor participation and test verification relationships remain usable. Explore explicit functional scope membership and the following provisional relationships, subject to future model and compatibility review:

| Candidate | Endpoints | Intent |
| --- | --- | --- |
| part_of | component → component | Express architectural decomposition |
| represents | actor → component | Relate a contextual actor to a component at another level |
| contributes_to | use case → use case | Express functional contribution to a higher-level use case |

Decide whether scope is a first-class artifact, a reference or another representation; how actor identity and role reuse work; how to represent scenarios without redundant facts; and whether direct validation-test-to-use-case traceability is appropriate. Define integrity constraints, cycles, scope membership, diagnostics, authoring guidance and version compatibility only when the evolution is selected.

## Verification and validation

Preserve M4's distinction between structural test coverage and actual verification evidence: neither a child requirement's coverage nor successful subsystem tests establishes parent requirement satisfaction.

A hierarchical model should support vertical traceability (system intent, allocated and derived requirements, subsystem definitions) and horizontal traceability (interfaces and interactions). Verification includes component/subsystem tests, interface and integration tests and system requirement verification. Validation assesses the intended use and stakeholder needs in the relevant operational context. For ApiScale, checking the scale, controller, server and web interface independently does not replace checking end-to-end weight accuracy, communication and the beekeeper's ability to monitor hives remotely.

A future review should distinguish automatically checkable structural consistency from semantic engineering review and execution evidence. Use the V-model as an illustrative representation, not a required lifecycle. Execution evidence and applicability remain M7 concerns; released baseline reconstruction remains M8.

## Revisit criteria

Revisit after M5 when representative use of the existing model establishes the concrete gaps. Agree on the minimum useful scope, model changes, independent acceptance criteria and portal views before authorizing implementation. Preserve backwards compatibility and avoid making hierarchical modeling compulsory for simple projects.

Related: [roadmap](roadmap.md), [current relationship contract](../architecture/traceability.md), [M4 functional decisions](m4-decisions.md).
