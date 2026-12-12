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
