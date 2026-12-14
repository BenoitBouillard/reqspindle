# M5 specification approval

On 2026-12-14, Benoît Bouillard, project owner, explicitly accepted ("J’accepte") the M5 specification at `af92ab82564cdea668bed49de24de26c2893348f`, in response to the independent Round 2 review verdict READY_FOR_SPECIFICATION_APPROVAL for that exact revision.

## Approved scope

- RSP-REQ-028–030 and RSP-REQ-255–301 (50 requirements).
- RSP-TST-244–290 (47 acceptance definitions).
- RSP-ADR-013 (approval and acceptance).
- The federation contracts, scoped compatibility transitions and acceptance oracles at the reviewed revision, as identified in [the review packet](m5-specification-draft.md).

All sixteen functional decisions M5-D01–D16 remain approved. The owner accepts the reviewed M5-specific context, collection, policy evaluability, provenance, CLI restitution, portal, traceability, publication and compatibility contracts, including the exact scoped supersessions in [m5-compatibility.md](../architecture/m5-compatibility.md). Unaffected released obligations and historical applicability remain unchanged.

## Independent review disposition

Round 2 closed blocking findings F01 (CLI restitution), F02 (source-owned links and resource authorization) and F03 (exact federation configuration identity for publication), and recommendations F04–F07 (federation directory admission, artifact-ID consultation, intrinsic policy precedence and standalone catalogue compatibility). No further specification correction was required.

Carry the following non-blocking recommendations into design and verification, without weakening the approved contract:

- Define unambiguous detection of interrupted CSV and text delivery, including exit-code overlap with a correctly delivered qualified failure result (REQ-299, TST-288).
- Ensure Markdown artifacts in source-owned resource acceptance scenarios are selected by the fixture configuration (REQ-301, TST-290).

The review verified the remote revision, requirement/test inventories and 51 direct verifies links covering all 50 M5 requirements. Collection validation results (599 records, zero diagnostics) were reported by the drafting agent; this approval record does not claim independent re-execution or acceptance-test execution.

## Limits and next gate

This authorization permits the scoped engineering artifact lifecycle updates and preparation of detailed design and an implementation plan for independent review. Apply approval only to the listed artifacts, with RSP-ADR-013 both approved and accepted, after checking lifecycle and semantic consistency. Report any conflict rather than expanding the approval scope.

This is not implementation authorization, implementation acceptance, historical test retirement, integration, release or portal publication authorization. Test definition approval is not execution evidence. ApiScale-specific adoption, verification evidence assessment, historical baseline reconstruction and hierarchical systems engineering remain outside M5.
