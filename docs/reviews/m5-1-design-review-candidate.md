# M5.1 — Independent design review packet

Status: candidate for independent design review, not architecture approval or implementation authorization. Review the exact successor commit/tree identified by the review request. Parent before finalization: 063dd9dcd23354b1392800bdffd50b9f5f4423be. Tested design candidate e1e0212f4ff009414b63736bd885819c98f72b0e, tree aac75748dde87b7dd3d228017adbc0990944fdcc. Formal functional baseline af65494b50afd7d66f8b663f452a68783e92c605; 69 promoted artifacts; six draft architecture artifacts; 102 approved allocation edges. D01–D30 and A01–A52 owner-agreed directions; six work packages agreed. Approved functional records remain unchanged in finalization.

## Read and compare

- m5-1-specification-approval.md, m5-1-round-2-review.md, m5-1-design-feasibility.md and m5-1-concurrency-amendment.md.
- ../planning/m5-1-decisions.md, m5-1-implementation-plan.md.
- ../architecture/m5-1-architecture.md, m5-1-mcp.md, m5-1-change-sets.md, m5-1-mcp-design.md, m5-1-change-set-design.md, m5-1-identities.md, m5-1-cli.md, m5-1-writing-recovery.md, m5-1-contract-consolidation.md and the six draft JSON catalogues.
- ../requirements/m5-1.yaml, ../../tests/acceptance/m5-1.yaml, ../architecture/components.yaml and relevant released contracts/policies/code seams.

## Review focus

1. Confirm design and WP obligations satisfy approved scope and traceability. No duplicate evaluator, authority expansion, direct MCP writing, lifecycle bypass, Git mutation or unapproved policy change.
2. Check exact query/response/manifest/preview/CLI/recovery schemas, offline references, semantic checks, limits, identity and completeness; check S1 correction and D1 eligibility. Identify contradictions or schema gaps; distinguish design defects from implementation obligations. Previous 286/289 vectors and focused S1 correction are not a full successor conformance run.
3. Review A49 and proposed exact REQ-329/331/TST-314 amendment (including functional contract) against N1, distinguish preserved bytes from preserved pathname, known conflict from check-to-operation race, quiescence boundary, uncertainty and no success claim. Evaluate whether REQ-330/332/TST-313 remain sufficient or additional amendments needed. Do not treat A49 as already amending approved baseline.
4. Review A50 metadata inspection/support/refusal, same-filesystem exchange/quarantine, retained displaced data, journal durability, pending state, manual resolution, parent/root substitution, directory/staging and external storage constraints. Determine if additional functional amendment or targeted feasibility gate is necessary; macOS/APFS probes do not prove Linux support or product transaction safety. No blanket replace/unlink or unqualified concurrency claims.
5. Review A51/A52, optional SDK/version, provider independence and actual client evidence, strict serialization and no-op bytes. Basic Claude Desktop probe passed; ChatGPT unverified; TST-317/318 not executed. Consider 226 KB discovery overhead and limits without conflating with tokens.
6. Review evidence applicability to exact successor, verify no collected artifact/config changes after tested revision, and identify only necessary targeted reruns before architecture/implementation authorization. Verify WP1–WP6 dependency ordering and coverage; no product implementation/acceptance yet.

## Verdict requested

Report findings by severity with exact locations, evidence, requirement/test impact, required corrections and amendment disposition. Use READY_FOR_ARCHITECTURE_APPROVAL only if no blocking design issue and required functional amendment has been formally approved/recorded; otherwise use CORRECTIONS_REQUIRED or READY_FOR_AMENDMENT_APPROVAL (if no design blockers other than explicit amendment approval/recording and any required revision-bound checks). State remaining pre-authorization checks separately. Review may proceed with proposed amendment; reviewer must not approve it on owner's behalf. Do not modify files, execute full product tests, approve architecture or authorize implementation.
