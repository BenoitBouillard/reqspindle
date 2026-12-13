# Feasibility evidence and risks

## Isolated checks executed

Ran `python docs/planning/m4/probe.py` against the design files based on scoped approval tree `67868b1e756a6e12cfe94b705eef3cd0afe5f2df` on Codex Cloud Linux x86_64, Python 3.12.14, jsonschema 4.26.0. The probe imports no product modules and writes only to disposable temporary storage. Graphs and data are synthetic.

| Check | Observed result and limitation |
| --- | --- |
| Iterative descendant sets | 3,000-node chain yielded 4,498,500 unique root/descendant pairs in 5.366 s. A 3-wide, 1,000-layer DAG with complete adjacency between successive layers yielded 4,495,500 in 4.163 s. About 112 kB traced peak inside each probe, excluding constructed graph and Python process overhead. Tracing affects timings. Measures reachability primitive only, with every node assumed assessed. |
| Spool and interruption | Wrote and subsequently counted all 250,000 synthetic relationship lines, 11,889,003 bytes. A separate copy raised an injected BrokenPipeError after the first 65,536 bytes. Measures staging and bounded copy mechanics. No installed CLI transport, OS pipe exit, temporary-storage exhaustion or schema-complete dense matrix exercised. |
| CSV title transport | Python CSV round-trip recovered five exact title values after removing one guard, including a multiline quoted cell and Unicode whitespace/control before a formula marker. Explicit spreadsheet import, full metadata/row layout and browser parity remain unverified. |
| Executable contracts | Draft 2020-12 schema validation and 15 paired positive/negative fixture cases passed offline. This covers new traceability, implementation-ref and coverage/waiver shapes. Cross-output equality and integration contracts require broader fixtures. |

## Checks to resolve before implementation authorization

These checks can use isolated prototypes and fixtures, with findings reviewed alongside the design. Compare against exact oracles and record wall time, peak RSS, resource conditions and all unexecuted assertions. Avoid turning workload calibration into a validity ceiling.

| Risk | Focused next check and decision criterion |
| --- | --- |
| Deep and shared graphs | Compare visit stamps against batched reverse-topological unions on chain, diamond, tree, layered and dense inputs, at realistic near-budget sizes. Require exact approved/covered counts with draft bridge nodes. Keep iterative traversal if within measured runtime/resource budget. Adopt batched unions only if benefit and bounded memory are demonstrated. |
| Large complete exports | Spool real shape-equivalent long titles and dense rows, measure RSS/disk separately, inject ENOSPC, short write and failed flush, and interrupt a real pipe. Require no stdout before successful staging, unsuccessful exit after interruption, full independently parsed output on success and cleanup. |
| Proof and normalized consistency | Build design-level normalized/proof/shard examples for missing, disabled, passed, waived and incomplete usage. Mutate rule, key, reason, ID populations and generation independently. Require a mismatch to fail coherence even without a diagnostic. Check shard split and reconstruction around the existing byte boundaries. |
| Browser filters and canonical output | Exercise a local isolated payload with approved oracle rows, rapid filter changes and lazy shards. Check that results match fact flags, that export includes the last page and that generation or scope changes invalidate pending work. Measure Blob and shard memory in Chrome, then compare JSON/CSV golden bytes across Python and JavaScript for supplementary Unicode and controls. |
| CSV consumption | Run the approved explicit Calc text import and inspect cell types and formulas, including control before marker and multiline input. Confirm code-point key sorting and LF behavior independently. |
| Compatibility | Expand pinned historical and M4 fixtures around exact discriminator precedence, conditional rule/waiver identities and build recovery. Confirm old proof dispatch is read-only and old manifests confer no write authority. |
| Read/write boundaries | Inspect proposed call graph for reuse of trusted root/open/staging primitives. Prototype fault seams solely against disposable roots and verify destination inventory equality on refusal. Native Windows direct validate junction evidence remains an installed-candidate acceptance obligation. |

Owner decisions become necessary if a probe demonstrates that a proposed approach cannot meet the approved capacity or safety behavior without a contract change. Record the observed trade-off and return for approval before changing the contract.
