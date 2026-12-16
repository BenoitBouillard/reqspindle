# Simplified approval process — owner decision

2026-12-16. The project owner approved the proposal for G1 specification approval, G2 design approval and implementation authorization, and G3 implementation acceptance and integration authorization, including proportionate tailoring, grouped decisions, targeted amendments and delegated routine choices. The owner statement was: “Je suis d’accord avec cela. Tu peux vérifier la compatibilité et mettre à jour les docs ? Tu peux ajouter les markdown de process dans le fichier pour le portail. Tu peux mettre des schémas si besoin”.

Base revision inspected: `ca4dc19d1c72c2473f9f0795de4d0adf25bcb010`. This authorizes preparation of the internal documentation and project document declarations, not automatic integration, release or official publication of this candidate.

## Compatibility assessment

- AGENTS.md: replace separate ordinary gate sequencing with a reference to the grouped process; preserve explicit approval, artifact transitions and normative amendment rules.
- AI execution policy: preserve reviewer independence and environment allocation; clarify delegated choices and grouped gates.
- Verification execution policy and conventions: preserve all CD-06 principles, verification obligations and evidence semantics; reference the process.
- Roadmap and historical M3 verification strategy: distinguish current sequencing from historical decisions.
- RSP-REQ-096 and RSP-ADR-011: retain explicit authorization of accepted release and official publication; grouping does not waive applicable exact-payload or destination requirements. No product artifact changes.
- M3.5 configuration 0.5: migrate root configuration from 0.2 to 0.5 standalone and select the three process documents; retain existing engineering source scope and policy. This intentionally opts into the released project-document output tier. No product schema or code changes.
- Existing milestone branches and historical approvals remain untouched. Reconcile this policy and configuration with ongoing work during its normal baseline reconciliation; do not silently widen authorization.

## Verification obligations

Compare the candidate and baseline diagnostic identities, artifact and relationship counts, policy results and coverage with ReqSpindle v0.5.3. Confirm three resolved project documents and a review portal build, including overview links and Mermaid rendering. Record actual outcomes and limitations before integration. No runtime tests, independent review or portal generation are claimed by this decision record.
