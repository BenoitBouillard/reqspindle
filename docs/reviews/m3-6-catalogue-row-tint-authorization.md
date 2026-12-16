# M3.6 scope addition — catalogue rows tinted by lifecycle status

**Decision:** the project owner asked in the working session (2026-12-16) for the rows of artifact lists to be tinted with their status colour, and chose to integrate it into M3.6 before the independent G3 review rather than as a later evolution.

| Item | Record |
| --- | --- |
| Authorized by | Project owner, in the working session; not inferred from a commit, push or test |
| Base revision | `42b8e2a` (`work-m3.6`, G3 candidate handed off, review not started) |
| Scope | Artifact catalogue tables (all artifacts and per-type catalogues): each row's background is a light tint of its lifecycle status colour, reusing the existing semantic lifecycle colours, in light and dark themes. The Status column keeps its text. Explorer edge, health and traceability tables and detail-page relationship lists are unchanged. |
| Requirements | RSP-REQ-164 (catalogue presentation), unchanged; the non-colour-only status obligation of the shared accessibility requirement is preserved by the Status text. No requirement, acceptance case or approval status changes. |
| Verification | RSP-TST-132 (catalogue visual usability, manual) and RSP-TST-129 regression; contrast of text and links on tinted rows in both themes; recorded in the [implementation record](../verification/m3-6-implementation.md). |
| Not authorized | G3 acceptance, integration into `main`, release, publication. The change becomes part of the candidate submitted to the independent G3 review. |
