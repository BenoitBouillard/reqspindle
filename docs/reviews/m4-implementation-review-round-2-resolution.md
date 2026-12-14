# ReqSpindle M4 implementation review, Round 2 resolution

This resolution addresses the remaining exact-tag finding in the [Round 2 review](m4-implementation-review-round-2.md) at `686ae989e22cb9ca4377e3703c6c507022455900`. The corrected software and build inputs are frozen at `b5b96907b11fb2dc5dc8e8e4148abc4059146923`.

## Exact-tag form correction

The tag field uses one JSON array of strings for both display and editing. JSON escapes preserve line breaks and control characters through the textarea, and parsing restores each string before it becomes a repeated URL parameter. The field includes a format example and shows how to enter a line break. The form checks the JSON shape and rejects unpaired surrogates before URL encoding can replace them. The existing scope predicate still rejects blank tags, and matching uses exact authored values. This resolves the form submission part of REQ-236/237/239/240 and TST-222/225. [Traceability contract](../architecture/m4-traceability.md)

## Targeted verification

Built and installed the frozen wheel on Debian 13 Linux x86_64 with Python 3.12.14. Typecheck passed, the locked frontend rebuild matched the committed bundle, and all 13 Node tests passed on Node 24.22.3.

Ran `RSP_TAG_FORM=/path/to/installed/reqspindle node test/traceability-smoke.mjs` from `frontend` using Chromium 156.0.8078.79 on a nested loopback mount. The single regression sequence applies the initial form unchanged and then adds, edits and removes individual tags through the editor. It checks the complete tag population, selected requirement IDs and byte-identical JSON and CSV against the installed CLI after every submission. The fixture includes embedded LF, CR and CRLF, tabs, adjacent Unicode whitespace, U+FEFF, Unicode line and paragraph separators, a supplementary Unicode character, quotes and a backslash. A separate submission check rejected malformed JSON, non-array input, non-string entries, empty tags, whitespace-only tags and an unpaired surrogate, with both exports disabled and the prior download cleared. The existing empty-tag link rejection also passed. [Regression driver](../../frontend/test/traceability-round1.mjs)

## Package provenance and evidence reuse

Built both archives from `git archive` of the freeze with `python -m build` and `SOURCE_DATE_EPOCH` set to the commit timestamp. The fresh wheel installation, wheel, sdist and frozen repository agreed on all 44 schema, guide and portal resource paths and bytes. The installed registry resolved each packaged schema ID locally.

| Archive | SHA-256 |
| --- | --- |
| `reqspindle-0.4.0rc1-py3-none-any.whl` | `0a890c45396901ee77b3421e3492790bed93b6f0768d76de9cf51ba7c411769f` |
| `reqspindle-0.4.0rc1.tar.gz` | `2009a8bfe40691c99ef59931675cb795fd94ffba10bcf32a61763716e625c8d3` |

The exact archives and checksum manifest are in this task's shared downloads under `reqspindle-m4-round-3/b5b96907b11fb2dc5dc8e8e4148abc4059146923/`. Round 2 independently reproduced the prior wheel and checked installed resource parity. Its limitation on independently verifying the original historical source archive and log bytes remains on record. This resolution relies on the accepted installed evidence for that revision.

The change is limited to the traceability form, its packaged bundle and the affected browser driver. The approved specification, artifact schemas, Python and CLI, package configuration, engineering artifacts and D11 configuration retain their bytes. Round 2's 48 passing installed Python cases, exact D11 reconciliation at **199/199**, and accepted evidence for URL admission, dialog lifetime, platform behavior, capacity, filesystem exhaustion and spreadsheet import carry forward. The new package resource check binds the changed bundle to this freeze. [Round 2 evidence](m4-implementation-review-round-2.md#regression-evidence-and-provenance)

RSP-TST-009/013/015 remain approved pending separate owner retirement authorization. The corrected candidate is ready for targeted independent Round 3 review. Implementation acceptance, integration, release and publication remain separate decisions.
