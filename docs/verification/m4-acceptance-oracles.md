# M4 acceptance fixture oracles

Status **draft**. These fixture extensions are part of the corresponding [acceptance definitions](../../tests/acceptance/m4.yaml). IDs in the descriptions are local fixture aliases; use distinct canonical IDs in a test-owned namespace. Unless stated otherwise, compare the CLI JSON and the portal's equivalent authoritative projection. Use committed isolated fixtures, deterministic order permutations and explicit observation of process exits, streams and artifacts. No case below implies an executed result.

## Shared coverage graph

For TST-214–216, TST-219–224 and TST-227. Use this graph with test lifecycle cases and roles independently varied.

| Requirement | Lifecycle | Direct tests | Parent edges |
| --- | --- | --- | --- |
| A | approved | none | none |
| B | approved | approved manual M | B→A |
| C | in_review | approved automated X | C→A |
| D | approved | approved M and X | D→B and D→C |
| E | approved | draft U and obsolete O | none |
| F | approved | approved X | none |
| G | draft | in_review V | G→A |
| H | obsolete | none | H→A |

The approved total is 5, covered 3, uncovered 2, percentage 60.00. The uncovered reasons split 1 absent (A) and 1 ineligible-only (E); methods split 1 manual-only, 1 automated-only, 1 both, 2 uncovered. Outside counts are 1 each draft, in_review and obsolete. C displays direct coverage but is excluded from assessment. A's descendants cover 2/2; B's 1/1; C's 1/1; D is not applicable. A and E violate the active default. Remove the authored D→B and D→C edges. A still reaches B, C, G and H, and then has approved descendant coverage 1/1. Add a direct test of A and confirm only that explicit link changes its direct result. Independently test no tests, obsolete-only tests, and an unrelated nonobsolete test, using integrity-valid graphs.

Assign B and C namespace N, milestone M4; use another admitted namespace for A/D/E/F/G/H. Use tag `shared` on B and D, direct allocation of B to component K and D to interface I; I connects to K2, and A has no allocation. Filter tag shared AND namespace N to select B only, with 1/1 manual-only. Filter the two allocation IDs K OR I to select B,D and obtain 2/2, with one each manual-only and both. Filtering K2 selects no IDs. Filter an origin use case directly addressed by C only and obtain not applicable with excluded in_review count 1. Show an empty valid scope and a missing artifact ID as different outcomes. Filtering the matrix's visible targets down to obsolete yields one O link for E and leaves all authoritative counts unchanged.

Add structurally valid executions for X and O with distinct IDs, a required configuration, valid full definition commit, date-time and URI, varying outcomes `pass`, `fail`, `skipped`, `error`. Compare coverage with the no-execution fixture, changing one dimension at a time. Include obsolete test O with a passing execution and approved test X with no passing execution. An invalid execution edge still fails graph integrity.

## Artifact scope vectors

For TST-230. Add actor P, use cases U1 and U2, component K, interface I, risk R and ADR J. U1 involves P. B and C address U1; E addresses U2. B allocates to K; D to I; I connects to K; F mitigates R; J documents C, K and I. Keep all other edges from the shared graph.

| Selector | Direct result | With descendants |
| --- | --- | --- |
| P | B,C | B,C,D |
| U1 | B,C | B,C,D |
| A | A | A,B,C,D,G,H |
| K | B | B,D |
| I | D | D |
| X | C,D,F | C,D,F |
| R | F | F |
| J | C | C,D |

Check O selects E even though O is obsolete. A facet on G after expanding A retains G with a not-applicable denominator. J's component and interface references cannot add their allocated requirements. Check expansion does not backtrack to ancestors beyond the chosen seeds and ACT selection does not traverse unrelated use cases. A status that is excluded from coverage remains in the selected result.

## Export and compatibility cases

For TST-218, 225–226, 228, 231–234 and 240.

- Path negatives include `/tmp/item`, `C:/item`, `tests//item`, `tests/../item`, `tests/.git/item`, `tests/%2fitem`, `tests/%2e%2e/item`, and a literal backslash. A source with a valid missing path `tests/a b#é.py` remains valid. Under a configured source link it navigates with path suffix `tests/a%20b%23%C3%A9.py` at the full observed HEAD. Under dirty provenance the link still denotes HEAD. Include malicious-looking opaque selectors and assert text-only display.
- Compare absence versus all targets hidden, and one target shown from a larger list. Round-trip raw titles beginning `=1+1`, `+12`, `-1`, `@value`, leading tabs plus a formula marker, apostrophe plus text, Unicode whitespace plus a marker, and strings with embedded comma, quote and line break. Confirm JSON contains exact authored text and one parsed CSV field accounts for each title. Compare metadata and projected rows independently. Include a selected scope with zero requirements and reject an export with a missing metadata row or inconsistent target count.
- Use cross-matrix sizes (100,50), (101,50) and (100,51). Compare list and exports at the boundary and verify the list still reaches the final row/target in both over-limit cases.
- Validate installed command regressions against the applicable pinned schemas. Preserve behavior with no approved requirements, policy-only rejection, unavailable Git provenance, and partial transport, with an explicit observation that no partial export is accepted. Use diagnostics at the 65,536-byte item budget and 16,777,216-byte array budget, and one byte over each where constructible. Counting uses canonical UTF-8 bytes with the current clipping rules.
- For the CLI error partition distinguish canonical missing ID (1), malformed spelling, EXE/REL selector or expansion without ID (2), and an existing supported ID with zero matches (0). Apply global and status policy overrides independently and verify exact warning/error/waiver counts without comparing percentages as a proxy for identity.
