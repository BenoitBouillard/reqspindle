# Owner-approved review tailoring for minor changes

Date: 2026-12-17. Owner: Benoit Bouillard. Starting revision: `6c3bad612156edd282fab8629eb4b994e41f3e92` on `work-m3.7`.

The owner requested a durable relaxation of the development process for limited changes, noting that M3.7 introduced no new engineering artifact and amended only one existing requirement and one acceptance definition. In response to the proposed distinction between optional independent review for minor changes and limited amendments, and mandatory independent review for significant functional, architectural, security or risk changes, with technical validation and human approval retained, the owner replied:

> je suis d'accord

## Approved change

- Independent review is optional for documentation, minor fixes or presentation improvements within approved scope, and for bounded low-impact functional changes with limited amendments of existing requirements and tests. The absence of new artifact IDs is an indicator of proportionality, not sufficient justification by itself.
- Independent review remains mandatory for significant new functionality, significant architectural or compatibility changes, security impact, important risks and unresolved material uncertainty. Document the classification, rationale and applicable review scope with the gate; escalate uncertain or materially changed impact.
- Preserve the applicable G1/G2/G3 human gates, explicit authorization of normative amendments and implementation, technical validation, traceability, applicable verification, revision-bound evidence, integration and release/publication authority. Never call an omitted review or unexecuted test passed.
- Apply the agreed rule prospectively in `docs/engineering-process.md` and align the internal AI/verification policies and root agent guidance. No product artifact, requirement, test, schema, distributed guide or project configuration is changed. Existing approvals and historical reviews remain valid.

## Application to M3.7

The owner agreed to apply this rule immediately: omit the independent G3 implementation review for M3.7, a bounded portal usability evolution with only the already approved RSP-REQ-167 / RSP-TST-135 amendments and no new artifact, data format or dependency. The completed combined G1/G2 review and approval remain valid. Candidate implementation: `7c331c361bf1c247a609826d55937b6dbcf1b6f8`; [implementation evidence](../verification/m3-7-implementation.md) and [owner behavior dispositions](m3-7-g3-behavior-disposition.md) remain applicable. The omitted review is not an independent review verdict.

The remaining G3 acceptance requires actual applicable verification and the owner's explicit acceptance of the identified implementation and integration authorization. Release and official publication still require explicit authorization and technical eligibility. This record approves review tailoring, not acceptance of unrelated findings, G3, integration, release or publication.
