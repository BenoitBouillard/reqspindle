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

## Decision register

| ID | Topic | Status |
| --- | --- | --- |
| M4-D02 | Test definition eligibility | Approved |
| M4-D03 | Decomposed requirements | Pending |
| M4-D04 | Test definition structure and authoring | Pending |
| M4-D05 | Automated test source references | Pending |
| M4-D06 | Policies, severities and waivers | Pending |
| M4-D07 | Indicators and calculation populations | Pending |
| M4-D08 | Traceability matrices and exports | Pending |
| M4-D09 | Portal integration | Pending |
| M4-D10 | CLI and format compatibility | Pending |
| M4-D11 | Historical test transitions | Pending |
| M4-D12 | Final requirements and acceptance criteria | Pending |

Detailed decisions require explicit human approval. Specification approval and implementation authorization remain separate gates.
