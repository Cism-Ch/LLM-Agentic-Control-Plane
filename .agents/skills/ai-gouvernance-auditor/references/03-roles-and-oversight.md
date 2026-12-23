# 03 - Roles, Accountability, and Human Oversight

> Reference snapshot: `2026-12`. Role definitions below summarize the EU AI Act operator model and common governance practice. They are orientation guidance, not legal advice; verify the current legal text and obtain counsel for role qualification.

---

## 1. EU AI Act Operator Roles (Who Is Who)

| Operator role | Typical definition (orientation) | Key duties to check |
| :--- | :--- | :--- |
| **Provider** | Develops an AI system or GPAI model, or has it developed, and places it on the market or puts it into service under its own name or trademark | Risk management, data governance, technical documentation, logging, human oversight design, transparency, conformity assessment/CE marking where required, registration, post-market monitoring, corrective actions, incident reporting |
| **Deployer** | Uses an AI system under its own authority in a professional or public context (not personal non-professional use) | Use per instructions, assign competent human oversight, input data relevance, monitoring and logging retention, informing affected persons/workers where required, FRIA when applicable to certain public/private entities |
| **Importer** | Places on the EU market a system from a third-country provider | Verify conformity, documentation, CE marking, instructions, storage/transport conditions; keep records; inform provider/authorities of risks |
| **Distributor** | Makes an AI system available on the EU market without being provider or importer | Verify CE marking, documentation, instructions; ensure storage/transport does not affect conformity; correct non-compliance or report |
| **Authorized representative** | Located in the EU, mandated in writing by a third-country provider | Verify mandate, keep registration/declaration available, cooperate with authorities, terminate mandate notice |
| **Product manufacturer** | Places on the market a product with an embedded AI system under its own name, or puts such a system into service | May be treated as a provider where the AI system is placed on the market under its name; check product-safety legislation overlap |

**Common audit question:** "Who is the provider and who is the deployer for this system, and has that been written down?" Many projects discover they act as a **provider** by placing an internal tool under their own brand or making it available to third parties.

**Role changes over lifecycle:** fine-tuning, rebranding, substantial modification, or placing a model/system on the market can change a deployer's or distributor's obligations. Record the role determination as a dated governance artifact, not an implicit assumption.

---

## 2. Internal Governance Roles

Scale the roles to the organization and to the risk of the AI system. For a small team, combine roles but keep **accountability explicit**.

| Role | Accountable for | Minimum useful artifact |
| :--- | :--- | :--- |
| **AI governance board / committee** | Strategy, risk appetite, policy, portfolio oversight, escalations | Charter, meeting cadence, decision log |
| **Executive sponsor / accountable owner** | One named sponsor per AI system or portfolio; resources and escalation | Owner in the AI inventory |
| **AI product / use-case owner** | Purpose, users, business value, user communication, lifecycle decisions | Use-case record and acceptance criteria |
| **Data / ML lead** | Model selection, training/fine-tuning data, evaluation, versioning, monitoring | Model card, evaluation report, monitoring plan |
| **Privacy / DPO** | Lawful basis, DPIA, data subject rights, retention, transfers | DPIA record, records of processing |
| **Legal & compliance** | Jurisdiction mapping, contracts, regulatory interpretation | Applicability map with legal sign-off |
| **Security / CISO** | Threat model, access control, secure configuration, incident plan for AI components | Threat model (OWASP/ATLAS), access reviews |
| **Risk & internal audit** | Independent challenge, control testing, remediation tracking | Risk register, audit report |
| **Human oversight reviewer(s)** | Meaningful review, override, escalation, decision logging | Reviewer roster, training record, override log |
| **Users and affected persons** | Receive notices, raise concerns, contest decisions | Notice, feedback/redress channel |

**Minimum viable roles for a small project:**
1. One **accountable owner** per AI system.
2. One **technical lead** responsible for documentation, evaluation, and logging.
3. One **second-line reviewer** (security, privacy, or legal) who can challenge and approve high-impact uses.
4. A **user/affected-person channel** (contact, complaint, or appeal route).

