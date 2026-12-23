# 05 - Governance Strategy, Prioritization, and Roadmap

> Reference snapshot: `2026-12`. Strategy advice is advisory and must be adapted to the organization's size, risk profile, resources, and legal advice. Not a certification path or legal opinion.

---

## 1. From Audit to Strategy in Five Steps

1. **Frame** - confirm scope, jurisdictions, AI systems portfolio, risk appetite, and current maturity.
2. **Design the operating model** - choose the lightest governance structure that gives explicit accountability and oversight.
3. **Prioritize** - rank gaps by legal exposure, harm to people, business impact, and effort.
4. **Sequence** - build a 30/60/90-day roadmap with owners, evidence of completion, and KPIs.
5. **Measure and maintain** - set cadence, review triggers, and re-audit conditions.

---

## 2. Step 1 - Maturity Baseline

Classify each pillar (Inventory, Risk & Impact, Controls, Oversight, Policies) on this simple scale:

| Level | Name | Description |
| :--- | :--- | :--- |
| 1 | Ad hoc | No inventory, informal practices, knowledge held by individuals |
| 2 | Emerging | Some documents exist, no ownership or cadence |
| 3 | Defined | Inventory, policy, risk process exist; owners named; inconsistent application |
| 4 | Managed | Controls operated and measured; oversight tested; incidents tracked |
| 5 | Optimized | Continuous improvement, independent assurance, metrics reviewed by leadership |

Output a one-line rating per pillar and the main gap driving it. Do not turn maturity into a numeric score; use levels only to prioritize.

---

## 3. Step 2 - Proportional Operating Model

| Organizational profile | Minimum viable model | Avoid |
| :--- | :--- | :--- |
| Solo developer / small team | One accountable owner, lightweight AI inventory, risk triage checklist, AI policy, named security/privacy contact, clear user notice | Copying an enterprise committee structure with no capacity to run it |
| Mid-size product team | Governance lead (part-time), cross-functional review (product, engineering, privacy/legal, security), AI inventory, risk/impact process, oversight gates, logging | Roles listed on paper without authority or time |
| Enterprise / regulated | AI governance board with charter, second-line risk/compliance, internal audit, formal QMS (e.g. ISO/IEC 42001), control testing | Governance theater: approvals without evidence or monitoring |

Decision rules:
- **One named accountable owner per AI system** is non-negotiable.
- If the organization acts as a **provider** to third parties or places AI under its brand, treat provider obligations as first-class, not as a deployer-only model.
- If the system acts autonomously with tools, an explicit **agent authority policy** (approval gates, least privilege, kill switch) is required before scale.

---

## 4. Step 3 - Prioritization Matrix

Score each gap qualitatively:

- **Exposure:** legal / rights / safety / reputational impact (High / Medium / Low).
- **Likelihood:** is the system live, in a regulated use, or already processing sensitive data?
- **Effort:** days/weeks of work and need for outside expertise.
- **Dependency:** does fixing it unblock other controls?

Rules:
1. **Prohibited or likely unlawful use is a stop-work item**, escalate to responsible human immediately.
2. High exposure + low/medium effort = quick win (do first).
3. High exposure + high effort = structural project with an owner and due date.
4. Low exposure items can sit in the backlog or be marked `NOT_APPLICABLE`.

Always give a reason tied to the audit evidence and, where relevant, the legal driver.

---

## 5. Step 4 - 30/60/90-Day Roadmap Template

Copy this table into the report and keep only the rows relevant to the audit findings.

