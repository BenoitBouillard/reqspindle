# Native write protocol

Proposed F40 correction. Preserve observed-state concurrency, single-file publication and stop-and-retain semantics.

Preflight every fixed output and all ancestor identities before mutation. Keep the approved path chain, final file content/identity (or reliable absence) and exact manifest bytes/identity. Re-establish those observations immediately before each guide publication, including force, and again for the manifest with the installed guide hash. Detect same-length edits and replaced identities. Use a private fresh sibling for managed replacement. Never write into a shared target inode. Keep earlier successes. Interruption after guide publication leaves the old fingerprint, so an actual later invocation classifies that guide as modified. The check precedes the mutation and does not guarantee detection of an intervening race.

## POSIX

Walk directory-relative no-follow handles and compare device/inode at every level. Re-walk the authorized named path before mutation; a pinned descriptor alone can reference a relocated ancestor. Create new outputs with anchored O_CREAT|O_EXCL|O_NOFOLLOW. For existing guides write and flush a private sibling, then use os.replace with directory descriptors after final recheck. For a missing managed guide, publish a staged regular file with a no-clobber directory-relative hard link where supported and remove the private name. A symlink appearing after recheck is exchanged by rename as a directory entry without being followed. Read back the installed identity. Linux seam evidence covers creation, replacement, stale ancestor and hard-link boundaries; the staged-absence publication and macOS backend remain untested.

## Windows

Extend existing CreateFileW reparse-aware handles. Start at the authorized volume root, open each ancestor with FILE_FLAG_OPEN_REPARSE_POINT and FILE_FLAG_BACKUP_SEMANTICS, reject all reparse points, capture volume/file identity and keep ancestor handles open without FILE_SHARE_DELETE. Re-walk from the volume and compare identities before mutation. Reject unsafe paths, device spellings and ambiguous redirects. Use CREATE_NEW with no-follow flags for exclusive creation and private staged siblings. Flush/close staged writes. Observe old content through reparse-aware regular-file handles. Release an observation handle that denies delete immediately before MoveFileExW while retaining ancestor pins. Use single-volume same-directory MoveFileExW, with REPLACE_EXISTING only for an authorized existing target, and no copy fallback. A sharing violation is operational. Reopen and verify installed identity/hash before updating the manifest. This sequence needs native proof that directory pinning, file sharing, reparse checks and rename interoperate as designed.

This environment has no native Windows or macOS executor. Native Windows tests must cover reparse points, shared identities, collisions, sharing violations, ancestor rename attempts and actual interruption. The Linux probe establishes neither Windows nor macOS behavior. Resolve native mechanism evidence before owner plan approval or seek explicit owner arbitration if an approved platform/guarantee has to change.


The [native probe](evidence/revision-3/native.py) runs the actual POSIX stage/link/cleanup sequence and provides a Windows CREATE_NEW/MoveFileExW sharing, hard-link, no-clobber and reparse probe. It was executed only on Linux. Use a native macOS and Windows test host with the accepted wheel before plan approval. Native reparse fixture setup failure is incomplete evidence.
