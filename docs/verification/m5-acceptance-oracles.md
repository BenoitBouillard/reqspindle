# M5 synthetic acceptance scenarios

Draft definitions and oracles. Use fresh copies of three independently versioned local repositories for each mutation. Perform mutations manually or in the test fixture, outside the tool under test. Choose initial full HEAD values from the actual fixture commits. Keep normal tests offline. Use the existing artifact schemas and give every record its required fields. An empty bundle or unused namespace is legal. Setup shorthand in the tables describes records and authored edges.

## Base fixture

Create a directory `demo-integration` adjacent to `demo-system`, `demo-server` and `demo-firmware`. In integration use `reqspindle.yaml`:

```yaml
config_version: "0.4"
context: federated-project
project: Demo controller
sources:
  demo-system: ../demo-system
  demo-server: ../demo-server
  demo-firmware: ../demo-firmware
```

In each repository root use a versioned `reqspindle.yaml`, selecting `engineering/*.yaml`. For example:

```yaml
config_version: "0.4"
context: federated-source
project: Demo system
sources:
  - key: demo-system
    path: .
    namespaces: [SYS, AUX]
    include: [engineering/*.yaml]
```

Use the matching source key and SRV or FW namespace for the other two. Start with the following records. All are approved except FW-TST-001, which is draft. Include ordinary descriptions and test procedures as required by the schema. Set optional policy overrides only for the specified perturbations. As needed to isolate integrity or generation, use the applicable publication policy and assert expected policy diagnostics independently.

| Owner | ID | Authored edges |
| --- | --- | --- |
| demo-system | SYS-REQ-001 | allocated_to SRV-CMP-001 |
| demo-system | SYS-REQ-002 | derives_from SYS-REQ-001 |
| demo-server | SRV-REQ-001 | none |
| demo-server | SRV-CMP-001 | none |
| demo-server | SRV-TST-001 | verifies SYS-REQ-001 and SRV-REQ-001 |
| demo-firmware | FW-REQ-001 | derives_from SYS-REQ-001 |
| demo-firmware | FW-TST-001 | verifies FW-REQ-001 |

Two resolved authored edges generate reciprocal system/server dependencies. Firmware depends on system. For the source-local case, FW-REQ-001 has one external derivation and FW-TST-001 has one observed local verification edge. No incoming counterpart is authored. In the complete graph direct coverage is 2/4, SYS is 1/2, SRV is 1/1 and SYS+SRV is 2/3. SYS-REQ-001 has two approved descendants with 0/2 covered. The source-pair matrix has exactly (demo-system, demo-server) = 1 and (demo-server, demo-server) = 1. Its dimensions list all selected/available source owners as specified, and the draft firmware test contributes zero. The system allocation matrix retains the server component. Then add a draft SYS-REQ-003 verified by SRV-TST-001. The (demo-system, demo-server) pair becomes 2 and the coverage fractions stay unchanged. Assert exact IDs and source keys in addition to counts. A root or source key filter never removes that component from the global fact.

## Missing versus unavailable and validation scope

Use the following mutations separately. For partial runs use the diagnostic and source collection records, including any clipping indicator. A failed parse contributes no trustworthy declarations from that file. Missing external facts are tested even when an operational failure masks invalid-input exit precedence.

| Mutation and context | Expected finding |
| --- | --- |
| Base firmware local; delete its local target FW-REQ-001 | FW-TST-001 target is missing, a local integrity error. |
| Base firmware local; SYS-REQ-001 is outside scope | External, no claim of target existence or federation membership. |
| Complete federation; remove SYS-REQ-001 | Missing target for the remaining references, integrity failure. |
| Incomplete federation; firmware absent, valid server ownership/config, remove SRV-CMP-001 | System's allocation target is unavailable if namespace claims from firmware cannot be inspected. |
| Incomplete federation; firmware config is readable and declares FW but a selected firmware artifact file is invalid, remove SRV-CMP-001 | Definitively missing target in a known fully collected owner, independent of the firmware input failure. |
| Incomplete federation; firmware unavailable, inject SYS duplicate in system | Definite duplicate with both local locations, no authoritative graph or global coverage. |
| Complete empty firmware, with no remaining cross-source references to it | Firmware outcome complete, count 0. This differs from unavailable firmware. |
| Complete federation with both system and firmware claiming SYS | Ownership integrity error even with distinct IDs. Affected resolution cannot pick a winner. |

