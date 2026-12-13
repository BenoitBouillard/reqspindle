---
schema_version: "0.1"
artifacts:
  - id: RSP-ADR-011
    type: decision
    title: "Controlled portable publication and verification"
    status: approved
    disposition: accepted
    description: "Keep CI provider neutral and publish only authorized static outputs."
    relationships:
      - {type: documents, target: RSP-CMP-010}
      - {type: documents, target: RSP-IFC-005}
---

Original approved decision preserved at `f923f8579c185fb8707a454774b288882520c8c9`. Revised under the [scope reduction](../planning/m3-scope-reduction.md), approved after combined review; see [renewed approval](../reviews/m3-reduced-approval.md).

## Revised proposal
Use independent validation, generation and publication eligibility results and a simple provider-neutral CI workflow. Publish only an immutable accepted engineering baseline after explicit authorization for the exact public payload under REQ-113, as permitted by the [owner approval of revised RSP-REQ-096](../reviews/portal-baseline-publication-approval.md). An accepted product release remains an eligible baseline. Bind the exact source revision, generator wheel and verified output to the authorization. Keep deployment outside the core and serialize activation per target under the [publication contract](../architecture/m3-output-publication.md). Preserve prior official publication when failed or unauthorized.

## Consequences
Relative static files, local assets, installed-wheel self-hosting and recorded acceptance evidence remain required. The former managed replacement and trusted receipt framework are outside the reduced M3 scope. See the [reduced portal contract](../architecture/m3-portal.md).
