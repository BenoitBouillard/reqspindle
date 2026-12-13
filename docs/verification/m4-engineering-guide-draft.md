# Engineering guide addition for M4

Status **draft**. Proposed material for the engineering and CLI guides. Current installed guides remain in their released form.

## Author a test definition

State the objective and relevant preconditions or configurations in the description or first procedure step. Record repeatable actions and observable expected outcomes. Include applicable nominal, boundary and error scenarios. Review each `verifies` link against the specific criterion that supports it. Keep method and level aligned with the actual verification objective. Definition fields remain independent of implementation and run results. Structural validation can resolve and type-check links; engineering review judges whether the procedure adequately verifies each requirement.

### Illustrative V-model

A project decomposes system requirement `EXAMPLE-REQ-001` into subsystem requirement `EXAMPLE-REQ-002` and further into detailed requirement `EXAMPLE-REQ-003`. Author `derives_from` on each child targeting its immediate parent. Assume all three requirements and the following two tests are approved.

| Definition | Preconditions and procedure | Expected outcomes and direct link rationale |
| --- | --- | --- |
| EXAMPLE-TST-001, manual integration | With a trained console operator and a simulated sensor offline, open the status screen and acknowledge the offline banner. | The operator can identify the offline sensor and acknowledgment remains visible until reconnect. These observations justify `verifies` to EXAMPLE-REQ-002, which specifies operator acknowledgment. |
| EXAMPLE-TST-002, automated unit | With a fake clock and no heartbeat, advance from 4,999 ms to 5,000 ms and sample the detector immediately before and at the threshold. Repeat with a heartbeat during the interval. | The detector changes to offline at 5,000 ms and the heartbeat resets the interval. This verifies EXAMPLE-REQ-003's timing obligation. Optionally reference `tests/test_detector.py` with an opaque selector in schema 0.2. |

The subsystem and detail requirements have direct coverage. EXAMPLE-REQ-001 has complete descendant coverage (2/2), but no direct test. A system acceptance definition EXAMPLE-TST-003 can exercise the operator's complete response from link loss to service restoration and explicitly verify EXAMPLE-REQ-001 if its criteria cover the system obligation. The global ratio changes from 2/3 to 3/3 after that definition is approved. A test may link to more than one level when it has separate supporting criteria. The V-model is one illustrative lifecycle; other approaches use the same explicit relationships.

### Replace a historical test

Suppose EXAMPLE-TST-004 originally verifies both a versioned report layout and warning-only exit behavior. A later approved report contract changes the layout while retaining the exit behavior. Compare each assertion and reviewed revision. A new EXAMPLE-TST-005 definition exercises the new layout and includes a warning-only fixture, with explicit links to each current obligation. Keep EXAMPLE-TST-004 approved and complete pending review. Run applicable successor regressions, review each assertion and incoming link, and compare approved requirement IDs before and after the proposed lifecycle transition. Record attributable owner approval of the replacement and set the successor approved before or in the same commit that makes the old case obsolete. Keep old IDs, relationships and evidence; preserve the revision and configuration to which the evidence applies. Do not copy an old pass to a new case. Editorial and framework refinements to the same verification obligation can retain the same ID with review. A fundamental purpose change needs a distinct ID.

### Consult scope and coverage

Under the draft CLI contract, `reqspindle traceability --id EXAMPLE-REQ-001 --include-descendants --coverage` selects the system requirement and its two descendants. `--format json` produces the corresponding scoped export. The portal detail page's View traceability entry starts from the same ID. Changing target presentation filters does not remove eligible tests from the underlying calculation. A waived warning or error is still an uncovered requirement until an eligible direct link exists. Source references point to configured committed provenance when navigation is available. The project still reviews exact exported content before distributing it.

### Review a multi-target definition

An automated system test has two explicit `verifies` links: EXAMPLE-REQ-003 requires an offline transition at exactly 5,000 ms without a heartbeat; EXAMPLE-REQ-006 requires the operator status to show the sensor identifier within 200 ms of that transition. Preconditions are a fixed sensor ID, a fake clock and a status client with deterministic refresh. Advance the clock to 4,999 ms, assert “online”, then to 5,000 ms and assert “offline”. This criterion verifies EXAMPLE-REQ-003. Advance the client clock from the transition through the 200 ms deadline and assert the banner shows the exact sensor ID by the deadline; the accompanying boundary fixture withholds the update across the deadline and must be detected. This criterion verifies EXAMPLE-REQ-006. Removing the banner criterion invalidates the rationale for that link during semantic review even though the typed edge still resolves.

Acceptance inspects these examples in the installed engineering guide using `reqspindle docs`, along with installed command guidance for the new traceability interface. The draft examples describe definition obligations and expected observations, with no associated run results.
