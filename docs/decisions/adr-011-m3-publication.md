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

## Proposal
Use provider-independent CLI results, reference workflows, controlled projection, portable relative URLs and release-wheel self-hosting. Public portal only after authorization; development review artifacts retained separately. See M3-D17, D25, D29–D34.

## Alternatives and consequences
Reject provider-specific generator profiles and automatic deployment from untrusted contributions. Requires documented reproducibility, security and independent acceptance evidence.

D40, D43 and D44 establish authored disclosure responsibility, exact payload authorization and verified managed replacement. See [output and publication contract](../architecture/m3-output-publication.md). Technical eligibility and isolated deployment rehearsal never grant official publication authority.
