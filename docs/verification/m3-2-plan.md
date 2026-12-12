# M3.2 verification plan

Prior engineering baseline b46559127935af21b4a530c81282354bc5f2820b and accepted implementation v0.3.1. [Draft YAML definitions](../../tests/acceptance/m3-2.yaml) are procedures. Structural validation and schema contract checks support M3.2-20 review. Prior [feasibility evidence](../planning/m3-2/feasibility.md) is archived in place.

## Procedure and evidence

Use one suitable environment per the [verification execution policy](../verification-execution-policy.md). Use targeted checks during increments. At final verification build and install the candidate wheel into an isolated environment, install dependencies during setup, and run offline command and local browser checks from ordinary independent fixtures outside the implementation checkout. Use Chrome with JavaScript enabled, local HTTP at root and nested host prefix. Exercise actual CLI JSON from an installed entry point and validate with installed schemas plus independently derived invariants. Isolate faults behind test seams and use deterministic barriers for race injections. Mutable fixtures and evidence outputs stay outside the tested source tree. Expected state comes from fixture intent, before/after hashes and independently enumerated fixture paths and records for I3 or OIDs where existing Git-backed commands require them, never from implementation reports alone.

Suggested implementation fixture families are tests/m32/test_cli.py, test_empty.py, test_next_id.py and test_guides.py, plus installed portal cases under tests/m3 and existing frontend smoke harnesses. Capture exact SHA/tree, wheel hash, installed version, environment, commands, observed output and exit, skipped/platform-only cases and independent oracle results for each procedure. Retain raw artifacts for failures, separate acceptance definitions from evidence, and chart any inherited evidence reuse by fixture and impact. End with installed pytest suites and applicable browser/node scripts from the historical inventory, plus package content and portal inventory readback. Record independent implementation review and owner decision separately. No historical definition needs modification.

## Requirement-to-test matrix

| Requirement | Draft acceptance case IDs |
| --- | --- |
| RSP-REQ-200 | RSP-TST-200 |
| RSP-REQ-201 | RSP-TST-201 |
| RSP-REQ-202 | RSP-TST-201, RSP-TST-202 |
| RSP-REQ-203 | RSP-TST-203, RSP-TST-212 |
| RSP-REQ-204 | RSP-TST-203, RSP-TST-213 |
| RSP-REQ-205 | RSP-TST-204, RSP-TST-213 |
| RSP-REQ-206 | RSP-TST-204, RSP-TST-213 |
| RSP-REQ-207 | RSP-TST-205, RSP-TST-206, RSP-TST-207, RSP-TST-208 |
| RSP-REQ-208 | RSP-TST-205, RSP-TST-206, RSP-TST-207 |
| RSP-REQ-209 | RSP-TST-209 |
| RSP-REQ-210 | RSP-TST-209 |
| RSP-REQ-211 | RSP-TST-209 |
| RSP-REQ-212 | RSP-TST-209 |
| RSP-REQ-213 | RSP-TST-204, RSP-TST-213 |
| RSP-REQ-214 | RSP-TST-201 |
| RSP-REQ-215 | RSP-TST-201, RSP-TST-209, RSP-TST-210 |
| RSP-REQ-216 | RSP-TST-210, RSP-TST-211 |
| RSP-REQ-217 | RSP-TST-212, RSP-TST-213 |
| RSP-REQ-218 | RSP-TST-201, RSP-TST-202, RSP-TST-210, RSP-TST-211 |
| RSP-REQ-219 | RSP-TST-202 |
| RSP-REQ-220 | RSP-TST-205, RSP-TST-206, RSP-TST-207, RSP-TST-208 |
| RSP-REQ-221 | RSP-TST-205, RSP-TST-206, RSP-TST-207, RSP-TST-208, RSP-TST-209 |
| RSP-REQ-222 | RSP-TST-210 |
| RSP-REQ-223 | RSP-TST-211 |
| RSP-REQ-224 | RSP-TST-211 |
| RSP-REQ-225 | RSP-TST-210, RSP-TST-211 |
| RSP-REQ-226 | RSP-TST-200, RSP-TST-201, RSP-TST-202, RSP-TST-204, RSP-TST-205, RSP-TST-207, RSP-TST-208, RSP-TST-210, RSP-TST-211, RSP-TST-213 |
| RSP-REQ-227 | RSP-TST-203, RSP-TST-204, RSP-TST-212, RSP-TST-213 |

## Use-case threads

- RSP-UC-026: 200–204, 209 and 212 from installation and unborn init through first commit, valid empty portal and first records.
- RSP-UC-027: 205–208 from current namespace selection through bounded configured filesystem inspection, refusal and author-controlled ID use.
- RSP-UC-028: 209–213 and 200 through export, maintenance, bounded adoption, policy activation and full/diagnostic portal consultation.

See [historical inventory and successor mapping](m3-2-regression.md). The verification lead checks coverage against the approved gates and preserves mandatory native macOS and Windows filesystem write verification for I4. Any unavailable required capability stays incomplete in evidence.

## Required final selection

Use the installed candidate `python -m pytest --collect-only -q tests/m2 tests/m3 tests/m32` to capture a node manifest and fail the release evidence gate if any required path or new subcase is absent. Then execute `python -m pytest -q -rs tests/m2 tests/m3 tests/m32`. The repository default selects only tests/m2. Prior M1 nodes are incorporated through the current M2 adapter per the [exact mapping](m3-2-regression.md). Keep the pinned M1 suite/evidence for its historical release.

Run `npm --prefix frontend run typecheck`, `npm --prefix frontend run build` and `npm --prefix frontend test` before rebuilding the wheel if generated assets change. Generate the mixed, paginated and clipped repositories using `python scripts/m3_acceptance_fixture.py <fresh-root>` with no flag, `--catalogue-pages` and `--clipped` respectively. Commit each fixture, build with the installed candidate into distinct explicit destinations, and run `node frontend/test/portal-smoke.mjs <generated-output>` on each with `RSP_BROWSER_EXECUTABLE` set to the selected Chrome and respectively `RSP_ACCEPTANCE=1`, `RSP_CATALOGUE_PAGES=1`, `RSP_DIAGNOSTIC=1`. The smoke harness includes its explorer checks. Execute the new installed empty-portal browser procedure and root/nested offline controls in 212, to be exposed as `frontend/test/m32-empty-smoke.mjs`, and record package/portal canonical and inventory evidence using existing verification harnesses. Execute the manual guide reading, adoption, publication boundary review and portal presentation checks in the subcases. Check mandatory mode presence explicitly. Reuse earlier revision evidence only under the accepted execution policy.

The [fixture and oracle subcases](m3-2-subcases.md) refine all fourteen definitions and identify automation, manual review and evidence. Planning timings are descriptive and impose no latency criterion.
