# Official portal baseline publication — owner approval

On 2026-12-13, project owner Benoît Bouillard explicitly approved the proposed revision to RSP-REQ-096 (“Ok, on met à jour REQ-096”) against main revision `df8e7c0957489c1a4383c32d1e053a1722b8028d`.

## Approved requirement description

ReqSpindle shall generate and consult its own project using the installed package and retain review artifacts. Any official public portal shall represent an explicitly authorized and accepted engineering baseline, with visible source revision and generator version. Generated output shall not become engineering source input.

The change decouples official engineering portal publication from product release publication. The accepted engineering baseline must be immutable and identifiable by exact source revision; the generator version must remain visible. Explicit dissemination authority under RSP-REQ-113 remains mandatory. A product release remains an eligible baseline, not a prerequisite. Preserve existing exact-payload authorization, generator identity, resource provenance, verification, trusted deployment and ordering safeguards.

The existing ID, title, lifecycle status and relationships are retained: this is a reviewed relaxation of the publication prerequisite within the same requirement purpose.

The approved description does not itself authorize a specific deployment, release, tag, or merge into main. Review and reconcile the architecture contracts, decision records, acceptance definitions and deployment workflow before integration. Obtain explicit owner authorization for any additional normative change and for the exact publication payload. Preserve historical baselines and evidence.

