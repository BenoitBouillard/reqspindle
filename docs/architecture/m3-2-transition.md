# M3.2 explicit transition from v0.3.1

Draft M3.2 normative proposal; effective only after explicit owner approval. Accepted v0.3.1 contracts remain unchanged except for the explicit successor obligations in [transition](m3-2-transition.md).

Accepted baseline 5d34895ddcc8baf87bba279481fd09f6034d6b5f remains historical. After explicit M3.2 approval, only the following runtime obligations change; all unlisted obligations remain in force.

| Previous contract | Successor obligation and acceptance boundary |
|---|---|
| M1 local-input discovery; REQ-003; M1/M2 NO_ARTIFACTS rejection | REQ-203: successful discovery of zero eligible files is complete empty collection. Failed discovery, unsafe paths, unreadable files, invalid config and unresolved validate/build HEAD retain prior classifications. |
| data-model.md, artifacts-0.1.schema.json minItems: 1 | REQ-204/214: relax YAML cardinality to zero, retain explicit artifacts sequence and all other strict input rules; Markdown exactly one artifact unchanged. Update runtime schema only during implementation. |
| M2 report REQ-056–064 and report 0.2 | Empty graph has authoritative zero nodes/edges and counts, normal applicable policy evaluation including waiver hygiene; policy errors may still block success. No graph for unavailable collection. Keep report version and diagnostic vocabulary; retain NO_ARTIFACTS historical inactive entry and 43-entry catalogue identity, never repurpose. Verify schema/consumer compatibility. |
| M1/M2 CLI REQ-001, 011, 041–043 | Add new commands and init/next-id unborn exception; validate/build provenance and safety unchanged. Separate history and write contracts. |
| M2 rules/policies REQ-044/045 | No behavior change. policies does not require Git. |
| M2 text report | REQ-205/206/213: concise/verbose views; preserve selected diagnostics, JSON and status as specified in CLI contract. |
| M3 REQ-080/083, normalized input and publication | REQ-217: complete empty graph produces full portal; valid partial graph likewise. Blocking policy errors permit full local portal but existing gates deny publication. Normal invalid input with graph unavailable may produce diagnostic-only portal under existing rules; operational failure cannot qualify as successful generation. |
| M3 REQ-090/097 and M3.1 accepted portal | No portal replacement, coverage/evidence/progress assessment or redesign. Empty catalogues accessible; explicit empty graph states; authoritative zeros distinct from unavailable data; undefined existing descriptive proportions N/A. |

Empty collections may now satisfy existing publication gates, including clean/provenance and policy conditions. No new nonempty gate. Official publication still requires separate owner authorization. Validation success is not engineering completeness, artifact approval or system verification. Document consequences in onboarding and release notes.

Schema 0.1 relaxation is asymmetric: M3.2 accepts all previously valid bundles, but v0.3.1 may reject newly valid empty bundles. Pin installed tool; preserve historical schemas at accepted Git revisions. No migration of existing records. Preserve report 0.2 subject to schema/consumer verification; do not silently change versions.

## Historical acceptance obligations

Preserve historical test definitions. Supersede only assertions requiring rejection of successfully discovered empty input or empty YAML arrays, old unknown-command assertions for newly supported syntax, and full effective-policy table by default. Keep all unaffected regression assertions, including malformed inputs, Git HEAD for validate/build, strict Markdown, unsafe paths, duplicates, cycles, waivers, counts, diagnostic clipping, deterministic JSON and M3/M3.1 portal gates and navigation. Map exact historical test IDs and executable fixtures to successor tests before implementation-plan approval; do not claim inventory or execution complete. New acceptance definitions will cover all new command outcomes, empty graph and publication transitions. No implementation authorization in this draft.
