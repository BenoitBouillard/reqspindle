# M4 implementation plan approval and implementation authorization

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved ("J’approuve") the M4 implementation plan at `daf61304f6c05518199b182e1dcf1ef7c879c749` and authorized implementation of increments I1–I6, on the basis of the final independent readiness review at `202bee81a0dd54a349b8de2f0c81bda221845804` (READY_FOR_IMPLEMENTATION_AUTHORIZATION).

## Authorized baseline and scope

- Approved specification: `e4a7b484163a795849432de88e9d83914e5cadb2`; owner approval `96b523571cb9a743a03032b11db82b221e7b6433`; lifecycle application `7cce10ff7564551cadaa96bb014522a9b3fc7553`.
- Windows platform withdrawal: owner approval `dde52d220178fa6667dc079f220d5a40898f5dd1`; application `66f08a5bca492a781bb9b725d76bbb6bd557e3fc`. Linux and macOS support and general confinement obligations remain applicable.
- Pragmatism and proportionality policy: `cd518d4d2b9a29403ef62de52e4121c98f7b4cb6`.
- Approved plan and design, compatibility contracts, acceptance oracles and verification assignments at the reviewed revision. I1 mixed-version authoring; I2 authoritative facts and policy; I3 versioned producer boundaries; I4 CLI and exports; I5 portal and installed guides; I6 integration, verification and preparation for acceptance.
- Starting engineering baseline: 503 artifacts, 1,490 typed edges, 199/199 directly covered approved requirements, 123 approved tests, empty diagnostic identity sets. This is structural coverage, not execution evidence.

## Conditions and remaining gates

Implement and verify according to the approved plan, AGENTS.md and execution policies. Preserve the independent review's assigned candidate obligations, including installed stage and browser integration, complete exports, producer-only memory, finite-volume failure and cleanup, near-budget workloads, source-reference and spreadsheet verification, supported-platform confinement and applicable regression evidence. Reuse valid evidence and keep work proportionate; no acceptance criterion is weakened.

D11 remains inactive until the authorized I6 closure stage. At that stage, the scoped root configuration migration from 0.1 to 0.2 and explicit coverage-rule error severity for approved requirements are authorized as specified in the plan. Preserve other effective settings, reconcile complete coverage by identity and obtain explicit owner disposition for any exceptions. No individual waiver is approved by this authorization.

RSP-TST-009/013/015 remain approved pending successor execution, independent assertion-level adequacy and incoming-link review, and separate owner retirement approval. No unrelated lifecycle change or normative contract change is authorized.

Stop for independent implementation review of the pinned closure candidate and explicit owner acceptance. Integration into main, product release and portal publication require separate applicable authorization. This record grants implementation authority only; it claims no passing product verification or implementation acceptance.
