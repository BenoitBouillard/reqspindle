# M2 third review resolution (draft)

Reviewed specification: 26e33fcdccf94d443372312aa3b6f1a575e548c1. Independent review: [round three](https://github.com/BenoitBouillard/reqspindle/blob/d29895c9ecdbd7a52d60966b327eff0e255a3de7/docs/reviews/m2-specification-review-round-3.md), READY_AFTER_MINOR_CORRECTIONS. Fourteen findings resolved by independent review; three minor corrections remain. No new arbitration or changes to the 21 owner decisions.

| Finding | Correction | Acceptance |
|---|---|---|
| M2-RV-001 | Explicitly map M1 project-name retention on SOURCE_COUNT_UNSUPPORTED to M2 null project/settings/waivers, empty sources in validate. | TST-021/030; historical TST-016 |
| M2-RV-004 | Require complete non-null primary logical location (source and path) on every exported cycle, full or clipped. Actual least-member join remains semantic. | TST-024/030 |
| M2-RV-017 | Forbid all seven operational diagnostic codes under success or invalid; existing failure requirement preserved. | TST-028/030 |

Proposed corrections pending targeted verification and human approval. No M2 acceptance execution or runtime capacity claim. Preserve historical M1 assets and prior review records. Recheck schema meta-validation, offline refs and revised positive/negative probes, including full/clipped cycles and all operational codes. The complete primary location constraint follows the existing normative least-member locator rule. No implementation authorized by this document.
