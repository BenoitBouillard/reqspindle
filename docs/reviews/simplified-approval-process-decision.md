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

## Candidate validation

2026-12-16. Tested candidate `d9fc285002196544132a4e8590c7937470304875` against parent `ca4dc19d1c72c2473f9f0795de4d0adf25bcb010` with the installed ReqSpindle v0.5.3 release wheel (SHA-256 `b504154fcfc62765b93e9b175041f44fddf7754e8260ff49cf074b201658f827`), Python 3.11, macOS, on clean standalone clones.

- Validation succeeds on both: 635 artifacts, 44 files, 1820 relationships, no diagnostics on either side. Graph, coverage (266 of 266 approved requirements), coverage policy and policy results are equal; `rules` and `policies` outputs are identical. Both requirement matrices differ only in source commit. The source-verification matrix is not applicable to a standalone project on either revision.
- Differences: source commit, report version 0.3 to 0.7 and build result 0.2 to 0.6, as expected for project documents.
- `build --require-clean --require-publishable` succeeds with verified, eligible output. The overview lists the three documents in declared order; catalogue, tree, links between the three documents and both Mermaid diagrams were observed in the Claude desktop built-in browser.
- No product requirement, acceptance test, source code, schema or distributed guide differs from the parent.
- Correction: `AGENTS.md` no longer applies the new process "from M3.1 onward", which contradicted its transition clause.
- Limitations: links to documents not selected as Project Documents (engineering conventions, M4 amendments) show as unavailable in the portal. The test suite was not run; no tested input changed. The manual `m2.yml` workflow expects report version 0.2 and rejects both parent and candidate reports.
- Not performed: independent engineering review, integration, release or publication.

## Independent review and G3 owner acceptance

2026-12-16. The independent engineering review of candidate `3f51bf6e6ce12416031ea06be0e278158d495cdc`, tree `1cc88edb1ec6f30dcc67e6e6a8c6dc2dcfda5d85`, against base `ca4dc19d1c72c2473f9f0795de4d0adf25bcb010`, concluded READY_FOR_G3 with zero blocking findings and two non-blocking recommendations.

The reviewer inspected the complete candidate diff, both commits, applicable engineering policies, product contracts, configuration schema and recorded validation evidence. The review confirmed preservation of human authority, independent review, lifecycle and traceability discipline, verification obligations, publication authority and product scope. The previous functional and configuration evidence was considered applicable after inspection of the intervening documentation-only correction; it does not establish exact final portal payload or provenance. The reviewer did not repeat executable or browser verification; the runtime regression suite was not executed.

Non-blocking dispositions:
- NB-01: unavailable links to unselected Markdown documents — deferred by the owner.
- NB-02: historical manual m2.yml workflow expects report version 0.2 — pre-existing issue, deferred for separate treatment if still used.

The project owner explicitly approved the revision-bound G3 request on 2026-12-16, responding “J’approuve”. This accepts the simplified engineering process, recorded validation and independent review, defers NB-01 and NB-02, authorizes integration into main, and authorizes application to current and future work without reopening prior approvals or widening existing authorizations.

No new product release or official portal publication is authorized. Publication requires a separate explicit authorization after verification of the final generated payload under the applicable publication contract. No product artifact status changes are involved.

The acceptance record is appended without changing the reviewed process or any collected engineering artifact or selected Project Document. Integration is authorized as a fast-forward from the reviewed base, including this approval record.
