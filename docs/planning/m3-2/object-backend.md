# Confined object backend and admission budgets

Proposed F38/F39 correction. Read source bytes through the released confined filesystem adapter. Give trusted Git only admitted objects in a private scratch repository.

| Alternative | Disposition |
| --- | --- |
| Released full metadata/object mirror | Preserve for existing commands. Candidate copying would scale with store size and released mirroring refuses promisor metadata. |
| Direct Git against original object directory with sanitized config | Git reopens paths outside the filesystem adapter. Preflight cannot pin arbitrary identities or prevent redirected reads during access. |
| Whole-pack copies, reflinks, hard links and descriptor aliases | Copies may scale with all historical bytes. Reflinks and descriptor aliases lack portable guarantees. Hard links share identity, alter link count and require one volume. |
| External Git library or full reader | Adds runtime/platform dependencies and duplicates reconstruction or filesystem-trust work. |
| Confined loose objects and delta-chain pack slices | Selected for review. A bounded adapter locates and frames compressed entries. Git applies delta instructions and verifies reconstructed objects. |

## Storage and selected reads

1. Authorize ordinary root and physical .git and objects directories through existing safe directory handles. Reject alternates/http-alternates, replacement refs, redirected/unsafe identities and unknown storage extensions. Permit recognized SHA-1/SHA-256 and partial clone metadata with locally available objects. Use ordinary .idx/.pack pairs, ignoring optional acceleration inventories after checking identities. Git sees only private scratch, with its own sanitized config, no source path, filtered environmental variables, replacement objects disabled, no protocols, no lazy fetch, no optional locks, no helpers.
2. Open a loose OID path through pinned parents. Admit regular identity, compressed bytes, inflated header and declared payload size before transfer to scratch. Verify the Git hash of type, size and delivered payload against the requested OID. For packs, enumerate validated pairs in bytewise order and binary-search v1/v2 fanout ranges using confined regular handles. Check header, index/pack trailer correspondence and offset ranges. A full source checksum would reintroduce history-sized I/O. Verify every used entry through framing, verified scratch indexing and expected OID. Detect short reads, cycles and invalid offsets.
3. Follow OFS/REF storage delta dependencies of required objects only. Read zlib frame ends and delta base/result length headers without interpreting copy/insert operations. Bound compressed/inflated frames and all declared intermediate outputs before invoking Git. Rebase OFS distances into the new pack and preserve REF IDs. If a valid REF dependency is in another admitted pack, resolve by the same OID lookup and order the combined slice base-first. Assemble a fresh trailer, run trusted Git index-pack in single-worker mode without external thin-pack fixup, then cat-file and hash-check the requested object. The scratch pack contains only bounded requested entries and storage dependencies. Selected commit parent records never drive traversal.
4. Absence across stable admitted stores is REQUIRED_OBJECT_MISSING, including an unavailable required base. Inability to safely read storage is operational. Recheck source identity and eligibility observations and detect concurrent pack replacement or GC. Limit stdout/stderr and buffers before I/O, reuse a small bounded FIFO by verified OID and evict consumed scratch pack results. Preserve original refs, metadata, worktree and index.

The prototype covers single-pack delta chains, v1/v2 indexes and SHA-256. Cross-pack REF handling, corruption controls, platform handle integration, index projection and full orchestration require further verification. No additional runtime dependency is proposed. A reduced storage/platform scope would require owner arbitration.

## Admission

Preflight all costs of a unit in the order below and commit their costs together. An accepted unit may hit the ceiling exactly. The next unit that would exceed it is rejected before expensive I/O, parser allocation or subprocess start. Return incomplete / LIMIT_EXCEEDED, stable counter name, and last-admitted counts. Counters stay null until their stages are observed.

| Limit | Unit and accumulation |
| --- | --- |
| refs 4,096; snapshots 1,024; resolution_hops 64 | Required names, distinct selected OIDs and per-resolution hops. Recheck uses a second bounded inventory and reports peak of the two, including HEAD resolution. |
| metadata_bytes 64 MiB; pack_pairs 4,096; inventory_entries 100,000 | Charge requested source metadata bytes before reads (including idx search probes, ref/index/ignore inventory, logical tree metadata and recheck). Charge repeat reads. Peak pack inventory bound. Charge each index, worktree or tree record before retention, including rechecks. |
| object_reads 100,000; object_bytes 512 MiB | Charge each authoritative request, even misses/cache hits. Charge each verified logical output by uncompressed length, including repeats and recheck. Admit header size before reading payload. |
| packed_chain_frames 64; packed_work_bytes 512 MiB; slice_bytes 16 MiB; frame_work_bytes 16 MiB | Peak frames, aggregate uncached pack work, peak scratch slice bytes and peak sum of inflated frames and reconstructed outputs per chain. Charge actual uncached compressed reads (including overlap), inflated frames, and twice each declared reconstruction output to cover scratch indexing and retrieval. Bound read chunks and one child request. Cache hits incur no reconstruction charge. Cap verified FIFO at 16 MiB. |
| artifact_files 50,000; artifact_bytes 256 MiB; file_bytes 5 MiB | Charge every logical file evaluation and working-tree recheck read before bytes, also on cache hits. Keep stricter existing per-population limits. file_bytes records the largest admitted config/artifact. |
| parser_events 2,000,000; file_parser_events 100,000; declarations 500,000 | Count YAML events during preflight before constructing nodes and enforce existing depth. Count each inspected declaration slot. Recheck uses hashes and charges no parse work when input identity/content agree. Drop completed parsed files and compare maximum without a retained set of all identifiers. |
| report_bytes 65,536; report_refs 256; report_diagnostics 32 | UTF-8 bytes incl LF and retained rows, checked during restitution. Clipping adjusts output metadata only. Unrepresentable essentials use REPORT_FAILED and constant minimal envelope. |

Memory bounds arise from a single parsed file, admitted compressed/inflated segments, bounded child output and cache eviction. Host/process faults are operational, distinct from trusted-limit refusal. Recorded timings are descriptive. The dense runs justify the extra per-file parser cap and qualify the cost of the earlier skinny fixture. They do not establish worst-case backend performance.
