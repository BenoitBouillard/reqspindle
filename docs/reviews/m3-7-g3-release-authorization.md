# M3.7 — G3 acceptance, integration and v0.5.5 delivery authorization

Date: 2026-12-17. Owner: Benoit Bouillard.

Following the implementation report, recorded behavior dispositions, and owner-approved [review tailoring](engineering-review-tailoring-approval.md), the owner was asked to accept M3.7 at G3 and authorize v0.5.5 delivery, including integration into main, GitHub release and official portal publication, conditional on delivery verification. The owner replied:

> J'approuve la livraison

This is the explicit combined acceptance, integration, release and official publication authorization, within the scope and conditions below.

## G3 — Accepted candidate

| Item | Accepted identity |
| --- | --- |
| Milestone | M3.7 — Portal Usability and Printing |
| Branch | `work-m3.7` |
| Complete accepted candidate | `d73167338fd7136e523e623054fda02ed4d30b4e` |
| Product implementation, including owner-walkthrough corrections | `7c331c361bf1c247a609826d55937b6dbcf1b6f8` |
| Approved starting revision | `c623cf3c5208ba91a1287ae627ee801980df7dcc` |
| Current main, verified before authorization record | `77d4731670a3f11ba2c589b6e205317e8bbf55af` (v0.5.4) |
| Specification/design approval | [Combined G1/G2](m3-7-g1-g2-approval.md) |
| Implementation evidence | [M3.7 implementation and verification](../verification/m3-7-implementation.md), including addendum |
| Review tailoring and limitations | [Owner approval](engineering-review-tailoring-approval.md) and [behavior dispositions](m3-7-g3-behavior-disposition.md) |

The owner accepts D01–D04 and the narrow approved amendments of RSP-REQ-167 / RSP-TST-135, with the documented implementation behavior, verification limitations and specifically accepted print and filter choices. The independent G3 implementation review is omitted under the owner-approved low-impact tailoring rule; no independent G3 verdict is claimed. The completed independent G1/G2 review remains valid. The internal policy changes following the product revision are also accepted, as previously authorized; they add no product implementation or engineering artifact changes.

Preserve verification attribution: the full Python regression (1,343 passed, 4 skipped), M3.6 and portal smokes were executed on `202e7b222e2c6c4e27b8e70d0e5375931ca04e6c`, not the final corrected product commit. Typecheck, 14 Node tests and M3.7 browser smoke checks were re-executed after the corrections. The documented Chrome-specific print checks, omitted browser/native-dialog and other smoke checks, graph clipping, direct browser print best-effort behavior and active diagram theme are accepted as recorded limitations, not as passing unexecuted tests. No further changes to the accepted behavior are requested.

## Integration and delivery scope

The owner authorizes non-destructive integration of the accepted branch, including this approval record, into `main`, and preparation and delivery of **ReqSpindle v0.5.5** on the existing GitHub repository. The owner authorizes publication of the verified eligible Engineering Portal generated from that release to the existing official GitHub Pages destination, `BenoitBouillard/reqspindle` / `gh-pages` (https://benoitbouillard.github.io/reqspindle/).

Recheck branch identity and ancestry before integration; preserve all existing history and the separate M5.1 work. Do not silently include unrelated changes. Record the exact integrated baseline separately from the final release revision.

## Delivery conditions

Follow the current engineering and verification policies, RSP-REQ-096 and the established [v0.5.4 release authorization](m3-6-release-authorization.md) and delivery precedent. The authorization is conditional on successful release and publication gates.

- Prepare version 0.5.5, README, roadmap, release notes and the next available release-record ID (check actual IDs with `next-id`; use the established integrated-source-pin convention). Do not change any approved requirement, acceptance definition or engineering approval state. Recheck that the intended tag/release does not already exist before creation.
- Assess applicability of the recorded regression evidence to the final corrected implementation; perform targeted checks of the changed diagram lifecycle/print paths, filter wrapping, and shared presentation as necessary. Do not repeat valid full-suite evidence solely because of delivery. Use one suitable environment and record actual results, revisions and limitations.
- Validate the final clean release revision using the installed verified release executable; compare stable diagnostic identities, artifact and relationship changes, policies and definition coverage against the accepted baseline (47 files, 638 artifacts, no diagnostics, 267/267 assessed requirements covered by definition). Expect only the intended new release record among collected artifacts; retain unaffected requirements and verification obligations. Include the updated Project Documents in representative review portal verification.
- Build fresh sdist and a wheel from it, install the wheel and verify version, packaged files, offline schemas, guide export and representative M3.7 portal generation and consultation using the verified installed executable. Follow the established distribution evidence and digest checks. Reuse unchanged locked assets.
- Bind annotated tag `v0.5.5`, release distributions and SHA256SUMS to the final verified clean source revision. Push non-destructively; verify uploaded assets and published digests.
- Generate and verify the official portal payload from a clean checkout of the tagged revision using the verified generator and applicable publication gate. Record exact source, generator, manifest, inventory, generation proof and revision binding. Deploy only the verified eligible payload to the existing official destination; preserve deployment history and the existing site if a gate fails. Verify the live portal against the authorized output, including version, source revision, generation ID, manifest/content fingerprint and representative consultation.
- Record actual results, revisions, checksums, release URL, portal deployment revision and live verification status in `docs/verification/m3-7-release.md`.

Stop before the affected action for unexpected material changes, failed required gates or new material deviations outside the accepted dispositions. No unrelated product or other repository changes are authorized. Do not claim delivery, publication or verification that has not actually occurred.
