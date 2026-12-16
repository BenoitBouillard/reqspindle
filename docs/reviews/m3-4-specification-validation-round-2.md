# M3.4 specification validation, round 2

**Disposition — READY_FOR_INDEPENDENT_SPECIFICATION_REVIEW**

Targeted validation ran on 2026-12-15 against corrected candidate `74db5e28ba58d520cfa6600fbf488cacc2e5147c` (tree `7cf355dac30d5bc692062b5907e1b033c76ab347`) on `work-m3.4`. Local `work-m3.4` was fast-forwarded from `origin/work-m3.4` and both resolved to the candidate. The working tree was clean.

The previously validated candidate was `b9e4380ae67cb618f74eee7c0b55603ec3de9a4e`. Its results are in the [round 1 report](m3-4-specification-validation.md), committed at `48d018b57d12d7560965a9930ab414d7f25bacb5`. This round reviewed the [validation response](m3-4-specification-validation-response.md), the corrected [decisions](../planning/m3-4-decisions.md), [requirements](../requirements/m3-4.yaml) and [acceptance definitions](../../tests/acceptance/m3-4.yaml), and the candidate diff.

F1–F3 are closed in the draft specification, and O1–O3 are incorporated. The proposed amendments to RSP-REQ-246, RSP-REQ-152, RSP-TST-232 and RSP-TST-123 agree with the corrected draft. No new finding requires correction. No artifact was modified or approved.

## Scope of change since round 1

`git diff --name-status b9e4380 74db5e2` shows four changes:

- `docs/planning/m3-4-decisions.md`: modified.
- `docs/requirements/m3-4.yaml`: modified.
- `tests/acceptance/m3-4.yaml`: modified.
- `docs/reviews/m3-4-specification-validation-response.md`: added.

The round 1 report is also present; it is byte-identical to `48d018b`. `git diff --check b9e4380 74db5e2` passed. Relative to main at `0603c31`, the branch adds only M3.4 planning, specification and review files.

## Deterministic validation

The checks used the same environment and installed validator as round 1: macOS 27.2 arm64, Python 3.11.7 and ReqSpindle `0.5.1`. The validator ran in a fresh `git clone --no-local`, checked out detached at the candidate, with an empty `git status --porcelain`.

```sh
reqspindle validate --project . --format json >r2.json 2>r2.err   # at 74db5e2
```

| Result | Round 2 `74db5e2` | Round 1 `b9e4380` |
| --- | --- | --- |
| Exit status, stderr | `0`, empty | `0`, empty |
| Report version, status, integrity | `0.3`, `success`, `valid` | same |
| Policy compliance, evaluation | `compliant`, complete | same |
| Source provenance | `reqspindle`, exact commit, `clean` | same |
| Files, artifacts | 41, 632 | 41, 632 |
| Diagnostics (errors/warnings/infos/waived) | 0/0/0/0; detected 0, exported 0, omitted 0 | same |
| Global coverage | 256/256; excluded: 45 draft, 3 obsolete | same |
| Report SHA-256 | `c3d4f44bea54ea7e9b5262827c94865c01bde30713077f645f03abeab2b0f962` | `c07ed1e9b1d0c3c95241609566594f47245f34f3ab78e88e61a934b11f83dd6e` |

**Diagnostic identities.** Diagnostic identities were compared as (code, artifact ID, location). Both rounds have an empty set, so no diagnostics were introduced or resolved.

**Graph comparison with round 1.** No artifacts were added or removed. Nine records changed, all M3.4 drafts:

- Requirements RSP-REQ-345, 346, 347, 350 and 352.
- Acceptance definitions RSP-TST-325, 326, 327 and 329.

Every other record, including every approved artifact and the canonical RSP-REQ-246, RSP-REQ-152, RSP-TST-232 and RSP-TST-123, is byte-identical in the validator graph.

**Schema conformance.** Both modified bundles still declare `schema_version: '0.1'` and validate against `schemas/artifacts-0.1.schema.json` without errors (jsonschema 4.26.0).

**Relationships and definition coverage.** The M3.4 drafts have 63 typed relationships: the 62 from round 1 plus RSP-REQ-352 `derives_from` RSP-REQ-152. All resolve to non-obsolete targets of the expected kind. RSP-REQ-152 is an approved requirement, and a draft requirement may derive from an approved one. Every requirement from RSP-REQ-345 to RSP-REQ-354 is still verified by at least one acceptance definition from RSP-TST-325 to RSP-TST-332. The requirement-to-test mapping is unchanged from round 1.

**Reused evidence.** The artifact IDs did not change, and local and remote `work-m5.1` are still at `f1ce5da6426ee6fc574b7a34d5a7aa5a235124db`. The round 1 checks of ID uniqueness, M5.1 non-collision and typed relationships for unchanged links therefore remain applicable and were not repeated. The `work-m5.1` specification files contain no reference to an artifact schema 0.3.

## Closure of findings

