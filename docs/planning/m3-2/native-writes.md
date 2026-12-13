# Native write protocol

Proposed F40 correction. Preserve observed-state concurrency, single-file publication and stop-and-retain semantics.

Preflight every fixed output and all ancestor identities before mutation. Keep the approved path chain, final file content/identity (or reliable absence) and exact manifest bytes/identity. Re-establish those observations immediately before each guide publication, including force, and again for the manifest with the installed guide hash. Detect same-length edits and replaced identities. Use a private fresh sibling for managed replacement. Never write into a shared target inode. Keep earlier successes. Interruption after guide publication leaves the old fingerprint, so an actual later invocation classifies that guide as modified. The check precedes the mutation and does not guarantee detection of an intervening race.

## POSIX

Walk directory-relative no-follow handles and compare device/inode at every level. Re-walk the authorized named path before mutation; a pinned descriptor alone can reference a relocated ancestor. Create new outputs with anchored O_CREAT|O_EXCL|O_NOFOLLOW. For existing guides write and flush a private sibling, then use os.replace with directory descriptors after final recheck. For a missing managed guide, publish a staged regular file with a no-clobber directory-relative hard link where supported and remove the private name. A symlink appearing after recheck is exchanged by rename as a directory entry without being followed. Read back the installed identity. Linux seam evidence covers creation, replacement, stale ancestor and hard-link boundaries; Linux staged-absence publication was also demonstrated. The macOS backend remains unexecuted.

## Windows

Extend existing CreateFileW reparse-aware handles. Start at the authorized volume root, open each ancestor with FILE_FLAG_OPEN_REPARSE_POINT and FILE_FLAG_BACKUP_SEMANTICS, reject all reparse points, capture volume/file identity and keep ancestor handles open without FILE_SHARE_DELETE. Re-walk from the volume and compare identities before mutation. Reject unsafe paths, device spellings and ambiguous redirects. Use CREATE_NEW with no-follow flags for exclusive creation and private staged siblings. Flush/close staged writes. Observe old content through reparse-aware regular-file handles. Release an observation handle that denies delete immediately before MoveFileExW while retaining ancestor pins. Use single-volume same-directory MoveFileExW, with REPLACE_EXISTING only for an authorized existing target, and no copy fallback. A sharing violation is operational. Reopen and verify installed identity/hash before updating the manifest. This sequence needs native proof that directory pinning, file sharing, reparse checks and rename interoperate as designed.

This environment has no native Windows or macOS executor. Native Windows tests must cover reparse points, shared identities, collisions, sharing violations, ancestor rename attempts and actual interruption. The Linux probe establishes neither Windows nor macOS behavior. The owner accepted Linux feasibility for plan approval. Native mechanism feasibility and conformity evidence remain mandatory before implementation acceptance. Changes to approved platform support or safety guarantees still require owner arbitration.


The [native probe](evidence/revision-3/native.py) runs the actual POSIX stage/link/cleanup sequence and provides a Windows CREATE_NEW/MoveFileExW sharing, hard-link, no-clobber and reparse probe. It was executed only on Linux. Run the native probes on macOS and Windows during implementation and verify conformity with the implementation candidate before acceptance. Native reparse fixture setup failure is incomplete evidence.


## Final native campaign

[Named probe suite](evidence/revision-4/native.py) and [launcher](evidence/revision-4/run-native.py) use the accepted wheel. Expected mechanism results are independent of workflow status.

| Mechanism | Probe and expected result | Observed |
| --- | --- | --- |
| Authorized source pair and replacement recheck | source_regular_pair_and_recheck reads a real generated pair using pinned ancestors. A controlled replacement changes only the target identity/content. Windows must refuse replacement while its source observation handle denies share-delete. | Linux passed. Windows/macOS unexecuted. |
| Source symlink and junction | source_symlink and Windows source_junction reject redirected object roots without reading the target. | Linux symlink passed. Native junction and symlink results unavailable. |
| Creation, replacement, hard links and ancestor movement | Linux/macOS native_exclusive_replace_hardlink_relocation rejects overwrite on exclusive open, replaces only the guide and detects a relocated directory. Windows native_create_replace_missing_hardlink_pinning_reparse checks CREATE_NEW, sharing, replacement, sibling byte preservation, denied ancestor rename and reparse refusal. | Linux passed. Windows/macOS unexecuted. |
| Missing publication | native_missing_and_no_clobber uses staged link and removes private names. Windows runs native no-replace move with an existing and a missing target. | Linux passed. Windows/macOS unexecuted. |
| Guide and manifest interference | observed_guide_interference and observed_manifest_interference refuse and preserve the conflicting bytes as well as the unaffected file. | Both Linux oracles passed. Windows/macOS unexecuted. |
| Interruption and later invocation | guide_readback_after_process_interruption exits a real child between guide and manifest operations. A separate ordinary invocation preserves the modified guide and old manifest, then a force invocation records only the updated entry. Other guides and the hard-linked sibling retain exact bytes. | Linux exit sequence 73/1/0 passed. Windows/macOS unexecuted. |

The manual-only GitHub workflow was pushed at the exact designated revision and the workflow file was visible on work-m3.2. Both the workflow lookup and direct dispatch returned HTTP 404. GitHub's registered workflow list omitted it and the exact-SHA run count was zero. Registering a new manual workflow on main or altering an existing permanent workflow was outside the authorized boundary. Native status is **unexecuted**, with no failed or skipped native mechanism result. See the [API transcript](evidence/revision-4/native-dispatch.txt).