---

## 3. Human Oversight Design

### 3.1 Oversight modes

| Mode | Meaning | Use when |
| :--- | :--- | :--- |
| **Human in command** | Human decides; AI advises or drafts | High-impact decisions (employment, credit, health, education, benefits) |
| **Human in the loop** | AI proposes; human approves before action or output is used | External communications, irreversible actions, sensitive data |
| **Human on the loop** | AI acts; human monitors and can intervene | Reversible, low-impact, well-measured tasks |
| **Autonomous with guardrails** | AI acts without per-action review; logging, rate limits, and kill switch apply | Low-risk, reversible, sandboxed tasks only |

### 3.2 Meaningful oversight checklist

- [ ] Reviewer has the **competence, authority, and time** to review effectively.
- [ ] Reviewer receives **understandable explanations** and relevant context (source data, confidence, alternatives).
- [ ] Reviewer can **override, pause, or stop** the system; the mechanism is tested.
- [ ] **Automation bias** is addressed: reviewers are not rubber-stamping; sample audits exist.
- [ ] **Escalation path** is documented with named roles and contact routes.
- [ ] **Decision logs** record who reviewed what, when, and any override reason.
- [ ] **Reviewer training** and instructions are recorded and refreshed.

### 3.3 AI Act and GDPR hooks

- EU AI Act: high-risk systems must be designed for effective oversight by competent people (verify current articles); deployers must assign oversight and ensure input data relevance in certain cases.
- GDPR Art. 22: individuals have the right not to be subject to solely automated decisions with legal or similarly significant effects, subject to exceptions (contract, law, explicit consent) and safeguards including human intervention and the right to contest.
- UK GDPR: similar automated decision-making rights and ICO expectations on human review and explanation.

---

## 4. Agent-Specific Roles and Controls

For agentic systems (LLM + tools + memory), assign explicit authority boundaries:

- **Autonomy level per action class:** suggest-only, act-with-approval, act-with-notification, or autonomous.
- **Approval threshold:** irreversible, costly, public, or personal-data actions require a named human approver.
- **Separation of duties:** the agent must not approve its own high-impact action, modify its own permission scope, or silently expand tools/credentials.
- **Least privilege:** scoped credentials, allowlisted tools, read-only by default, sandboxed execution.
- **Kill switch / circuit breaker:** documented owner and tested procedure to disable the agent or revoke tokens.
- **Escalation contacts:** who the agent (or its supervisors) notifies on uncertainty, policy conflict, or suspected injection.
- **Audit trail:** inputs, tool calls, parameters, outputs, approvals, and overrides retained according to policy.

---

## 5. RACI Template (Copy Into the Report)

```text
| Activity                          | Governance board | Exec sponsor | Product owner | Data/ML lead | Privacy | Legal | Security | Internal audit |
| --------------------------------- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| AI policy and risk appetite       |   A   |   R   |   C   |   C   |   C   |   C   |   C   |   I   |
| AI system inventory               |   I   |   A   |   R   |   C   |   C   |   I   |   C   |   I   |
| Risk / impact assessment          |   I   |   A   |   R   |   C   |   R   |   C   |   C   |   I   |
| Vendor / model provider approval  |   A   |   I   |   C   |   C   |   C   |   C   |   R   |   I   |
| Human oversight operation         |   I   |   A   |   R   |   C   |   I   |   I   |   C   |   C   |
| Incident response and reporting   |   I   |   A   |   C   |   C   |   C   |   C   |   R   |   I   |
| Monitoring and internal audit     |   A   |   I   |   C   |   R   |   C   |   I   |   C   |   R   |

Legend: R = responsible, A = accountable, C = consulted, I = informed.
```

Adjust the roles to the organization; do not include roles that do not exist without flagging the gap.