| Item | Correction reviewed | Result |
| --- | --- | --- |
| F1 | RSP-REQ-345 introduces artifact schema 0.3 for YAML bundles and Markdown front matter. 0.3 keeps the 0.2 authoring capabilities, 0.1, 0.2 and 0.3 are accepted together without rewriting inputs, and the 0.1 and 0.2 contracts are unchanged. RSP-TST-325 covers mixed versions, `implementation_refs` in 0.3, cross-version links and rejection of `documents` in 0.1 and 0.2 inputs. Amendments to RSP-REQ-246 and RSP-TST-232 are proposed. Decision record updated. | Closed in draft |
| F2 | Decision M3.4-03 and RSP-REQ-346 resolve paths relative to the declaring source file, whether a YAML bundle or Markdown front matter. RSP-TST-325 includes a decision record authored in Markdown front matter. | Closed in draft |
| F3 | RSP-REQ-352 sends shared-header search to a dedicated results page, separate from the artifact catalogue, with All (default), Artifacts and Documents filters. It retains safe query encoding and no persistent storage, keeps the artifact catalogue unchanged and derives from RSP-REQ-152. RSP-TST-329 exercises the header entry and destination. Amendments to RSP-REQ-152 and RSP-TST-123 are proposed. RSP-REQ-069 and RSP-REQ-162 are correctly left unchanged. | Closed in draft |
| O1 | RSP-REQ-347, RSP-TST-326 and decision M3.4-10 make ordinary invalid-reference warnings fixed-severity and non-configurable. RSP-TST-326 checks that policy configuration cannot make them blocking. Security, malformed-field and operational failures keep their existing semantics. | Incorporated |
| O2 | RSP-REQ-350 and RSP-TST-326 name the requirement-to-test and requirement-to-allocation matrices and coverage explicitly. | Incorporated |
| O3 | RSP-TST-327 checks keyboard operation, visible focus and accessible names for the catalogue list and tree controls, the table of contents and section links, against the existing portal accessibility criteria. | Incorporated |

The owner's acceptance of these resolutions is recorded in the decision record and the response. Under the response's own terms, it is functional direction, not approval of the exact amendment wording.

## Consistency of the proposed amendments

The four amendments are documented as proposals in the response. Their canonical records are unchanged, as the graph comparison confirms.

- **RSP-REQ-246.** Accepting 0.1, 0.2 and 0.3, and supported single-artifact Markdown front matter, without rewriting inputs and with unchanged 0.1 and 0.2 contracts matches RSP-REQ-345. RSP-REQ-005 does not enumerate versions, so it correctly needs no amendment. The next-id contract (`m3-2-next-id.md`, RSP-REQ-208) refers to "supported artifact envelopes", so the new version needs no amendment there. The proposed RSP-TST-232 exercises next-id across the mixed collection.
- **RSP-TST-232.** Covers all three versions, cross-linking, rejection of `documents` in 0.1 and 0.2 and the existing invalid variants. It keeps the M4 fixture-oracle step and its historical obligations, and does not rewrite historical evidence.
- **RSP-REQ-152.** The separate global results page, preserved query encoding, absence of storage and the reference to RSP-REQ-352 match the corrected RSP-REQ-352. Approved RSP-REQ-067 (Hybrid navigation), which requires "a unified catalogue and global search", does not tie global search to the catalogue and needs no amendment.
- **RSP-TST-123.** Keeps the existing steps, encoding and storage checks, and requires artifact results to agree with direct catalogue search. TST-329 remains the specific check for document search.

## Non-blocking observations

- **R2-O1 — Joint approval required.** Until renewed approval, the approved RSP-REQ-152 ("navigate to the unified catalogue") and RSP-REQ-246 (0.1 and 0.2 only) differ from the corrected drafts RSP-REQ-352 and RSP-REQ-345. The proposed RSP-REQ-152 text also refers to the draft RSP-REQ-352. Approve the M3.4 requirements and the four amendments together, so that no approved artifact refers to a draft obligation. This follows the response's own statement and needs no change.
- **R2-O2 — Wording in proposed RSP-TST-232.** "Exercise 0.1 implementation_refs, 0.1 and 0.2 documents" means invalid variants; the expected outcome makes this clear. Optional wording: "invalid 0.1 implementation_refs and invalid 0.1/0.2 documents". Not required.
- **R2-O3 — Points for detailed design.** Detailed design should name the output contracts whose versions change under RSP-REQ-297. It should also address reconciling `work-m5.1` with artifact schema 0.3 when that branch resumes. Both are already listed as design or review obligations in the response.

## Verification limitations

- Installed v0.5.1 does not implement artifact schema 0.3 or `documents`. Validation covers only the draft artifacts, not the proposed format, diagnostics or examples. As instructed, no schema 0.3 implementation was attempted.
- No software tests or browser checks ran, in line with the verification execution policy for the requirements phase.
- The four proposed amendments exist only as text in the response. The validator cannot check them structurally; they were reviewed for semantic consistency.
- Coverage is by definition only; no implementation or execution evidence exists or is claimed.
- This deterministic validation does not replace the independent specification review or the owner's renewed specification approval.
