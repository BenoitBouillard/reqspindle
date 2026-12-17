# Engineering approval process

Internal working policy for the ReqSpindle development project, approved in principle by the project owner on 2026-12-16. This policy supersedes conflicting internal gate sequencing for subsequent work, without changing product requirements, distributed guides, lifecycle states or historical approval records. Other projects may choose their own process. The [owner-approved review tailoring amendment](reviews/engineering-review-tailoring-approval.md) of 2026-12-17 makes independent review optional for bounded low-impact changes as defined in section 2; human approval and verification obligations are unchanged.

## 1. Three ordinary approval gates

| Gate | Candidate and review | Human decision |
| --- | --- | --- |
| G1 — Specification | Scope, functional decisions, affected actors/use cases, requirements, acceptance definitions, traceability, deterministic validation and independent specification review when required under section 2 | Approve the identified specification and artifact transitions |
| G2 — Design and implementation authorization | Architecture, significant decisions, feasibility where needed, implementation plan, verification obligations and independent design review when required under section 2 | Approve design and explicitly authorize implementation within scope |
| G3 — Acceptance and integration | Implementation, applicable verification, deviations, residual risks, independent implementation review when required under section 2 | Accept the identified candidate and authorize integration |

A gate approves an identified scope, not every item in the repository. G1 does not authorize implementation. G2 does not establish implementation completion. G3 does not independently establish that an unexecuted test passed.

```mermaid
flowchart TD
    S[Specification and applicable review] --> G1[G1: Owner specification approval]
    G1 --> D[Design and applicable review]
    D --> G2[G2: Owner design approval and implementation authorization]
    G2 --> I[Implementation, verification and applicable review]
    I --> G3[G3: Owner acceptance and integration authorization]
    G3 --> M[Integrate accepted candidate]
    M --> P[Release or publish only with explicit applicable authorization]
    classDef gate fill:#dbeafe,stroke:#2563eb,color:#172554
    class G1,G2,G3 gate
```

Release and official publication remain explicit decisions. Include them in G3 only when the request clearly identifies their scope and applicable prerequisites, including accepted release baseline, generator, destination and payload identification where required by the governing publication contract. If exact release or publication evidence is not yet available or changes materially, obtain the remaining authorization before that action. Technical eligibility, a tag or a successful build never confers authority. Preserve the existing official site until an eligible authorized replacement exists.

## 2. Tailor to impact

| Change | Default ordinary gates | Independent review |
| --- | --- | --- |
| Documentation, minor correction or visual-only change within existing approved scope | G3 | Optional |
| Bounded low-impact functional evolution, including limited amendments of existing requirements and tests without significant scope or risk change | Combined G1 and G2 before implementation; G3 | Optional |
| Significant functional evolution, significant architecture or compatibility change, security impact, or important risk | G1, G2, G3 | Required |

Record the selected route and rationale before work. G1 may be omitted only if no new or normatively changed specification needs approval. G2 may be omitted only if no new design approval or implementation authorization is needed beyond the owner's existing explicit scoped authorization. Otherwise obtain G2 or an explicit combined authorization before implementation. A normative change to approved behavior or acceptance obligations requires the applicable renewed human approval; it does not by itself mandate independent review when its impact remains bounded and low. A combined gate must meet all applicable entry criteria and identify every decision being requested.

For optional reviews, record the change classification and rationale and whether independent review is retained or omitted with the applicable human gate. No separate review waiver or extra gate is needed for an eligible low-impact change. The owner may request review at any time. Consider actual scope, architecture, compatibility, security, verification impact and risk, not merely whether new artifact IDs are created. Escalate to required independent review when the impact is significant or materially uncertain; do not omit a specific previously approved review obligation without explicit owner disposition. Omission does not establish independent verification or reduce any applicable validation, acceptance criteria, traceability, evidence or human authorization requirement. Do not treat inability to obtain required review as a reason to classify a change as low impact.

For ongoing milestones, retain valid approvals and specific binding obligations. Apply the simplified sequencing to remaining work where compatible; never retroactively expand an existing authorization.

## 3. Decision authority and correction loops

