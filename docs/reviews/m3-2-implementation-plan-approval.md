# ReqSpindle M3.2 implementation plan approval and implementation authorization

On 2026-12-12, project owner Benoît Bouillard explicitly approved the M3.2 implementation and verification plan and authorized the six implementation increments. The approval responds to the explicit joint question about plan approval at acac889 and authorization to start I1–I6. The owner's statement was:

> J’approuve

## Approved baseline

- Reviewed plan commit: `acac889be34a6227bccdb0193dcf96c476ee9466`
- Reviewed tree: `f2e331bf1107385828debb9c7648796ea23364d0`
- Approved engineering baseline: `b46559127935af21b4a530c81282354bc5f2820b`
- Accepted runtime baseline: v0.3.1.
- Branch: work-m3.2.

The final independent F56 closure review concluded READY_FOR_PLAN_APPROVAL, with no material plan-approval blocker. F56 is closed for plan approval, F38 feasibility established, and F39's prior disposition retained. The review independently reproduced the Linux SHA-1/v2 mixed REF/OFS experiment, with disclosed probe-environment limitations. The author reported structural validation with v0.3.1, exit 0, valid integrity, zero errors and 81 existing warnings. This record does not claim new executable verification.

## Approved scope and residual obligations

The approved plan includes [implementation increments I1–I6](../planning/m3-2/implementation.md), [technical design](../planning/m3-2/design.md), [object backend](../planning/m3-2/object-backend.md), [verification plan](../verification/m3-2-plan.md), [historical regression mapping](../verification/m3-2-regression.md), candidate report contract, and the fourteen acceptance definitions RSP-TST-200–213 as reviewed planning inputs. All 28 approved requirements, three approved use cases and M3.2-18/A4/A5 remain unchanged. No lifecycle promotion of test artifacts is performed by this record.

Linux feasibility is sufficient for plan approval under the owner's earlier arbitration. Native macOS and Windows source-confinement and write-protocol verification remain mandatory before implementation acceptance, as specified by I3, I4 and I6. Production verification must establish complete resource accounting including overlapping frame-header reads, bounds on child output during execution, and the other approved safety and compatibility obligations. Prototype ledger results and post-exit output checks do not substitute for production evidence. Preserve F31/F32 and all applicable acceptance and regression obligations.

## Authorization boundary

Production implementation of I1–I6 on work-m3.2 is authorized in the approved order with targeted evidence at each increment. This record supersedes the pending-authorization wording in the reviewed planning documents; their technical content remains unchanged. Substantial changes to approved behavior, safety guarantees, supported platforms or plan constraints require impact analysis and explicit owner arbitration where applicable. Unrelated engineering consistency debt remains separate.

Independent implementation review, owner acceptance of the verified implementation, integration into main, release v0.3.2 and official portal publication remain separate subsequent decisions. Do not treat plan approval as approval of execution results.
