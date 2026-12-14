# M4 integration, release and portal publication authorization

On 2026-12-14, Benoît Bouillard, project owner, explicitly made the following three decisions:

1. “J'autorise l'intégration de M4 au commit 0b44a62 dans main.”
2. “J'autorise la release ReqSpindle v0.4.0.”
3. “J'autorise la publication du portail officiel correspondant à M4.”

## Approved baseline

- Accepted engineering baseline: `0b44a624c79bedf6bd627df0dc44bf5fc52fc168`.
- Accepted implementation freeze: `b5b96907b11fb2dc5dc8e8e4148abc4059146923`.
- Final independent implementation review: `8a83c0e96f8d825f74b407f936e72690dffaf8bd`.
- Owner implementation acceptance: `81c114c73522dfdec5371efd4b912522c50515cd`.
- Historical test retirement approval: `62d572489fd76fb9f23d65249977bb26a20ee80d`; applied at `4ed076a75ed0dd228d1dc77b9d1df2e41b1230aa` and verified in [the transition record](../verification/m4-historical-test-retirement.md).
- Verified engineering state: 503 artifacts, 1,490 typed edges, 120 approved tests, 199/199 directly covered approved requirements, zero diagnostics and waivers, unchanged effective settings, explicit approved-status coverage error. These are structural coverage facts, not test execution results.

## Scope of the three authorizations

Integration: integrate the accepted work-m4 history and this authorization into main without squashing away the engineering decisions or acceptance evidence. Verify current branch identities and the merge result. At the authorization check, main was `df8e7c0957489c1a4383c32d1e053a1722b8028d`, an ancestor of the approved baseline; the comparison showed no divergent main commits. Reassess unexpected divergence before proceeding.

Release: prepare and publish ReqSpindle v0.4.0 using the existing release procedure. Limit changes to release preparation, version metadata, applicable documentation and the required release artifact and traceability records. Build and verify fresh wheel and sdist, preserve their SHA-256 checksums, and bind the tag and release assets to the exact final release revision. Verify the resulting engineering graph and coverage, explicitly accounting for any authorized release record additions; do not silently change the accepted implementation, existing requirement/test relationships or policies.

Portal publication: generate and deploy the official Engineering Portal from the authorized final M4 baseline using the verified release executable and existing publication procedure. Confirm the complete generation, publication eligibility, exact source revision and deployed content before reporting publication success. Authorization does not waive the build, verification, provenance or publication gates.

Apply the approved pragmatism and verification execution policies, including the M4 method amendment. Reuse applicable accepted evidence and run only release/integration-specific checks and checks justified by actual change impact. No new product behavior, unrelated lifecycle change, waiver, speculative optimization or additional milestone is authorized. Stop and report any material divergence or failed gate rather than bypassing it.

This record grants the three authorizations; it does not claim that integration, release or publication has already been performed.