The owner decides functional scope, significant architecture choices, changes to approved normative contracts, significant residual risks and unresolved material disagreements. Agents may choose routine technical details, organize work and correct non-normative inconsistencies within the authorized scope. Record material choices and rationale without requesting individual approval when covered by that scope.

ChatGPT normally prepares engineering definitions and, when independent review is retained or required, conducts it in a separate context from the author or implementer. Codex normally implements and executes verification. Follow the [AI execution policy](ai-execution-policy.md) and [verification execution policy](verification-execution-policy.md).

```mermaid
flowchart TD
    A[Author or implementer: candidate and evidence] --> Q{Independent review applicable?}
    Q -->|Yes| R[Independent reviewer]
    Q -->|No: recorded tailoring| G[Owner gate]
    R --> B{Blocking finding?}
    B -->|No| G
    B -->|Yes| E{Within approved scope?}
    E -->|Yes| C[Targeted correction and checks]
    C --> R
    E -->|No| O[Owner arbitration or targeted amendment]
    O -->|Authorized| C
```

Run correction/review loops without further owner intervention when the correction is within scope and review is applicable. The reviewer distinguishes blockers from non-blocking recommendations and retained verification obligations. For an eligible omitted review, record actual targeted checks and limitations for the owner instead; do not claim independent closure. Reuse earlier evidence only after checking applicability; focus subsequent reviews on open findings and material regressions. If access, verification capability or reviewer independence is missing, report the limitation rather than claim closure. Agents may hand off directly when capabilities support it; otherwise use concise revision-bound handoffs. This policy does not promise autonomous cross-environment communication.

## 4. Amendments after approval

| Change | Required action |
| --- | --- |
| Typographical correction or clarification with no semantic change | Record and review impact; no renewed approval |
| Implementation defect correction within approved contract | Targeted verification and independent closure review when applicable under section 2; no renewed design/specification approval |
| Normative change to an approved requirement or acceptance contract | Explicit targeted human amendment before implementation |
| Significant change to approved architecture, scope or risk | Explicit targeted human amendment before proceeding |

Reopen only affected decisions and dependent evidence. Preserve unaffected approvals, regression obligations and historical records. If semantic equivalence is uncertain, escalate rather than silently changing approved meaning. Never weaken a test to make it pass.

## 5. Compact approval record

Present one request per applicable gate, with:

- milestone, gate(s), exact reviewed candidate Git revision and applicable baseline;
- scoped artifact IDs and decisions, including proposed status transitions and intentional deferrals;
- independent review conclusion when performed, or recorded classification and omission rationale under section 2; validation/verification evidence references and remaining limitations;
- explicit deviations and significant residual risks requiring acceptance;
- precise actions authorized next, including integration, release and publication only when requested and applicable.

The owner may reply "I approve" or "J'approuve" to a single unambiguous, complete request. Preserve the attributable statement and its scope in Git before applying approval status changes or performing authorized actions. Record actual resulting transitions and revision. If the reply is ambiguous or conditional, do not infer missing authorization. A single concise record may cover multiple decisions and link to existing evidence; do not duplicate reports.

Only the owner or explicitly designated maintainer approves engineering artifacts. The [engineering conventions](architecture/conventions.md) retain the rules for lifecycle, successor artifacts, stable diagnostic identity and evidence. Definition approval, risk acceptance and verification outcomes remain distinct. Preserve all applicable security, functional and verification obligations.

## 6. Compatibility and transition

The 2026-12-13 engineering consistency principles remain intact: explicit human approval, semantic and lifecycle consistency, successor discipline, revision-bound evidence, diagnostic identity comparison and draft deferral. This policy changes the grouping of requests and tailors independent review to actual impact, not those principles. It does not amend RSP-REQ-096, RSP-ADR-011 or any product requirement, test, schema or managed guide. Official publication continues to follow the applicable accepted release and authorization contract.

Project Documents selection uses released configuration 0.5 with standalone context. It selects these internal policies without creating engineering artifacts or granting MCP retrieval authority. The owning repository's artifact includes, namespace and policy severities remain unchanged. Validate the migrated configuration and build a review portal before integration; no publication is implied.
