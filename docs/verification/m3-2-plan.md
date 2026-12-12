# M3.2 verification plan

Target engineering baseline b46559127935af21b4a530c81282354bc5f2820b and accepted implementation v0.3.1. [Draft YAML definitions](../../tests/acceptance/m3-2.yaml) are procedures. Structural validation and [feasibility probes](../planning/m3-2/feasibility.md) are the only evidence produced during planning.

## Procedure and evidence

Use one suitable environment per the [verification execution policy](../verification-execution-policy.md). Use targeted checks during increments. At final verification build and install the candidate wheel into an isolated environment, install dependencies during setup, and run offline command and local browser checks from ordinary independent fixtures outside the implementation checkout. Use Chrome with JavaScript enabled, local HTTP at root and nested host prefix. Exercise actual CLI JSON from an installed entry point and validate with installed schemas plus independently derived invariants. Isolate faults behind test seams and use deterministic barriers for race injections. Mutable fixtures and evidence outputs stay outside the tested source tree. Expected state comes from fixture intent, before/after hashes and independently enumerated OIDs, never from implementation reports alone.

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
- RSP-UC-027: 205–208 from current namespace selection through audited snapshot limits, refusal and author-controlled ID use.
- RSP-UC-028: 209–213 and 200 through export, maintenance, bounded adoption, policy activation and full/diagnostic portal consultation.

See [historical inventory and successor mapping](m3-2-regression.md). The verification lead checks coverage against the approved gates and preserves platform obligations. Any unavailable required capability stays incomplete in evidence.
