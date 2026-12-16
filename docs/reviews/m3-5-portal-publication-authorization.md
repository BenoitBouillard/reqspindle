# M3.5 — Official portal publication authorization

Date: 2026-12-16. Branch: `work-m3.5`.

The [integration and v0.5.3 release authorization](m3-5-integration-release-authorization.md) at `aca9c07fe443cd3d3c0d58d2811faaa6fc70ae83` reserved official portal deployment for a separate owner decision. The owner clarified:

> Si il faut le portail

This explicitly extends the authorized M3.5 delivery to publication of the official Engineering Portal generated from the final verified v0.5.3 tagged source revision. It supersedes only the earlier restriction on deployment; all other release conditions remain applicable.

Generate the portal using the installed verified release executable from a clean checkout of the tag, with the applicable publication gate. Verify the generation proof, manifest, inventory, source revision and publication eligibility before deployment. Preserve the existing official site if any gate fails. Deploy to the existing official destination using the established procedure, retaining deployment history, and verify the live published payload against the approved release output. Record the deployment revision, generation ID, manifest digest, content fingerprint and live verification results in the M3.5 release report.

No unrelated changes, M5.1 reconciliation or ApiScale repository modifications are authorized. This record grants publication authority; it does not claim publication has occurred.
