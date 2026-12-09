# ReqSpindle M2 final specification check

**READY_FOR_HUMAN_APPROVAL.** All **17 findings are resolved** and all **21 functional decisions are fully represented**. No new finding or human arbitration is required. Human approval remains a separate action.

## Reviewed revisions

The final specification is `2c314dd879e87398f940fe3be6c7b19fe20aad23`, tree `fe95a61af3e22194a3471684c914683cad119048`. I compared it with its parent, round-three specification `26e33fcdccf94d443372312aa3b6f1a575e548c1`, using the [round-three review](m2-specification-review-round-3.md) at `d29895c9ecdbd7a52d60966b327eff0e255a3de7` and the [author's resolution](https://github.com/BenoitBouillard/reqspindle/blob/2c314dd879e87398f940fe3be6c7b19fe20aad23/docs/reviews/m2-specification-review-round-3-resolution.md). The four-file diff changes the transition, report schema and acceptance catalogue, and adds the resolution. The approved M1 baseline is `d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7`. [Git diff](https://github.com/BenoitBouillard/reqspindle/compare/26e33fcdccf94d443372312aa3b6f1a575e548c1...2c314dd879e87398f940fe3be6c7b19fe20aad23)

## Targeted dispositions

| Finding | Disposition | Evidence |
|---|---|---|
| M2-RV-001 · Rejected-config identity | RESOLVED | The transition explicitly maps M1 name retention on SOURCE_COUNT_UNSUPPORTED to M2 null project/settings/waivers and empty validate sources. The unchanged M1 validator reproduced exit 1, project `ApiScale reference example` and empty sources. The historical TST-016 case covers source-count rejection. TST-030 supplies the explicit old/new identity comparison and policies provenance assertion. M2 fixture envelopes passed schema checks. |
| M2-RV-004 · SCC primary locator | RESOLVED | Valid full and clipped SCC fixtures passed. Both shapes rejected null location, null source, null path, absent source and absent path. TST-024/030 verify locator retention and specify the least-member join as a producer-side semantic assertion. |
| M2-RV-017 · Operational failure precedence | RESOLVED | Each of the seven operational codes was accepted in a valid failure fixture and rejected under success or invalid status. TST-028/030 specify an actual later operational failure after confirmed invalidity and a negative status mutation. Existing failure and recovery fixtures still pass schema validation. |

The fourteen findings closed by round three retain their dispositions. The functional register, requirements and related normative contracts are unchanged except for the explicit transition mapping. The corrections complete coverage for D07, D18 and D19. The other eighteen decisions retain full coverage, with no regression in the checker.

## Verification

I retrieved the pinned blobs through GitHub and matched the isolated indexed tree to the reviewed SHA's tree. The unchanged M1 validator at `414253e72a55f7d7ba7905ea617222c8b9fe7fa6` returned exit **0**, report 0.1 success, **16 files, 141 artifacts and zero diagnostics** on that tree. Its clean provenance uses synthetic local HEAD `c23ac3c83682dcfb2797a51936f80f4b864f441a`. The round-one isolated package and upstream format dependencies were reused.

The final checker verified **141 distinct IDs**, **349 typed edges**, use-case/component/test traceability for all **24 M2 requirements**, **16 byte-identical historical files**, and **207 relative Markdown link targets**. All **seven schemas** passed Draft 2020-12 meta-schema checks, **64 references** resolved offline, and **122 schema instance probes** produced their expected outcomes. The suite retains the documented semantic checks and diagnostic-restitution arithmetic from round three. [Final checker](m2-specification-check-final.py)

Commands on the isolated Linux runner:

```sh
diff -ru --exclude=.git /tmp/rsp/r3 /tmp/rsp/final-spec > /tmp/rsp/final-specification.diff
git -C /tmp/rsp/final-spec write-tree
git -C /tmp/rsp/final-spec status --porcelain
PYTHONPATH=/tmp/rsp/m1-install python -m reqspindle validate --project /tmp/rsp/final-spec --format json > /tmp/rsp/m1-on-final.json
probe_dir=$(mktemp -d /tmp/rsp/m1-final-config.XXXXXX)
cp /tmp/rsp/final-spec/examples/apiscale/reqspindle.yaml "$probe_dir/"
PYTHONPATH=/tmp/rsp/m1-install python -m reqspindle validate --project "$probe_dir" --format json > /tmp/rsp/m1-final-config.json
python /workspace/reqspindle/docs/reviews/m2-specification-check-final.py /tmp/rsp/final-spec /tmp/rsp/1
```

M2 runtime acceptance, peak resource use, transport recovery and cross-platform reproducibility remain future implementation verification. The results here establish specification conformance and M1 catalogue compatibility. They provide no M2 runtime pass or capacity guarantee.