## Policy and waiver vectors

- Set coverage error only for approved SYS requirements. The cross-source SRV edge directly satisfies SYS-REQ-001, while SYS-REQ-002 still violates. Remove only the SYS target from SRV-TST-001 to produce a second SYS violation under system settings. Vary server settings independently.
- Add an exact owner waiver for SYS-REQ-002 and verify the underlying uncovered fact remains. Copy the same declaration to the server config and verify rejection by namespace ownership. Consult the waiver for SYS-REQ-002 in source-local context and incomplete federation. Its usage is unknown while missing incoming verifies evidence cannot be established. An explicit off setting in valid source-local evaluation gives the existing disabled outcome and known hygiene reason.
- In source-local firmware, use an explicit rule severity to activate allocation checking and add a local component allocation as a witness, then replace it with an external allocation. Expect a determined pass with the local witness and unevaluated with the unresolved endpoint. With explicit activation and no such edge, an exhausted local outgoing set may yield a violation. Under default activation with no local component witness and open context, report unevaluated. Incomplete global collection exposes blocked policy and waiver usage, even if some of those facts were locally observed.

## CLI, generation and publication vectors

Example contexts use `reqspindle validate --project demo-firmware` and `reqspindle validate --project demo-integration --source demo-system` from the common parent. The global validation filter still collects all three sources. Use `reqspindle traceability --project demo-integration --source demo-system --matrix requirement-to-test --format json` and also query `--matrix source-verification`. For source-local ID discovery use `reqspindle next-id --project demo-firmware --type requirement --namespace FW`; with the base includes and records expect FW-REQ-002 regardless of Git history and absent sibling checkouts.

Build with `reqspindle build --project demo-integration --output-dir demo-output --format json`, repeating to fresh destinations. Also build with `--project demo-firmware`. Assert nested-path, offline JavaScript consultation with keyboard access to source filters and non-color-only availability labels. Apply the current execution policy and read source facts from artifacts, server response and portal together.

| Input | Expected generation and gate observation |
| --- | --- |
| Complete valid clean sources at unrelated branches including detached HEAD, compliant under selected policy | Full portal, technically eligible. Human publication gate still requires the separate authorization. |
| Dirty selected server file, `--allow-dirty --require-publishable` | Full local portal if otherwise safe, dirty server provenance, exit 1 with failed requested gate. |
| Inaccessible firmware, `--publication-policy diagnostic_allowed` | Safe diagnostic-only generation where prerequisites hold, validation failure and ineligible even with `--allow-dirty`. `--require-publishable` yields 1 after successful generation. |
| One unresolved HEAD or unknown required cleanliness | Ineligible, explicit unavailable provenance, no fabricated clean state. |
| Bad federation selector, protected output alias or stage verification failure | Generation failure, exit 2, no verified publication payload. |
| Complete valid collection, matching technical gate, missing acceptance or missing authorization, or changed authorized payload | Reject official deployment, retain prior authorized output. |
| Same content and inputs, exact payload verified after acceptance and matching separate authorization | Eligible controlled rehearsal. No live publication during acceptance. |

For portability and determinism, clone the same fixture revisions into a second common parent, use equivalent state and logical configuration and compare canonical results and verified manifest bytes. Use controlled failures for I/O and budget boundaries. Vary effective options and Git provenance separately and inspect what changes. Assert no sensitive or incidental host data in portable outputs. Reuse unchanged historical verification only with a documented applicability and change-impact review. No executable fixture or acceptance result is supplied by these definitions.
