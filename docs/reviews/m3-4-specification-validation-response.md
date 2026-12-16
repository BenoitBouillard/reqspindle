# M3.4 — Specification validation response

## Authority and status

The initial deterministic validation report at commit `48d018b57d12d7560965a9930ab414d7f25bacb5` identified F1–F3 and O1–O3. On 2026-12-15 the project owner explicitly accepted the recommended resolutions: new artifact schema 0.3 with unchanged support for 0.1 and 0.2, declaring-file-relative paths including Markdown, a separate global search results page, fixed non-configurable warning severity, explicit allocation matrix preservation and accessibility checks.

The following changes implement the agreed functional direction in the draft specification. Exact amendments to existing approved artifacts are proposed below for independent review and renewed specification approval. Their canonical records and historical verification oracles remain unchanged until that approval; this response is not a specification approval or implementation authorization.

## Finding disposition

| Finding | Draft correction | Status |
| --- | --- | --- |
| F1 | REQ-345 and TST-325: 0.3 for YAML and Markdown, mixed-version acceptance, unchanged legacy contracts, no migration; proposed REQ-246 and TST-232 revisions below. | Corrected in draft; pending review |
| F2 | Decision 03 and REQ-346: declaring source file, including Markdown front matter; TST-325 exercises both formats. | Corrected in draft; pending review |
| F3 | Decision 17 and REQ-352: separate global search results destination with All (default), Artifacts and Documents; derives_from REQ-152; TST-329 exercises header and destination. Proposed REQ-152 and TST-123 revisions below. | Corrected in draft; pending review |
| O1 | REQ-347 and TST-326: ordinary invalid targets are fixed-severity, non-configurable warnings; security, malformed field and operational failures retain applicable existing semantics. | Incorporated |
| O2 | REQ-350 and TST-326 explicitly preserve requirement-to-allocation and requirement-to-test matrices and coverage. | Incorporated |
| O3 | TST-327 explicitly checks keyboard operation, visible focus and accessible names for the document navigation controls. | Incorporated |

## Exact proposed amendments to existing approved requirements

### RSP-REQ-246 — Mixed artifact versions

Replace description with:

> ReqSpindle shall accept schema 0.1, 0.2 and 0.3 bundles and supported single-artifact Markdown front matter concurrently without rewriting existing inputs. Schema 0.1 and 0.2 format contracts remain unchanged.

RSP-REQ-005 already requires structural validation against bundled schemas for recognized versions and does not enumerate those versions; no amendment is necessary.

### RSP-REQ-152 — Global search entry

Replace description with:

> Global search from the shared header shall navigate to the global search results page, separate from the artifact catalogue, with the entered query applied using existing search semantics and the result types specified by RSP-REQ-352. The query shall be encoded safely and shall not require persistent browser storage.

RSP-REQ-069 and RSP-REQ-162 remain unchanged: the existing artifact catalogue retains its artifact-only scope and behavior.

## Proposed companion acceptance amendments

### RSP-TST-232 — Mixed artifact versions

Replace the first step with:

> Mix YAML bundles and single-artifact Markdown front matter at all three supported versions, include an empty YAML bundle, and cross-link 0.1, 0.2 and 0.3 artifacts. Exercise 0.1 implementation_refs, 0.1 and 0.2 documents, unknown version, invalid Markdown cardinality and next-id across the mixed collection.

Replace the expected outcome with:

> All three supported versions share graph identities and endpoint rules without rewriting inputs; existing 0.1 and 0.2 format contracts remain unchanged. Invalid variants retain the contract diagnostics and next-id counts canonical declarations across supported envelopes without reserving them.

Retain the existing M4 fixture-oracle step and its historical obligations. TST-325 supplies additional M3.4 document and mixed-version coverage; extend the applicable executable fixtures during implementation without rewriting historical evidence.

### RSP-TST-123 — Header search

Replace the step with:

> From overview and artifact detail enter a title term, exact ID and a query containing URL-sensitive characters; submit to the separate global search results page.

Replace the expected outcome with:

> Existing search semantics and encoded query are preserved; artifact results agree with the corresponding direct artifact catalogue search where applicable; no persistent state or external request. The global search page includes documents and result filtering as specified by RSP-REQ-352.

Retain TST-329 for the specific document-search behavior. Existing security, encoding and search regression obligations remain in force.

## Review and validation obligations

Review the corrected draft and proposed amendments together, including compatibility of the new artifact format with existing input readers, schema dispatch, next-id and the M5.1 work. Existing machine-readable output versioning obligations remain applicable; exact affected contracts and versions belong to design. Do not infer approval of a schema implementation or exact amendment wording from the owner's functional choices. No schema, implementation or existing approved artifact was changed in this correction. No post-correction ReqSpindle validation or test execution is claimed here.
