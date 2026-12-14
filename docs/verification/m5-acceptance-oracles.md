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

## Traceability restitution correction vectors

Run TST-288 against all rows of the [restitution table](../architecture/m5-federation.md#cli-traceability-restitution). Assert exact exit class, which channel contains bytes, one complete rendition where applicable, the context and outcome, and independently available projection and coverage fields. Use JSON and CSV for wire assertions and check corresponding text states on representative success and qualified failure.

| Scenario | Expected check |
| --- | --- |
| Valid standalone and valid global graph, each with a blocking policy | Exit 0, one authoritative result, stderr empty. Also select a valid facet yielding zero requirement rows and distinguish the complete empty result from unavailable. |
| Standalone malformed invocation, invalid project configuration and missing supported ID in separate runs | Exit 2, 1 and 1 respectively, stdout empty and sanitized stderr. A standalone checkout I/O failure exits 2 with no result. |
| Base firmware local, ordinary query and then explicit coverage or source-pair matrix | Ordinary query exits 0 with observed FW relationship and unavailable global coverage. Explicit authoritative requests exit 1 with complete qualified stdout and empty stderr. |
| Base firmware local, select SYS-REQ-001 and then FW-REQ-099 | External selector yields exit 1 and qualified unavailable stdout. Definitely absent own selector yields exit 1 and empty stdout with sanitized stderr. |
| Incomplete federation with malformed firmware artifact, then absent firmware checkout, then absence plus independently malformed server input | Qualified stdout with unavailable authoritative fields and empty stderr; exit 1, 2 and 2 respectively. Repeat with all sources inaccessible after a valid federation selector to verify qualified output with unavailable observations. |
| Rejected source-local engineering input, and validly collected global input with a duplicate ID | Exit 1 and no export. Assert the matching stderr classification. |
| Controlled failure before output and controlled interruption after a prefix during qualified failure delivery | Exit 2 where deliverable. First case has empty stdout. Second may have a prefix, which must be rejected even if the exit matches a valid operational collection failure. Stderr reports the sanitized failure where available. No fallback rendition. |

For TST-271, from the common parent run `reqspindle traceability --project demo-integration --id SRV-TST-001 --format json`. Assert exactly SYS-REQ-001 and SRV-REQ-001 and both links to the selected test. Then append `--source demo-system` and assert exact selector disclosure and retention of the cross-source test target for SYS-REQ-001.

## Source-local intrinsic precedence

In the base firmware source with its external `derives_from` edge, set `APPROVED_REQUIREMENT_FROM_UNAPPROVED` off. With FW-REQ-001 approved, the target-side non-obsolete prerequisite is unknown, so the candidate is unevaluated. Change the source requirement to draft and expect not_applicable because the source-side approved prerequisite is false. Restore approved and set `ACTIVE_ARTIFACT_REFERENCES_OBSOLETE` off. Its intrinsic prerequisite is known true and the candidate is disabled despite the unknown target status. Activate that rule and expect an unevaluated condition. Supplying the target in a complete federated run gives the released lifecycle outcome using its actual status.

## Source-local portal authorization vectors

Use committed file templates `https://system.example.invalid/engineering/blob/{revision}/{path}` and `https://server.example.invalid/service/src/{revision}/{path}`, companion revision templates on those same distinct hosts, and no templates in firmware. Where routes reference another artifact, assert that the destination detail uses its own source template, full observed HEAD and safely encoded logical path, including a space and non-ASCII path segment. A dirty source still labels its link as committed provenance. Put an unsafe template in one applicable source configuration or a source-link template in the federation's portal settings and verify build option rejection. Distinct local presentation values must yield to the federation presentation in a global build while applying in their own local builds.

Place valid PNGs with distinct contents at `engineering/media/system.png` and `engineering/media/server.png` in both system and server. In each source allow only its own named image via its `portal.resources.include`. Reference both images from a Markdown artifact in each repository's `engineering` directory. Assert that equal relative names in the other repository grant no authorization. Verify each authorized payload's bytes and logical origin. Also check firmware with a reference and no allowlist, and an escaping parent-directory traversal that would reach a sibling repository. Both render inert with the applicable diagnostic and no escaped read. A federation-level resources setting fails build configuration validation. Shared resource and output budgets remain applicable.

## Publication identity vectors

Use the same selected sources and effective options with integration config (a) outside Git, (b) untracked in an integration repository and (c) tracked and committed in that integration repository. The integration repository itself never enters the declared collection. Record the exact SHA-256 of the bytes read at build and match it to the authorized configuration in each case. Modify only a comment, keeping all collected sources clean and the portable semantic generation and payload unchanged. Rehearse authorization against the original digest and expect denial each time. Verify that a newly accepted baseline and separately authorized matching digest and payload allow the controlled rehearsal. The integration checkout's commit, presence or path cannot substitute for the exact config digest.
