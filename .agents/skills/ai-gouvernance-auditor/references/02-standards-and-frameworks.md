# 02 - Standards, Frameworks, and AI Security Baselines

> Reference snapshot: `2026-12`. Standards and baselines are revised periodically. Verify edition numbers, publication dates, and current versions before citing them as guidance. Aligning recommendations to a framework is **not** a certification or compliance claim.

---

## 1. How Standards Fit With Regulation

- **Law** creates mandatory obligations (see `01-regulation-eu-us-uk.md`).
- **Standards and frameworks** provide voluntary, structured ways to organize governance, risk, and controls. They are often used to demonstrate accountability, support procurement reviews, or prepare for future regulation.
- **AI security baselines** focus on adversarial and misuse risks specific to models and AI agents (prompt injection, tool misuse, data exfiltration, supply chain).

Use them in this order: classify legal exposure first, then pick the lightest framework that makes the project's governance credible and auditable.

---

## 2. Standards and Management Frameworks

| Framework | Type | Best for | What it gives the project |
| :--- | :--- | :--- | :--- |
| **ISO/IEC 42001:2023** | Certifiable management system standard (AIMS) | Organizations that need a formal AI management system or certification path | Context and leadership, planning, support, operation, performance evaluation, improvement; Annex A control set; statement of applicability; internal audit and management review |
| **ISO/IEC 23894:2023** | Risk management guidance | Integrate AI risk into existing enterprise risk management | Risk identification, assessment, treatment, monitoring; roles across the AI lifecycle |
| **ISO/IEC 22989:2022** | Concepts and terminology | Shared vocabulary across teams and suppliers | AI concepts, lifecycle, stakeholder roles |
| **ISO/IEC 27001:2022** | Information security management | When AI security is managed inside an ISMS | Information security controls that also cover AI components and data |
| **ISO/IEC 42005** (impact assessment guidance) | Guidance | AI system impact assessment | Verify publication status and edition before citing |
| **NIST AI RMF 1.0** | Voluntary risk framework | Most product and engineering teams; US-facing context | Core functions **Govern, Map, Measure, Manage**; trustworthiness characteristics; profiles |
| **NIST AI 600-1 Generative AI Profile** | Profile | Generative AI and LLM features | GenAI-specific risks and suggested actions mapped to the RMF functions |
| **OECD AI Principles** | Intergovernmental principles | Policy alignment, public-sector and international stakeholders | Inclusive growth and well-being; human rights and rule of law; transparency and explainability; robustness, safety, and security; accountability |
| **UNESCO Recommendation on the Ethics of AI** | Ethical standards (adopted by member states) | Public-sector and international projects | Ethical principles and policy areas; useful for values framing, not for technical controls |
| **OWASP Top 10 for LLM Applications** | AI security baseline | Any LLM, RAG, or agentic application | Top application risks such as prompt injection, sensitive information disclosure, supply chain, data/model poisoning, improper output handling, excessive agency, system prompt leakage, vector/embedding weaknesses, misinformation, and unbounded consumption |
| **OWASP GenAI Security Project** | Security guidance | Threat modeling and secure design for GenAI | Practical guidance, checklists, and references beyond the Top 10 |
| **MITRE ATLAS** | Adversarial threat knowledge base | Threat models, red-teaming, detection engineering for AI systems | Tactics and techniques used against AI systems, mapped across the attack lifecycle |
| **ISO/IEC 27701 / NIST Privacy Framework** | Privacy management | Personal-data-heavy AI systems | Privacy controls and mapping to GDPR-style obligations |

> Verify the current title, year, and numbering of each standard (for example, whether an edition has been superseded or whether a draft was published). Do not invent clause numbers; state "refer to the current edition" unless the user supplies the text.

---

## 3. Choosing a Proportionate Baseline

| Context | Recommended minimum baseline | Add when |
| :--- | :--- | :--- |
| Internal prototype, no personal data | NIST AI RMF-lite (Govern + Map), OWASP LLM Top 10 awareness | Any external users, personal data, or autonomous tool use |
| Internal production tool with personal data | NIST AI RMF + GDPR/UK GDPR DPIA + OWASP Top 10 for LLM | Scale, special-category data, automated decisions |
| Customer-facing GenAI / agentic product | NIST AI RMF + NIST GenAI Profile + OWASP Top 10 for LLM + MITRE ATLAS threat model | High-impact decisions, model providers, regulated sector |
| High-risk EU AI Act candidate | AI Act obligations + ISO/IEC 42001 (or equivalent QMS) + ISO/IEC 23894 + GDPR DPIA | EU market, public-sector or employment use |
| Enterprise / certification ambition | ISO/IEC 42001 AIMS, ISO/IEC 27001, ISO/IEC 23894, ISO/IEC 22989 vocabulary | Multi-jurisdiction operations, suppliers, audit committee reporting |

Rules of thumb:
- Start with the risk and evidence the project can actually maintain; do not recommend certification to a team without the capacity to run a management system.
- Do not confuse "we use NIST AI RMF" with compliance; it is a voluntary framework.
- Map each recommended control to a legal driver (if known) and to an owner (see `03-roles-and-oversight.md`).

---

## 4. Control Area Mapping (Indicative)

Use this table to connect audit observations to the references. Exact mapping depends on the current edition of each standard.

| Control area (see `04-controls-checklist.md`) | Primary references | Typical evidence |
| :--- | :--- | :--- |
| Inventory and ownership | ISO/IEC 42001 (operational planning), NIST AI RMF Govern/Map | AI system register, owner names, system cards |
| Risk and impact assessment | ISO/IEC 23894, NIST AI RMF Map/Measure/Manage, ISO/IEC 42005, AI Act/GDPR | Risk register, DPIA/FRIA, mitigation plans |
| Data governance | GDPR/UK GDPR, ISO/IEC 42001 Annex A data controls, NIST AI 600-1 | Data classification, lineage, retention schedule, DPA, provenance records |
| Transparency and documentation | AI Act technical documentation/instructions for use, NIST, IEC/ISO guidance | Model/system card, user notice, technical file |
| Human oversight | AI Act deployer duties, NIST human-AI interaction, ISO/IEC 42001 | Approval gates, escalation paths, override logs, reviewer training |
| Agent and model security | OWASP Top 10 for LLM, OWASP GenAI Security, MITRE ATLAS, ISO/IEC 27001 | Threat model, tool permissions, red-team results, guardrail config |
| Monitoring, logging, and audit | NIST AI RMF Measure/Manage, ISO/IEC 42001 performance evaluation, AI Act post-market monitoring | Audit logs, drift/bias metrics, evaluation reports |
| Incident response and redress | AI Act serious-incident reporting, NIS2/DORA, ISO/IEC 42001 | Incident runbook, contacts, post-incident reviews, complaint channel |
| Third-party and vendor management | AI Act GPAI/provider duties, DORA/NIS2 third-party rules, ISO/IEC 42001 | Vendor inventory, due-diligence records, contracts, exit plan |
| Policies, training, governance cadence | ISO/IEC 42001 leadership/competence, NIST Govern | AI policy, training records, committee minutes, review cadence |
| Change management and evaluation | NIST AI RMF, ISO/IEC 42001 operational control | Change approvals, pre-deployment evaluation, versioning, rollback plan |

---

## 5. Evidence Tips

- Prefer artifacts that can be inspected over verbal assurances: dated documents, links, config files, and logs.
- When a framework is recommended, name **what artifact** would satisfy it in this specific project and **who owns** it.
- Flag the difference between "designed" (document exists) and "operating" (evidence of use and review).
