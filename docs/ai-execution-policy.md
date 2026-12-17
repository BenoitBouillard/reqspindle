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

Read only the relevant repository scope and applicable baseline. Use deterministic tools for structural traceability and Git revision checks; reserve reasoning for semantic adequacy, coverage and engineering judgment. Summarize logs and extract failures rather than repeatedly reading full logs. Avoid redundant test runs and duplicate reports. Keep reports concise, factual and complete. Preserve required independent reviews and explicit human approval gates; tailor optional reviews under the engineering approval process. A cheaper model never authorizes weakening acceptance criteria.

## Allocation of work between AI environments

Owner-approved amendment, 2026-12-14, applicable to subsequent work on the ReqSpindle development project, including ongoing milestones. This is an internal working policy, not a product requirement, a distributed validation policy, an installed guide provision or a constraint on projects using ReqSpindle. Other projects may choose different tools, responsibilities or no AI at all.

Choose the execution environment before choosing a model and reasoning effort. Prefer ChatGPT for engineering and analytical work that can be performed with the available project context, repository access and evidence. Reserve Codex capacity primarily for work requiring a coding agent, a working tree or an executable development environment. The following allocation is a default, not a prohibition on using another capable environment when necessary.

| Activity | Primary responsibility | Support or execution |
| --- | --- | --- |
| Roadmap, scope, functional definition, actors and use cases | ChatGPT with the owner | Codex only for necessary repository or feasibility investigation |
| Requirements, policies, rules, test-case definitions and acceptance criteria | ChatGPT | Codex for mechanical integration and deterministic validation when unavailable to ChatGPT |
| Architecture, design, impact analysis and implementation planning | ChatGPT | Codex for code-dependent analysis, feasibility checks and plan confirmation |
| Implementation and automated test code | Codex | ChatGPT for clarification and engineering decisions |
| Test execution, technical investigation and defect correction | Codex | ChatGPT for analysis of evidence and resolution proposals |
| Independent specification, design and implementation reviews, when applicable | Separate ChatGPT reviewer by default | Codex for complementary executable checks when needed |
| Project documentation, user-guide drafting and release preparation | ChatGPT | Codex for implementation-dependent integration and checks |
| Commits, merges, tags, publication and release operations | ChatGPT when safely supported by direct repository access; otherwise Codex | Explicit owner authorization wherever required |

The owner retains engineering decision authority, specification approval, implementation authorization, implementation acceptance and release or publication authorization under the [engineering approval process](engineering-process.md). Group decisions at G1/G2/G3 and delegate routine engineering choices within approved scope. Neither environment may infer approval or bypass an applicable gate. Tailor independent review to actual impact under the engineering approval process; where review is retained or required, use a separate reviewer context from the author or implementer, bind the review to the actual candidate revision and applicable baseline, and inspect source changes and evidence rather than accepting the implementer's report alone. If the necessary access or evidence is unavailable, state the limitation and request targeted assistance; do not claim a completed independent review.

### Handoffs and token efficiency

- Use ChatGPT's direct GitHub access for targeted reads, document preparation and authorized repository operations when sufficient. Do not send routine work to Codex solely to obtain information or apply documentation changes that ChatGPT can handle directly.
- Before assigning implementation work, provide the approved scope and baseline revision, affected artifact IDs, applicable decisions, acceptance criteria, verification obligations and known constraints. ChatGPT prepares the implementation plan where practical; Codex checks it against the actual code and identifies material feasibility gaps before authorization.
- Give Codex bounded tasks with explicit deliverables and relevant paths or artifact IDs. Avoid broad repository exploration, repeated reconstruction of approved decisions and duplicative specification or planning work. Use deterministic ReqSpindle and Git queries where available.
- Transfer compact, revision-bound contexts between environments: relevant artifacts, decisions, changed files, unresolved findings, commands, test outcomes and references to durable evidence. Prefer existing repository records and targeted extracts over full logs or repeated long summaries.
- Codex reports completed work, exact revisions, material changes, verification results, limitations and unresolved issues concisely. Keep detailed evidence accessible in the repository or appropriate verification records.
- ChatGPT reviews corrections against the open findings and material regressions. Reuse earlier analyses and evidence only after checking their applicability to the new revision. Do not repeat valid verification solely to change reviewer or environment.
- Apply the existing model selection and proportionality rules after allocating work. Escalate effort or transfer a task only when access, capability, uncertainty or risk warrants it; explain material exceptions.
- Track available indicators of Codex consumption, review cycles and engineering effort where practical. Do not claim a quantified saving without comparable measurements or reduce functional coverage, security obligations, required independent review or acceptance rigor to meet a token budget.

The repository policy is the authoritative shared record for this allocation. Apply it in ReqSpindle-related ChatGPT and Codex sessions. Use targeted exports now; adopt generated engineering contexts or MCP access when available and approved for use. Their development as provider-independent product capabilities remains a separate roadmap and specification matter.

## Proportionate design and review

Owner-approved amendment, 2026-12-13, applicable to current and future milestones, including the remaining M4 design reviews.

- Design reviews assess implementation readiness, not implementation completeness.
- Require executable design evidence only when it resolves a material uncertainty or reduces a significant implementation risk.
- Defer implementation-level details and exhaustive negative testing to implementation and acceptance whenever the governing contract is sufficiently precise.
- A defect in a design prototype is not automatically a blocking design defect if the intended product behavior is unambiguous and adequately covered by acceptance criteria. A blocker must identify a material unresolved design decision, contract contradiction, feasibility uncertainty or risk preventing implementation readiness.
- Reviewers shall distinguish blocking findings from non-blocking implementation recommendations. For deferred findings, record the affected requirement or contract, the required verification and its implementation or acceptance owner. Deferral is not closure of verification and does not constitute passing evidence.
- Additional review rounds shall focus on unresolved blocking findings and material regressions. Reuse applicable evidence rather than extending a prototype or repeating experiments without a material benefit.
- Avoid repeated refinement when its expected engineering benefit is lower than its cost.
- Preserve approved scope, acceptance criteria, security obligations, required independent review and explicit human approval gates. Do not waive unresolved material risks or change approved contracts without the required owner decision.
