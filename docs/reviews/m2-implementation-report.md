# ReqSpindle M2 implementation report

This report records the original implementation candidate. The independent review and subsequent verification updates are recorded separately. [Review follow-up](m2-implementation-review-follow-up.md)

The installed M2 implementation was verified at **4853cda2ebc1bcd4709155afc560a7766eb4a025** on implementation/m2. The branch starts at the human approval commit **89abf536445519a42f1953e254b08b60292765bb**. The branch head adds evidence and changes the manual CI dispatch default to exclude macOS. Its executable and automatic Linux/Windows matrix match the tested candidate. Implementation review and owner acceptance remain separate decisions.

Package 0.2.0 accepts artifacts 0.1 and configurations 0.1 and 0.2. It emits validation report 0.2 and rules and policies discovery reports 0.1. The local candidate wheel has SHA-256 **c7051adf962ec8e99151e0d0ce873cad8774036261541dbb85ca47df078bd133**. The local test environment was Linux 6.18.64 x86-64, CPython 3.12.14, Git 2.56.1 and pytest 9.2.0. [Local JUnit](../verification/m2/evidence/linux-4853cda.junit.xml) · [CI wheels and evidence](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846)

## Work packages

| Package | Implementation and observed gate |
| --- | --- |
| WP1 | 1134890 established the evaluation-state interface, offline registry and versioned harness. The pinned M1 wheel returned 79 passed and one Windows-only skip. The seven stage-double cases passed on the WP1 wheel. The [transition inventory](../verification/m2/m1-test-transition.md) covers all 80 historical node IDs, including parametrizations and platform conditions. |
| WP2 | 1f640f3 implemented the 43-entry catalogue and shared config-only resolver. The installed-wheel gate returned 13 passed, including expected metadata, version precedence, exact IDs, config isolation and atomic rejection. |
| WP3 | 3074a52 implemented the discovery gate, structural facts and iterative cycle groups with canonical witnesses. The installed-wheel gate returned 59 passed across the then-current M2 checks and historical unit checks. The shared stage gate therefore ran before WP4. |
| WP4 | 8109c88 implemented candidate populations, precedence, typed exact waivers and hygiene. The installed-wheel gate returned 24 passed, including interruption during hygiene with an already committed policy detection. |
| WP5 | 435c19c implemented exact bounded diagnostic restitution, canonical encoding and one-attempt transport recovery. The gate returned 38 passed. Evaluation interruption produced a normal incomplete failure. Selection, encoding and zero-progress write faults independently produced recovery reports. Short-write, flush and failed recovery probes verified exit 2 without a second output document. |
| WP6 | 0ad7c22 integrated the three public commands and installed-wheel regressions. The local installed suite returned 118 passed and one Windows-only skip. The loopback check passed in an environment that permits loopback sockets. |
| WP7 | 2c042cd, 1660e09 and 4853cda added the matrix, resource generator, byte comparator and expanded acceptance oracles. The pinned local candidate returned 639 passed and one Windows-only skip. Approved procedure definitions, requirements and normative schemas compare byte-for-byte against the approval tree. The traceability check matched exactly 24 requirements, 15 procedures and 31 approved links. [Implementation traceability](../verification/m2/traceability.md) |

## Acceptance procedure results

