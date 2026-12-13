# RSP-TST-002 lifecycle reconciliation — CD-03.2

On 2026-12-12, project owner Benoît Bouillard explicitly approved the revised transition proposal at reviewed revision `bdd6c020fd8df62ae0a4adbad72f87c377c88aa5` (owner statement: “Je valide”).

## Approved disposition

Approve the unchanged historical definition of `RSP-TST-002` (Discover only configured files), including its existing verifies relationships to REQ-003 and REQ-011. Its definition matches baseline-m1 and the accepted M1 implementation. This approval concerns the historical procedure applicable through v0.3.1, not a claim that every assertion remains applicable to M3.2 or that new execution evidence exists.

The no-match assertion (exit 1 with NO_ARTIFACTS) is incompatible with approved M3.2 REQ-203. The discovery, deduplication, unmatched-pattern and source-path assertions remain applicable. During the transition, do not count the incompatible assertion as current verification or claim complete current coverage solely from this approved test.

## Successor obligation

Retain TST-002 as approved until its successor is approved. During M3.2 test definition, coordinate the successor with the existing M3.2 plan; no new ID or catalogue entry is allocated by this decision. Approve the successor and obsolete TST-002 atomically in the same commit, preserving the original definition and historical evidence.

Proposed successor: Discover only configured files and accept empty collections (automated, integration, M3.2). Preserve the existing discovery fixture, explicit project path, JSON inspection, deduplication and exact repository-relative path assertions. Remove all eligible matches and repeat in a committed project with valid configuration and no applicable policy violations. Expect exit 0, a complete empty graph with zero artifact records, nodes and edges, applicable policy evaluation and no NO_ARTIFACTS diagnostic. Preserve the authoritative counters and other obligations of REQ-203 and the M3.2 transition contract. Proposed verifies links: REQ-003, REQ-011 and REQ-203. The final successor definition and ID require separate review and approval; this proposal is not an approved test case.

## Engineering principle

An approved test case should not be made obsolete solely because its replacement is planned. When a successor is required, the successor shall be approved before or simultaneously with the obsolescence of the original test case. Known applicability limitations shall be explicitly documented during the transition. Consider the analogous principle for superseded requirements during the later engineering guidance review; no general normative guidance is amended here.

Only the status of TST-002 is authorized to change now. No procedure, expected result, relationship, implementation, policy, waiver or historical baseline changes. No tests were rerun. Codex will validate coherence and coordinate successor coverage before integration.

## Approved successor transition

Following [final owner acceptance](consistency-final-owner-acceptance.md), RSP-TST-203 succeeds RSP-TST-002. The two status changes are atomic. The new procedure carries forward configured discovery and source provenance, and applies the accepted M3.2 complete-empty behavior to successful no-match discovery. TST-002 preserves the historical no-match failure assertion and its evidence through v0.3.1. Its identifier, procedure, expected results and verifies relationships are retained in the historical record.
