# M2 functional decision register

Human choices recorded during functional definition on 9 December 2026; this is not approval of the drafted requirements or schemas. Base: d8f3142b5dfd02ff438dda97a3a7fc47fa9879c7.

| Decision | Choice |
|---|---|
| M2-D01 | Adaptable engineering process with mandatory invariants |
| M2-D02 | Nonblocking guidance by default |
| M2-D03 | Global and per-status severity |
| M2-D04 | Contextual default activation; explicit override bypasses context |
| M2-D05 | Non-obsolete linked artifacts eligible |
| M2-D06 | Exact justified Git-versioned waivers |
| M2-D07 | Individual issues and aggregate policy counts |
| M2-D08 | rules, policies, validate commands |
| M2-D09 | Compliance independent of severity |
| M2-D10 | Complete graph available despite policy errors |
| M2-D11 | Backward-compatible inputs only |
| M2-D12 | Artifact schema 0.1 unchanged |
| M2-D13 | One invariant and fifteen policies |
| M2-D14 | Stable identity waiver validity |
| M2-D15 | One diagnostic per cyclic strongly connected component |
| M2-D16 | Intrinsic applicability, severity, context, evaluation, waiver |
| M2-D17 | Truncation independent of validation outcome |

See [rule catalogue](../architecture/m2-rules.md), [policy contract](../architecture/m2-policies.md), [CLI](../architecture/m2-cli.md), [report](../architecture/m2-report.md). M4 coverage and test authoring, M5 multi-source, M7 evidence and M8 impact remain deferred. BR-015 remains open pending authoring feedback and M4. M3 publication gating is separate from availability of an integrity-valid graph.

Draft choices requiring independent review: witness tie-break, limits for graph size and waivers, exact schema cross-field constraints, unused waiver reason precedence, discovery command provenance, report completion semantics, M1 contract supersession. No implementation authorized.