| Procedure | Observed result and evidence |
| --- | --- |
| RSP-TST-019 | Installed self-validation succeeded on the candidate across Linux and Windows. An ordinary local clone at 1660e09266bd16a9399378ab29540185bea3f365 produced 141 artifacts from 16 files with no errors and 57 nonblocking warnings. The local oracle verified an unrelated standalone requirement, origin context and the approved-to-draft and active-to-obsolete lifecycle outcomes. Equivalent config 0.1 and 0.2 inputs resolved the same policy settings and results. [Installed standalone probes](../verification/m2/evidence/installed-contract-cases.json) |
| RSP-TST-020 | Installed rules ran without a project or a Git executable on PATH. The catalogue had 43 sorted entries and the approved metadata and defaults. JSON, text, help and argument rejection probes passed. |
| RSP-TST-021 | Config-only discovery resolved precedence and reported identical settings and full waivers to validation. A file-open spy observed only reqspindle.yaml. Git probes and artifact enumeration were guarded. Missing config, unsupported versions, malformed settings and inert status cases were exercised. |
| RSP-TST-022 | All ten completeness rules were checked over four statuses and absent, present, eligible-linked, obsolete-linked and explicitly activated contexts. The origin oracle distinguished derivation satisfaction from default use-case activation. |
| RSP-TST-023 | The lifecycle matrix crossed all nine relationship kinds with source and target statuses and explicit severity. It checked non-overridable intrinsic applicability and exact unwaived severity subtotals. |
| RSP-TST-024 | The SCC oracle checked deterministic least-ID primary location, shortest lexicographic witness, disjoint groups, external dependents, obsolete requirements, self-links and deep DAGs. Resource runs covered a 5,000-member SCC and 1,001 distinct groups. |
| RSP-TST-025 | Exact artifact and edge waivers preserved original severity and rationale. Cases moved paths, changed severity, fixed and restored a violation, and dropped a long rationale from the diagnostic under the output budget while preserving the declaration. |
| RSP-TST-026 | The shared resolver rejected duplicate identities, forbidden rules, incompatible IDs and endpoints, blank rationale and forbidden fields. A compatible foreign declaration resolved without existence checks. Both public commands used the resolver. |
| RSP-TST-027 | Hygiene checks exercised missing source, absent target, absent edge, intrinsic exclusion, disabled rule, absent context, satisfied condition and a matched violation. Missing prerequisites took precedence over disabled settings. |
| RSP-TST-028 | Installed compliant, policy-blocking and waived fixtures checked graph availability and process status. Evaluation and restitution interruptions were tested separately. The former retained established facts and hid incomplete rows. The latter preserved completed rows and recovered once on zero confirmed output. |
| RSP-TST-029 | Independent checks verified all 15 result rows, the five-way populations, severity arithmetic, graph ownership and reverse-index joins, waiver identities and settings across commands. Mutation tests rejected inconsistent state, counts and graph gates. |
| RSP-TST-030 | The installed registry loaded all seven schemas without network retrieval. Full and clipped cycle envelopes, illegal primary locations, incompatible results, config-version precedence and forbidden legacy flags were checked. The historical ApiScale wheel retained its project name, while both M2 successors returned null configuration identity. [Historical ApiScale result](../verification/m2/evidence/apiscale-m1.json) · [Supplemental probes](../verification/m2/evidence/supplemental-local.json) |
| RSP-TST-031 | Selection passed count boundaries at 999, 1000 and 1001, escaped UTF-8 item limits and exact array limits at 16 MiB ± 1 byte. Cases checked non-refilling reduction, omission of an unrepresentable blocking error, retained full graph and exact counters, and permanent stop after cumulative overflow. |
| RSP-TST-032 | Full-scale resources and input boundaries were measured. Mocked and integrated faults covered disallowed selections, coded read failures after invalidity, SCC detail interruption, hygiene interruption, restitution recovery and a real POSIX closed pipe. M1 loopback and repository snapshot regressions passed on applicable runners. |
| RSP-TST-033 | The comparison job verified byte-identical rules, policies and five validation scenarios across six runner targets with equivalent Git facts. Local probes verified a Unicode path across two equivalent roots and rejection of a non-ASCII artifact ID. macOS remains excluded under the owner’s direction. [Byte comparator](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148498185464) |

## CI and M1 integration follow-up

| Runner image and version | Python | Installed tests | Job and artifact |
| --- | --- | --- | --- |
| ubuntu-26.04, 20261129.15.1 | 3.11.18 | 639 passed, 1 skipped | [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148497223038) · [Artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16311807213) |
| ubuntu-26.04, 20261207.23.1 | 3.12.16 | 639 passed, 1 skipped | [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148497223284) · [Artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16311007914) |
| ubuntu-26.04, 20261129.15.1 | 3.13.18 | 639 passed, 1 skipped | [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148497223112) · [Artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16311862173) |
| ubuntu-26.04, 20261129.15.1 | 3.14.10 | 639 passed, 1 skipped | [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148497223131) · [Artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16312111192) |
| windows-2025-vs2026, 20261129.326.1 | 3.11.9 | 636 passed, 4 skipped | [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148497222878) · [Artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16309184060) |
| windows-2025-vs2026, 20261207.335.1 | 3.14.10 | 636 passed, 4 skipped | [Job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148497223070) · [Artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16309279083) |
| macos-latest | 3.11 and 3.14 | Owner-authorized exclusion. Both targets remain unverified. | Manual workflow dispatch retains an explicit opt-in. |

The Linux jobs skipped the Windows junction test. The Windows jobs skipped the POSIX closed-pipe and FIFO cases and the two mode-bit unreadability cases. All six executed jobs succeeded, including installed repository self-validation. The downstream comparator succeeded. Artifacts include wheels, JUnit, raw JSON and runner and fixture metadata. [Comparison artifact](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16311472294) · [CI log excerpts and artifact digests](../verification/m2/evidence/ci-4853cda.json)

