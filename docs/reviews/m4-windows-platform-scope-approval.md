# Owner-approved Windows platform scope amendment

On 2026-12-13, Benoît Bouillard, project owner, explicitly approved ("On peut faire cela oui") the proposal to remove Windows from the officially supported ReqSpindle platforms and remove the Windows-specific verification obligation from M4. This amends the previously approved M4 specification at e4a7b484163a795849432de88e9d83914e5cadb2 and its approval at 96b523571cb9a743a03032b11db82b221e7b6433, as applied in 7cce10ff7564551cadaa96bb014522a9b3fc7553. The current review baseline is 009ba116b2c1ce716d2f759bea3bb6b42f2f76c4.

## Authorized scope

- Remove Windows from the officially supported runtime platforms. Preserve other existing supported-platform commitments; this amendment does not remove macOS or add new platforms.
- Retire RSP-REQ-254 and RSP-TST-243 as obsolete, retaining their IDs, complete definitions, relationships and historical approval/review evidence. Record the platform-scope withdrawal as the justification, not successful verification or equivalent successor evidence.
- Remove the native Windows direct-validate junction evidence gate from current M4 acceptance, including dependent clauses and test assertions. Preserve historical evidence and explicit applicability boundaries. Do not claim Windows confinement has been verified.
- Retain all general input confinement, fail-closed and security obligations on supported platforms, including applicable RSP-REQ-041 and RSP-TST-011 assertions. Retain portable input grammar and security restrictions unless separately authorized.
- Align current specifications, platform support documentation, verification policy, acceptance oracles, traceability and implementation plan. Limit normative changes to this amendment and identify affected approved artifact IDs and exact changes in the amendment application record. Existing Windows-compatible implementation may remain; no platform-specific maintenance or verification commitment is imposed.

This amendment authorizes the scoped specification and lifecycle updates, not runtime implementation, deletion of historical evidence, weakening of supported-platform safety, retirement of unrelated tests, individual waivers or release. The other M4 functional decisions and approval gates remain unchanged. Review the amendment application independently alongside the corrected implementation plan before implementation authorization.
