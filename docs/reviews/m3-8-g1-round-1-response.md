# M3.8 — Independent G1 review and targeted correction response

Date: 2026-12-18. Baseline: `2691a5cb9744bcd94745a24758350dd2e46567db`. Reviewed candidate: `d9b1e293db3d3b2d77f18d579c0b4845c1481298`.

## Independent review disposition

The owner supplied the independent G1 review in the M3.8 ChatGPT conversation. Verdict: **NOT_READY_FOR_G1**. The reviewer found the functional scope sound and proportionate, with two blocking specification consistency findings; no new requirement or architectural redesign is needed. The reviewer assessed the replacement policy (including replacement of a verified portal from another project), source and unrelated-file protection, concurrent write protection, automatic generation and browser refresh, failure and diagnostic-only behavior, static hosting and publication safeguards, deferred identity/recovery mechanisms, and traceability as satisfactory. D01–D04 do not need to be reopened.

## Targeted correction

Corrected patch revision: `ae2a6be3dbf3368f7079a848b4cf2504c6e4c0a7`. The [exact amendment patch](../planning/m3-8-specification.patch) has SHA-256 `337298dba23d7c7bbe9fbe90d6869d6647643aedde7366f93d3ae0421d897f24` (original: `57638519df582ffd479ca8cee93c36fe5aaee3639e902cc9993eb5c6e699af67`).

| Finding | Response | Status |
| --- | --- | --- |
| F-01 — Governing federation contract still requires new-or-empty-only output | Add a focused hunk for `docs/architecture/m5-federation.md` in the patch. Permit safe new, empty or verified managed portal destinations under the M3.8 successor contract; retain federation/source protection, stage verification, failure and publication boundaries, and explicitly reject unmanaged, incomplete, incompatible, modified or unsafe destinations without mutation. | Corrected; independent closure pending |
| F-02 — TST-233 oracle lost the rejection diagnostic assertion | Restore `OUTPUT_DESTINATION_REJECTED` for rejected destination authorization attempts in the replacement-aware M4 acceptance oracle, alongside existing exit 2, no verified new generation, false eligibility and no mutation assertions. | Corrected; independent closure pending |

No requirement or acceptance definition, lifecycle status or typed link has changed since the initially reviewed proposal; only these two supporting contract/oracle corrections have been made. The approved canonical artifacts remain unchanged pending renewed G1 approval.

## Retained G2 and implementation obligations

- REQ-090 / TST-059: safe activation; identity rechecks; overlapping destination protection; restoration-failure reporting and handling.
- REQ-356 / TST-334: confined input monitoring, including configuration changes, unavailable federated sources and edits during generation.
- REQ-356 / TST-335: preview HTTP confinement and generation consistency during refresh, including stale pages and removed routes.

These are non-blocking at G1; keep them as explicit design and verification obligations. No waiver or residual-risk acceptance is inferred.

## Validation and limitation

The owner reported `reqspindle validate` with installed ReqSpindle v0.5.4 at reviewed candidate `d9b1e29`: 51 files, 643 artifacts, zero errors/warnings/infos/waivers, valid integrity, compliant policies, complete evaluation and diagnostics (0 detected/exported/omitted). The independent reviewer accepted the result for that unchanged candidate and verified the original patch digest, independent applicability check and previous isolated artifact checks.

For this correction the exact remote baseline federation contract was retrieved through GitHub. `git apply --check` and application of the complete corrected patch both succeeded in an isolated reconstruction of the exact affected baseline files. Comparing the old and corrected patches confirmed that the earlier patch was unchanged except restoration of the F-02 diagnostic assertion and addition of the F-01 hunk; the previous patched artifact records and all other prior amended files are unchanged. The earlier structural/diagnostic/coverage comparison (zero diagnostic identities, 267/267 assessed requirements covered) therefore remains applicable as preliminary artifact evidence, rather than newly executed validation.

### Owner-executed applied-specification validation — 2026-12-18

The owner supplied the successful console output from the prescribed disposable ordinary Git clone at exact candidate `67eec612a8c439ec11cf04fabed99b289d08efa8`. The command sequence checked out detached HEAD, applied `docs/planning/m3-8-specification.patch` (recorded and independently retrieved patch SHA-256 `337298dba23d7c7bbe9fbe90d6869d6647643aedde7366f93d3ae0421d897f24`), then ran `reqspindle validate` with the actual candidate configuration 0.5. The previously reported installed tool version was v0.5.4; the corrected run did not separately print the version. An earlier linked-worktree attempt was rejected with `GIT_ROOT_INVALID` because that Git layout is unsupported; the ordinary clone replaced that invalid test environment.

Observed output supplied by the owner:

```text
HEAD is now at 67eec61 Update M3.8 amendment digest and reference G1 correction response
Success
ReqSpindle
51 files, 643 artifacts, 0 errors, 0 warnings, 0 infos, 0 waived
Integrity valid, compliance compliant.
Evaluation complete. Diagnostics complete: 0 detected, 0 exported, 0 omitted.
```

The corrected applied specification therefore has successful validation with the actual configuration and an empty diagnostic identity set. This is owner-executed evidence, not an independently repeated product test; definition coverage from the unchanged preliminary graph comparison remains applicable. No product test, implementation verification, approval or independent closure is claimed. Request targeted closure review of F-01/F-02 and the validation evidence only.