For the pinned M1 integration merge 9ca1044127267f5a22b1f3f6b53bb98fd48f2374, the prior six Linux/Windows successes remain historical evidence. The macOS 3.14 retry was queued and later cancelled. GitHub rejected the macOS 3.11 retry while the 3.14 attempt was active. The owner directed that macOS be disabled for the present M2 verification. Both integration macOS results remain unverified. [Historical CI run](https://github.com/BenoitBouillard/reqspindle/actions/runs/48340558587) · [Pinned M1 local result](../verification/m2/m1-historical-linux.md)

## Resource measurements

The first complete local dense run used the wheel built from 2c042cd7bc9d85ce8c5b4b3a5337e69d6185134d. Runtime source, schema and build configuration match the pinned candidate. The DAG had 2,002 requirements, 2,002,225 resolved edges and 18 artifact bundles totaling 88,834,364 input bytes including config. It exited 0 with valid integrity, 172,909,561 stdout bytes, the full graph and zero diagnostics. Wall time was 591.13 s, CPU time 585.50 s and peak child RSS 1,778,804 KiB. [Dense local raw measurement](../verification/m2/evidence/dense-local.jsonl) · [Exact bytes and reverse joins](../verification/m2/evidence/dense-reverse-joins.json) · [Full schema validation](../verification/m2/evidence/dense-schema.json)

The independent dense schema oracle used exact tuple-set equality for the reverse-reference uniqueness keyword to avoid pairwise comparisons. It evaluated the same approved schema and checked every reference. The pinned candidate’s dedicated Ubuntu 26.04 CI job also completed all 13 resource cases, including the dense DAG, with fixture assertions enabled. The full dense fixture was run once in each environment because each execution took several minutes. The smaller fixtures have four local observations per case. [Resource job](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/job/148497222312) · [Raw CI resource results](https://github.com/BenoitBouillard/reqspindle/actions/runs/48358216846/artifacts/16312641561)

The following rows summarize four local measurements per case on the pinned candidate. The first run used the freshly generated fixture and the three repeats reused it. The CLI ran in a separate process, redirected stdout outside the project, and measured child RSS with Linux wait4. Input bytes include configuration. The exact-depth fixture contains a deliberately unsupported envelope key, so passing the depth gate exposes the later schema diagnostic. At depth 51 the parser rejects the document before that check. [Raw measurements](../verification/m2/evidence/resource-repeats-local.jsonl)

| Case | Input bytes | Exit and integrity | Wall range, s | Max RSS, KiB | Stdout bytes |
| --- | ---: | --- | ---: | ---: | ---: |
| 10,000 files | 1,329,151 | 0 / valid | 12.88–17.16 | 43,336 | 1,948,192 |
| 10,001 files | 1,329,285 | 1 / not evaluated | 2.23–6.70 | 27,372 | 7,481 |
| 5,000-member cycle | 808,184 | 1 / invalid | 5.23–6.11 | 79,104 | 72,759 |
| 5,000-node DAG | 808,122 | 0 / valid | 5.49–6.09 | 79,528 | 1,481,090 |
| YAML depth 50 | 388 | 1 / invalid | 0.16–0.19 | 21,944 | 7,500 |
| YAML depth 51 | 390 | 1 / not evaluated | 0.15–0.19 | 21,900 | 7,497 |
| 5 MiB file | 5,243,029 | 0 / valid | 0.21–0.25 | 41,928 | 5,253,110 |
| 5 MiB plus one | 5,243,030 | 1 / not evaluated | 0.17–0.19 | 25,856 | 7,487 |
| 1,001 cyclic groups | 322,508 | 1 / invalid | 2.28–2.52 | 45,236 | 803,267 |
| Long config and waiver | 5,000,435 | 0 / valid | 1.73–2.03 | 40,996 | 5,010,856 |
| 100 MiB total | 104,857,600 | 0 / valid | 1.11–1.40 | 344,108 | 104,868,787 |
| 100 MiB plus one | 104,857,601 | 1 / not evaluated | 0.73–0.84 | 134,124 | 7,497 |

The initial file-count measurements ran during Git’s background maintenance and returned GIT_INSPECTION_FAILED. The generator now disables its own background maintenance before running the validator. It preserves the product’s fail-closed behavior on changing Git metadata. Four corrected runs succeeded at 10,000 files and returned INPUT_COUNT_LIMIT with zero collected artifacts at 10,001. These runs demonstrate the approved file-count boundary.

## Implementation choices and remaining risks

- The diagnostic ledger supplies exact counts when the coordinator freezes the snapshot. One ledger append is the detection commit. Structural and SCC facts are recorded separately so they survive a failure before a diagnostic is complete.
- The graph evaluator uses iterative Kosaraju and reverse breadth-first distances for the witness. The reporter sorts committed diagnostics before reducing detail and retains the graph on a normal completed policy-only failure. Discovery gates artifact collection reads. Git still inspects its confined projection before that gate to establish provenance.
- Restitution assembles canonical UTF-8 before delivery and uses an unbuffered writer to observe accepted byte counts. Whole-envelope serialization contributes to peak memory on large valid graphs. The approved contract specifies input and diagnostic limits and has no whole-envelope cap or elapsed-time threshold.
- Compatibility checks retained the M1 YAML parser. A trial of libyaml exposed scalar API and YAML directive behavior differences. Keeping the original parser preserves compatibility and leaves dense runtime performance for future profiling. The local and CI observations establish the scope of the measured dense behavior. Capacity beyond those fixtures remains unverified.
- The owner authorized disabling macOS while GitHub runner availability is impaired. The report records six successful targets, the cancelled historical macOS jobs and the missing M2 macOS results separately. The cross-platform byte comparison covers the six executed targets. Windows-specific skips were limited to POSIX-only probes.

## Recommendation

**READY_FOR_INDEPENDENT_IMPLEMENTATION_REVIEW**
