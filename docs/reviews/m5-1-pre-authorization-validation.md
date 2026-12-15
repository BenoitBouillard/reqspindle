# M5.1 — Pre-authorization validation result and targeted schema correction

Date: 2026-12-15. Reported by Codex and supplied by the owner in the conversation. Execution candidate `e2cd3a60bbfcc28413442109719feb906a095d53`, tree `4821d334de9748c7f2d6be25cb13a39c58b82ec2`. Direct successor of the owner-approved amendment revision `049d9caf2d7b40a83a30ea1ef04c8464d8ebee15`.

This record preserves the supplied result summary, not an independent execution or verification of the full evidence bundle. The original report and bundle were referenced by workspace-local paths and were not accessible to the design author at recording: m51-e2cd3a6-report.md and m51-e2cd3a6-evidence.tar.gz. Exact commands, tool versions beyond those reported below, checksums and detailed vector evidence remain to be inspected when supplied.

| Area | Reported conclusion |
| --- | --- |
| Engineering | ReqSpindle v0.5.0 PASS: 675 artifacts, 69 approved M5.1 functional artifacts, six draft architecture artifacts, 102 unchanged allocations, 285/285 assessed approved requirements covered by definition; valid integrity, complete evaluation, compliant policies, both diagnostic identity sets empty. Only REQ-329/330/331 and TST-307/314 changed among collected artifacts, exactly as authorized. |
| Schema conformance | Six catalogues meta-validated; 974 reference occurrences resolved offline; 91/92 bounded vectors matched. The public apply schema accepts applied with nonempty recovery.unresolved_paths, contrary to confirmed completion. |
| Private identity and Git | Feasible in tested cases: staging-only change altered private observation/digest despite unchanged HEAD, worktree bytes and dirty classification; virtual byte/mode overlay matched fresh actual observations including ignored/unignored membership; canonical encoding reproducible and Python/OpenSSL digests agreed. |
| Linux native feasibility | Feasible on tested OverlayFS under cooperative contract: anchored access, no-replace/exchange/quarantine, metadata checks, lock contention, pending-record cases, intent ordering and controlled race preservation; substitute directory untouched. Power-loss durability, live remount behavior and product-level recovery unverified. |
| Architecture readiness | HOLD pending targeted success-shape correction; no additional native blocker reported. Prior APFS and Claude Desktop feasibility evidence remains applicable within original scope. |

All probes reportedly used disposable fixtures; original checkout and index untouched; no product regression or acceptance suite executed. Coverage is definition coverage only.

## Targeted correction

Static inspection at the execution candidate confirms that the shared applied/no_changes condition requires recovery.status = not_needed and an empty unresolved_objects array but imposes no corresponding constraint on unresolved_paths. The base recovery shape permits null or populated arrays. The existing restored condition already requires empty arrays for both.

The correction adds exactly `"unresolved_paths": {"type": "array", "maxItems": 0}` to the shared applied/no_changes recovery condition. Applying the same requirement to both successful outcomes is consistent with the written contract: unknown or nonempty unresolved paths cannot accompany confirmed success. No normative requirement, acceptance definition, identity, other schema contract or product code changes. Rejection, failure, restored and recovery_required constraints remain unchanged.

## Closure gate

HOLD architecture approval until revision-bound targeted executable confirmation. On the corrected successor, re-run the previously failing vector and positive/negative applied/no_changes variants (empty, populated and null unresolved_paths), confirm restored and recovery_required behavior is unaffected, meta-validate the changed catalogue and verify offline references. Reuse the reported engineering, other conformance, Git and native evidence only after exact change-impact and evidence applicability checks; no general review or full native/regression repetition for this narrow schema change. Obtain the original evidence report/bundle and targeted result with exact revisions and limitations before final gate disposition. After closure request separate architecture and plan approval, promote only six draft architecture artifacts, validate the promoted baseline, then seek implementation authorization. No approval or authorization inferred.
