# M3.5 owner decision — RSP-TST-332 equivalent evidence

Date: 2026-12-16. Decided by the project owner in the M3.5 integrated delivery session on branch `work-m3.5`, for candidate `2ba833ee7a4f8b3f78602e5c7ae99fced4c12ed4` (tree `8bcedf885e1f0c7fa1404e393c2242bffa962132`), evidence recorded at `fcb55b8`.

## Question and owner answer

The agent reported that the M3.5 step and expected observation appended to the manual acceptance case RSP-TST-332 (RSP-REQ-353) were not covered by the M3.4 execution, and proposed either (A) a reduced manual execution of the M3.5 step only, or (B) owner acceptance of equivalent evidence. The owner answered (French, verbatim):

> Preuves équivalentes

## Decision and scope

For this candidate only, the M3.5 step of RSP-TST-332 is satisfied by the following equivalent evidence instead of a manual execution:

- `tests/m35/test_project_documents.py::test_332_guide_example`: validates and builds the installed guide's project-document example without any artifact declaration (report 0.7, no document warning, both documents linked from the overview) and checks the documented configuration version, ownership, path rules, compatibility, diagnostics, output versions and publication constraints;
- the agent's dry run of steps 2 and 4 of the [M3.5 walkthrough](../verification/m3-5-tst-332-walkthrough.md) on an `init` project (validation exit 0, report 0.7; build 0.6 verified; overview section present);
- `frontend/test/m35-smoke.mjs`: overview, catalogue and search access to project documents, including the federated grouping, at root and nested mounts.

The M3.4 steps of RSP-TST-332 remain covered by the recorded [M3.4 execution](../verification/m3-4-implementation.md#rsp-tst-332-manual-execution). The definition, method (`manual`), expected observations and approval status of RSP-TST-332 are unchanged; this decision does not establish a general replacement of manual acceptance by automated evidence, and it does not accept the implementation. The consolidated independent review and owner acceptance remain required.
