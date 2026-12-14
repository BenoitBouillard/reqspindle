# AI execution policy

Owner-approved working policy, 2026-12-11, applicable from M3.1 onward. Model names are recommendations, subject to availability in the coding environment, not product requirements. Other projects may adopt their own policy.

| Activity | Recommended model | Reasoning |
| --- | --- | --- |
| Functional definition, requirements, independent requirements review | Sol 6.2 | Medium |
| Architecture, design, independent design review | Sol 6.2 | Medium |
| Test procedure design | Sol 6.2 | Medium |
| Routine implementation | Sol 6.2 | Low |
| Complex implementation | Sol 6.2 | Medium |
| Simple corrections, test execution | Luna 6 | Low |
| Test failure analysis | Sol 6.2 | Low |
| Independent implementation review | Sol 6.2 | Medium |
| Recording explicit human approval, structural traceability checks, verification reporting | Luna 6 | Low |
| Documentation, roadmap, commit, merge, tag and release operations | Luna 6 | Low |

Use the least costly available model capable of the task. Escalate from Low to Medium when needed; reserve High for unresolved complex problems and Astra 6.2 Medium/High for exceptional architectural or critical analysis. Do not routinely use High or Extra High. If a named model is unavailable, choose an equivalent available tier. Model selection is an operator/orchestrator responsibility; agents must not claim to have switched models without evidence.

Read only the relevant repository scope and applicable baseline. Use deterministic tools for structural traceability and Git revision checks; reserve reasoning for semantic adequacy, coverage and engineering judgment. Summarize logs and extract failures rather than repeatedly reading full logs. Avoid redundant test runs and duplicate reports. Keep reports concise, factual and complete. Preserve independent reviews and explicit human approval gates. A cheaper model never authorizes weakening acceptance criteria.

## Proportionate design and review

Owner-approved amendment, 2026-12-13, applicable to current and future milestones, including the remaining M4 design reviews.

- Design reviews assess implementation readiness, not implementation completeness.
- Require executable design evidence only when it resolves a material uncertainty or reduces a significant implementation risk.
- Defer implementation-level details and exhaustive negative testing to implementation and acceptance whenever the governing contract is sufficiently precise.
- A defect in a design prototype is not automatically a blocking design defect if the intended product behavior is unambiguous and adequately covered by acceptance criteria. A blocker must identify a material unresolved design decision, contract contradiction, feasibility uncertainty or risk preventing implementation readiness.
- Reviewers shall distinguish blocking findings from non-blocking implementation recommendations. For deferred findings, record the affected requirement or contract, the required verification and its implementation or acceptance owner. Deferral is not closure of verification and does not constitute passing evidence.
- Additional review rounds shall focus on unresolved blocking findings and material regressions. Reuse applicable evidence rather than extending a prototype or repeating experiments without a material benefit.
- Avoid repeated refinement when its expected engineering benefit is lower than its cost.
- Preserve approved scope, acceptance criteria, security obligations, independent review and explicit human approval gates. Do not waive unresolved material risks or change approved contracts without the required owner decision.