```text
| Horizon | Action | Domain | Owner (role) | Evidence of completion | KPI / check |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0-30 days | Freeze or escalate any prohibited / unassessed high-impact use | Risk | Exec sponsor | Decision record | Zero unassessed high-impact systems |
| 0-30 days | Create or complete the AI inventory with owners and risk tiers | Inventory | Governance lead | Dated inventory | 100% of AI systems registered |
| 0-30 days | Publish minimum AI acceptable-use policy | Policies | Governance lead | Approved policy | Policy acknowledged by staff |
| 0-30 days | Confirm role (provider/deployer) and jurisdiction map | Regulation | Legal | Signed applicability map | Applicability map reviewed by counsel |
| 31-60 days | Run risk/impact and DPIA for prioritised systems | Risk | Product + Privacy | DPIA / risk record | 100% of high-risk systems assessed |
| 31-60 days | Implement approval gates and escalation for high-impact actions | Oversight | Product + Security | Gate design + logs | 100% high-impact actions gated |
| 31-60 days | Establish logging, retention, and incident contact path | Monitoring / Incident | Engineering + Security | Logging config + runbook | Incident runbook tested |
| 31-60 days | Add OWASP LLM threat model and least-privilege tooling for agents | Agent security | Security + ML | Threat model + permissions matrix | High-severity findings remediated |
| 61-90 days | Vendor due diligence and contractual terms for AI providers | Vendors | Procurement + Legal | Vendor register + contracts | 100% critical vendors assessed |
| 61-90 days | Reviewer training and sample audit of human oversight | Oversight | Governance lead | Training record + audit sample | Reviewers trained; sample pass rate |
| 61-90 days | Production monitoring, drift/bias review, and re-audit cadence | Monitoring | Data/ML lead | Monitoring report | Metrics reviewed on schedule |
| 61-90 days | Prepare documentation package for the applicable framework | Standards | Governance lead | Documentation index | Gap closure tracked |
```

Adjust horizons to the team's actual capacity; a solo project should have fewer items, not a trimmed but unrealistic enterprise program.

---

## 6. KPIs and Reporting

Useful governance KPIs (choose a small set, report trends not vanity numbers):

- **Coverage:** % of AI systems in the inventory with named owner and risk tier.
- **Assessment:** % of high-risk systems with a current risk/impact assessment and DPIA where required.
- **Oversight:** % of high-impact actions with a tested human approval gate; override rate and reasons.
- **Security:** % of agent tool permissions reviewed; number of open high-severity AI security findings.
- **Monitoring:** % of production AI systems with logging and monitoring enabled; incident mean time to respond.
- **Vendors:** % of critical AI vendors with completed due diligence and contracts.
- **People:** % of relevant staff trained; number of concerns raised and resolved.
- **Cadence:** reviews held on time; open remediation items past due.

Report at the governance cadence with a short narrative: what changed, what is at risk, what decisions are needed.

---

## 7. Step 5 - Cadence, Triggers, and Review

**Standing cadence (adapt):**
- Monthly: operational review of incidents, monitoring alerts, open remediation items.
- Quarterly: governance board reviews inventory, risk register, KPI trends, vendor and policy changes.
- Annual: policy review, training refresh, tabletop exercise, independent or internal audit, re-run of this consultative audit.

**Event-driven review triggers:**
- New AI system, model, or agent capability in production.
- New jurisdiction, customer segment, sector, or use case.
- Change of model provider, fine-tuning, or training-data source.
- New personal-data category, automated decision, or processing at scale.
- Incident, complaint, regulatory inquiry, or material legal change.

---

## 8. Decision and Escalation Rules

- If the audit identifies a potentially **prohibited practice** or unlawful processing, stop the recommendation flow and escalate to the accountable human and legal counsel. Do not normalize it as a roadmap item.
- If the user asks for a legal conclusion, provide the analysis so far with confidence levels and recommend qualified counsel.
- If the organization lacks capacity to maintain a recommended framework, propose the lighter baseline from `02-standards-and-frameworks.md` instead of leaving them with an abandoned roadmap.

---

## 9. Strategy Section Skeleton (for the Report)

```text
### Target operating model
- Accountable owner(s):
- Governance body / cadence:
- Second-line review:
- Agent/autonomy authority boundaries:

### Quick wins (0-30 days)
1. ...
2. ...

### Structural work (30-90+ days)
1. ...
2. ...

### Roadmap table
(insert the table from section 5)

### KPIs
(list 4-6 metrics with current baseline and target)

### Open questions and decisions needed
1. ...
```
