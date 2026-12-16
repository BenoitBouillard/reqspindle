# M3.6 — ReqSpindle v0.5.4 release authorization

Date: 2026-12-16. Branch: `main`.

Following [M3.6 G3 acceptance and integration](m3-6-implementation-acceptance.md), the owner was offered delivery of ReqSpindle v0.5.4 and replied:

> oui, on livre une nouvelle version

The owner separately confirmed the portal scope by selecting:

> Oui, livrer v0.5.4 et publier le portail officiel

Together these statements explicitly authorize preparation and delivery of the v0.5.4 release of the accepted M3.6 baseline and publication of its verified eligible Engineering Portal to the existing official GitHub Pages destination, `BenoitBouillard/reqspindle` `gh-pages` (https://benoitbouillard.github.io/reqspindle/). This authorization is conditional on the release and publication checks below; if the verified eligible replacement cannot be established, preserve the current official site.

## Baselines

- Accepted complete candidate: `48dca143dce0d03da910fd8fdbe14ba235ad298a`, tree `7a0f79f7b86b2f35957587bba7428ac69ffaf079`.
- Accepted product implementation: `2c8531e9d24a7c1970678188163eb9f9b2309510`.
- Integrated G3 baseline on main: `c4cb0c39d5cae5bca4ab473fefa073dc69fbe2fd`, tree `2ce364c0b4c8c02f65c16130beba0df519cac04b`. The accepted development-only portal preview script, accepted F-04 deviation and G3 verification limitations are in scope.
- Latest published release was v0.5.3 when checked. Neither the v0.5.4 tag nor release existed; recheck before creating them.
- Preserve the integrated history and the separate M5.1 work. Do not reconcile M5.1 as part of release preparation.

## Delivery conditions

Follow the current engineering and verification policies, RSP-REQ-096 and the [v0.5.3 release precedent](../verification/m3-5-release.md). Prepare version 0.5.4, README, roadmap, the [release notes](../../releases/v0.5.4.md) and the next available release-record ID (expected RSP-REL-007; check actual collected IDs), using the existing draft and integrated-source-pin convention. Pin the accepted integrated baseline `c4cb0c39d5cae5bca4ab473fefa073dc69fbe2fd`; distinguish the pin from the eventual annotated tag's final source revision. Do not change any approved requirement, acceptance definition or engineering approval state.

Validate the final clean release revision with the actual installed executable. Compare diagnostic identities, artifact and relationship changes, policy results and definition coverage against the accepted baseline (46 files, 637 artifacts, no diagnostics, 267/267 assessed requirements covered by definition); intend only the new draft release artifact among engineering records, with coverage unchanged. Reuse [accepted M3.6 verification](../verification/m3-6-final-validation.md) and the [G3 correction evidence](../verification/m3-6-g3-corrections.md) where applicable. Do not repeat the entire regression solely for release preparation. Build a fresh sdist and a wheel from it; install and verify version, packaged files, offline schemas, guide export and representative M3.6 portal generation and consultation (including presentation preferences). Reuse locked assets; do not rebuild unchanged bundles without a concrete reason. Record the impact assessment and targeted checks, retaining relevant security and acceptance obligations. Stop for unexpected material changes or failing release gates. The owner-accepted temporary Test executions deviation and other G3 limitations remain accepted, not counted as passes.

Bind the annotated v0.5.4 tag, release distributions and SHA256SUMS to the final verified source revision. Push non-destructively, preserving history, and verify uploaded and published asset digests. Generate and verify the official portal payload from a clean checkout of the tagged revision with the installed verified release executable and applicable publication gate. Record exact source, generator, manifest, inventory, generation proof and revision binding. Deploy only that verified eligible payload to the existing official `gh-pages` destination, preserving deployment history and the existing site if any gate fails. Verify the live published payload against the authorized release output, including version, source revision, generation ID, manifest/content fingerprint and representative consultation.

Record actual results, revisions, checksums, release URL, portal deployment revision and live verification status in `docs/verification/m3-6-release.md`. No unrelated product changes or ApiScale repository modifications are authorized. Do not claim that release or portal publication has occurred until verified.
