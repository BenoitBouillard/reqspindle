# M3.5 integration and v0.5.3 release authorization

Date: 2026-12-16. Branch: `work-m3.5`.

Following [architecture approval and implementation acceptance](m3-5-implementation-acceptance.md), the owner was offered integration and delivery of ReqSpindle v0.5.3, and responded:

> Ok. On intègre et livre

This is explicit authorization to integrate accepted M3.5 into main and deliver the v0.5.3 product release. Official Engineering Portal deployment remains a separate authorization; its verified payload may be prepared as part of release verification.

## Baselines

- Accepted implementation: `9b68e2a92fda589be9f45007d724ed83bbb6503a`, tree `12d36e9a5013d5166cbcde8b75e2664cc235d010`.
- Recorded acceptance: `ab49831b546cf5dd10253aa450a1a3d643398077`, tree `b9022194d49a5407799405f64f958df88b0f5515`.
- Main at authorization: `224c97cc424dc593196045e971285864c12cd3bd`. GitHub comparison confirms it is an ancestor of the accepted branch, with no main-only commits. Preserve history without squash; fast-forward is sufficient if the heads remain as inspected.
- Latest published release: v0.5.2. No v0.5.3 release was found at authorization; confirm the tag and release are both available before creation.
- Preserve local and remote `work-m5.1` at `f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`. Reconciliation remains outstanding.

## Delivery conditions

Follow existing release and verification policies and the v0.5.2 release precedent. Prepare version 0.5.3, README, release notes, roadmap and the next available release-record ID, retaining draft status and existing source-pin conventions. Do not change any approved requirement, acceptance definition or engineering approval state. Validate the integrated release baseline with the actual executable; compare diagnostic identities, artifact changes and definition coverage against the accepted baseline. Expect only the new release artifact among engineering records relative to the accepted baseline.

Reuse applicable accepted regression evidence. In the absence of merge-impact changes, do not repeat the complete regression solely for release preparation. Build a fresh sdist and a wheel from it, install and verify version, packaged files, offline schemas, guide export and representative M3.5 configuration-selected document validation/build from the final release candidate. Retain relevant acceptance and security obligations. Check impact before deciding the targeted checks; stop for unexpected material changes or failing release gates. Preserve the toolchain decision and locked assets; do not rebuild unchanged bundles without reason.

Bind the annotated v0.5.3 tag, release distributions and SHA256SUMS to the final verified source revision. Verify uploaded and published asset digests. Generate and verify the official portal payload from the clean tagged revision using the installed release executable with the applicable publication gate; record the manifest, generation proof and revision binding. Do not deploy it to gh-pages under this authorization. Record actual results, revisions, checksums, release URL and portal preparation status in docs/verification/m3-5-release.md.

No unrelated product changes, M5.1 implementation or ApiScale repository modifications are authorized. This record does not claim that integration, release or portal publication has occurred.
