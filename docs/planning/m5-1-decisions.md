# M5.1 — AI Engineering Interface: functional decisions

## Status and baseline

The project owner explicitly approved M5.1-D01 through M5.1-D12 on 2026-12-14 in the ChatGPT functional-definition discussion and authorized recording them. This record is based on main at `5149830dc4805e049505a82f93b9ae05eaaa914d`, which includes the M5 release and the agreed M5.1 roadmap. These decisions establish functional direction, not formal specification approval, architecture approval, implementation authorization, or acceptance. Requirements and acceptance cases remain to be defined and independently reviewed.

Owner authorization (verbatim):

> J'approuve les décisions fonctionnelles M5.1 suivantes : M5.1-D01 = C, M5.1-D02 = A, M5.1-D03 = B, M5.1-D04 = A, M5.1-D05 = B, M5.1-D06 = C, M5.1-D07 = A, M5.1-D08 = B, M5.1-D09 = C, M5.1-D10 = C, M5.1-D11 = B, M5.1-D12 = A. Enregistre-les et poursuivons la définition fonctionnelle.

## Approved decisions

| ID | Choice | Decision and rationale |
| --- | --- | --- |
| M5.1-D01 | C | Provider-independent MCP interface and open formats. ReqSpindle does not embed an LLM or depend on a specific AI provider. |
| M5.1-D02 | A | Local MCP over stdio only for M5.1. No network listener, remote hosting or network authentication service. Verify actual compatible client support; local execution does not imply local model inference or prevent client-side disclosure. |
| M5.1-D03 | B | Optional MCP installation dependency (illustrative installation: `pip install "reqspindle[mcp]"`). Keep the standard installation usable without MCP. |
| M5.1-D04 | A | Select one explicitly authorized project at server startup. A project may federate multiple repositories under M5. The assistant cannot discover unrelated projects or extend authorized roots. |
| M5.1-D05 | B | Consult the current admissible project files, including eligible uncommitted changes, using the existing collection contract. Identify the observed data state and per-source provenance; HEAD alone is not sufficient. |
| M5.1-D06 | C | Use an identifiable coherent snapshot, explicitly refreshable during the session. Avoid recollection per query; disclose detected staleness. Detailed refresh and conflict semantics remain to be specified. |
| M5.1-D07 | A | MCP is read-only with respect to project files. Apply engineering change sets through an explicitly invoked CLI, under human control. |
| M5.1-D08 | B | Prefer generic, parameterized MCP query tools over per-type tool proliferation or a new query language. |
| M5.1-D09 | C | Use structured operations on engineering artifacts and relationships rather than full AI-generated source files or Git patches. ReqSpindle translates operations into repository changes. |
| M5.1-D10 | C | Use temporary identifiers for proposed new artifacts and resolve them to definitive identifiers using current-file candidate discovery at application. Preserve namespace ownership and ID non-reuse governance; a candidate is not a reservation. |
| M5.1-D11 | B | Create artifacts as draft; permit controlled revisions of existing approved artifacts without improperly retaining approval of changed normative content. Detailed lifecycle transitions must respect project governance and remain to be specified. |
| M5.1-D12 | A | ReqSpindle changes files only; Git branch, staging, commit and push remain under user control. Review the resulting diff before committing. |

## Remaining definition

Specify query capabilities, bounded results and availability, snapshot identity and refresh, authorized content exposure, change-set format and operations, multi-source writing and destination selection, lifecycle transitions, preview and application, conflict detection and failure recovery, and acceptance scenarios including token/context transfer measurements. Keep standalone context export and reusable MCP prompts desirable; remote MCP and direct MCP writes remain deferred under the roadmap.

Reuse the existing engineering model, validation rules and policies, M4 coverage semantics and M5 federation contract. The proposed new actor and use cases from the discussion are not yet approved or assigned definitive IDs. The detailed commands, schemas and implementation techniques remain proposals until reviewed and approved.

Related: [roadmap](roadmap.md), [M5 federation contracts](../architecture/m5-federation.md), [AI execution policy](../ai-execution-policy.md).
