# 04 - Controls Checklist and Evidence Catalog

> Reference snapshot: `2026-12`. This module is the operational core of the audit. It lists the 12 governance control domains, the questions to ask, and the evidence expected. Presence of a document is **not** proof of an effective control.

The machine-readable version lives in [governance-controls.json](../resources/governance-controls.json) and is read by [governance_scan.py](../scripts/governance_scan.py) to generate neutral evidence hints.

---

## 1. Status Vocabulary

| Status | Meaning |
| :--- | :--- |
| `PRESENT` | The artifact exists **and** was inspected; owner and review date confirmed |
| `ABSENT` | Reasonable scan/confirmation found no artifact or practice |
| `TO_VERIFY` | Artifact hinted or claimed but not inspected, or effectiveness unconfirmed |
| `NOT_APPLICABLE` | Scope exclusion confirmed for this control |

---

## 2. Control Domains

### 2.1 AI Inventory and Ownership (`inventory`)

**Questions:**
- Is there a single register of AI systems, models, and use cases?
- Does each entry name a business owner, technical owner, purpose, lifecycle stage, data types, and risk tier?
- Are third-party / embedded AI features included (copilots, APIs, agents, model providers)?
- Is the inventory reviewed on a schedule and when new systems are introduced?

**Typical evidence:** `AI_INVENTORY.md`, `model-registry`, `ai-systems.yaml`, owner columns in a register, tickets or review minutes.
**Likely references:** ISO/IEC 42001 operational planning, NIST AI RMF Govern/Map, AI Act provider/deployer documentation.

### 2.2 Risk and Impact Assessment (`risk_assessment`)

**Questions:**
- Is there a documented risk assessment for each AI system, proportionate to its risk tier?
- If personal data is processed, is a DPIA completed or screened out with a recorded rationale?
- Is a fundamental-rights impact assessment (FRIA) required and performed for applicable EU uses?
- Are mitigations assigned to owners with due dates, and re-assessed on change?
- Does the assessment cover affected groups, misuse, and human-rights impacts?

**Typical evidence:** risk register, DPIA/PIA, FRIA, impact assessment, mitigation tracker.
**Likely references:** ISO/IEC 23894, NIST AI RMF Map/Measure/Manage, GDPR Art. 35, AI Act (where applicable).

### 2.3 Data Controls (`data_controls`)

**Questions:**
- Is data classified (public/internal/confidential/personal/special category), with retention and deletion rules?
- Is there a lawful basis and a processing record for personal data, plus processor agreements?
- Is training/fine-tuning data provenance, licensing, and quality documented? Is bias tested?
- Are prompts, logs, and retrieval stores protected from leaking personal or secret data?
- Are cross-border transfers and subprocessors documented?

**Typical evidence:** data classification, retention policy, records of processing, DPIA, data lineage, DPA/subprocessor list.
**Likely references:** GDPR/UK GDPR, ISO/IEC 42001 Annex A data controls, NIST AI 600-1.

### 2.4 Transparency and Documentation (`transparency_docs`)

**Questions:**
- Is there a model card or system card describing purpose, limits, evaluation results, and known risks?
- Are users informed when interacting with AI and when content is synthetic (where required)?
- Are instructions for use and technical documentation available to deployers/operators?
- Are claims about the system accurate and non-deceptive (FTC-style)?
- Is the documentation versioned with the system?

**Typical evidence:** model/system cards, datasheets, user notice, transparency page, technical file, release notes.
**Likely references:** AI Act transparency/technical documentation, NIST AI RMF, ISO/IEC 22989 vocabulary.

### 2.5 Human Oversight (`human_oversight`)

**Questions:**
- Are high-impact or irreversible actions gated by a named human approver?
- Can reviewers override, pause, or stop the system, and has this been tested?
- Are escalation paths and reviewer training documented?
- Are review decisions and overrides logged?
- Are fully automated decisions with significant effects avoided or safeguarded?

**Typical evidence:** approval policy/gate design, escalation contacts, reviewer roster, training records, override logs.
**Likely references:** AI Act human oversight duties, GDPR Art. 22, UK ICO guidance, ISO/IEC 42001.

### 2.6 AI and Agent Security (`agent_controls`)

**Questions:**
- Is there a threat model for LLM/agent risks (prompt injection, excessive agency, data exfiltration)?
- Are tools and credentials least-privilege, scoped, allowlisted, and sandboxed?
- Are model inputs/outputs validated and are secrets kept out of prompts and logs?
- Is there a tested kill switch / token revocation path and human approval for risky tool calls?
- Is the supply chain (providers, models, plugins) assessed and tracked?

**Typical evidence:** threat model, OWASP LLM checklist, red-team report, agent permissions matrix, guardrail configuration.
**Likely references:** OWASP Top 10 for LLM Applications, MITRE ATLAS, NIST AI 600-1, ISO/IEC 27001.

### 2.7 Monitoring, Logging, and Audit (`monitoring_audit`)

**Questions:**
- Are inputs, outputs, tool calls, and decisions logged with retention and access controls?
- Are quality, drift, bias, and incident metrics monitored with alert thresholds?
- Are pre-deployment evaluations (red-teaming, benchmarks) documented and repeated on change?
- Is there a post-market / production monitoring process and periodic review?
- Can logs reconstruct a decision for audit or complaint handling?

**Typical evidence:** logging policy/config, monitoring dashboards or metrics plan, evaluation reports, audit trail samples, post-market plan.
**Likely references:** NIST AI RMF Measure/Manage, ISO/IEC 42001 performance evaluation, AI Act post-market monitoring.

### 2.8 Incident Response and Redress (`incident_response`)

**Questions:**
- Is there an AI-specific incident runbook (harm, leak, malfunction, misuse, prompt injection)?
- Are roles, contacts, severity levels, and reporting deadlines defined (including regulatory reporting where applicable)?
- Is there a channel for affected people to report issues or contest decisions?
- Are incidents and complaints tracked to closure with lessons learned?

**Typical evidence:** incident response plan, serious-incident procedure, vulnerability disclosure policy, complaint/redress channel, post-incident reviews.
**Likely references:** AI Act serious-incident reporting, NIS2/DORA where applicable, ISO/IEC 42001.

### 2.9 Third-Party and Vendor Management (`vendor_management`)

**Questions:**
- Is there an inventory of AI vendors, model providers, and subprocessors?
- Is due diligence performed (security, privacy, model documentation, data use/training terms)?
- Are contracts covering data use, retention, audit rights, incident notification, and exit/failover?
- Are vendor changes monitored and re-assessed?

**Typical evidence:** vendor register, due-diligence checklist, DPA/SCCs, model provider terms, exit plan.
**Likely references:** AI Act provider/GPAI duties, DORA/NIS2 third-party rules where applicable, ISO/IEC 42001.

### 2.10 Policies, Training, and Governance Cadence (`policies_training`)

**Questions:**
- Is there an AI policy (acceptable use, prohibited uses, approval process, roles)?
- Do employees, developers, and reviewers receive AI governance training?
- Does a governance body meet regularly with a charter, agenda, and decision log?
- Are policies reviewed, communicated, and enforced?

**Typical evidence:** AI policy, acceptable-use policy, responsible-AI charter, training records, committee minutes/charter.
**Likely references:** NIST AI RMF Govern, ISO/IEC 42001 leadership and competence.

### 2.11 Change Management and Evaluation (`change_management`)

**Questions:**
- Are model, prompt, and provider changes versioned and approved before deployment?
- Is there a pre-deployment evaluation gate with acceptance criteria and rollback?
- Are significant changes re-assessed for risk, privacy, and security?

**Typical evidence:** release/change checklist, versioning conventions, evaluation reports, rollback plan.
**Likely references:** NIST AI RMF, ISO/IEC 42001 operational control, ISO/IEC 27001 change management.

### 2.12 AI Safety Assessment and Guardrails (`ai_safety`)

**Companion skill:** use the independent `ai-safety-auditor` skill for the technical evaluation. It provides 8 safety domains / 38 checks ([safety-rubric.json](../../ai-safety-auditor/resources/safety-rubric.json)), an evidence scanner (`safety_scan.py`), a findings evaluator (`safety_evaluate.py`), and a report template. This governance domain records the handoff and turns it into accountability and roadmap items; it does not replace the safety evaluation.

**Questions:**
- Has the AI agent or LLM application been evaluated with the companion `ai-safety-auditor` skill (permissions, human-in-the-loop, audit logs, rate limits, data guardrails, fallback/fail-safes, review/testing, adversarial behavior)?
- What is the recorded advisory outcome (`SAFE_TO_PROCEED`, `PROCEED_WITH_CONDITIONS`, `INSUFFICIENT_EVIDENCE`, `REMEDIATE_BEFORE_PRODUCTION`, `STOP_AND_ESCALATE`), and are critical/high failures or unevaluated checks tracked with owners and dates?
- Are safety assessments repeated on schedule and after changes to model, prompts, tools, permissions, or data?
- Is there a named owner accountable for guardrail performance and human oversight of agent actions?

**Typical evidence:** safety audit report, `safety-scan.json`, `safety-findings.json`, `safety-evaluation.json`, test logs, guardrail configuration, kill-switch drill record, closure tracking.
**Likely references:** `ai-safety-auditor` companion skill, AI Safety Checklist (7 guardrails + Safe AI Agent Workflow), NIST AI RMF / AI 600-1, OWASP LLM Top 10, MITRE ATLAS.
**Handoff rule:** feed the safety outcome and open actions into this domain; do not convert them into a compliance score. If the outcome is `STOP_AND_ESCALATE` or `REMEDIATE_BEFORE_PRODUCTION`, the governance roadmap must treat it as a priority action with a named owner. When the RSI engine is present, consume the `ai-safety-auditor` manifest with `python evals/handoff_bus.py inbox --to ai-gouvernance-auditor`, inspect with `thread <HO-ID>`, and record receipt/closure with `reply <HO-ID> --outcome ACKNOWLEDGED|RESOLVED|ESCALATED --summary "..."`.

---

## 3. Using the Evidence Scanner

```bash
python scripts/governance_scan.py --target <repo-path> --out governance-scan.json
```

What the scanner does:
- Walks files, skipping dependency/build/VCS directories.
- Matches document/config file names against control-domain keywords from `governance-controls.json`.
- Detects common AI/agent library signals in manifests and source files.
- Prints neutral JSON: evidence paths, AI signals, and domains with/without hints.

What the scanner does **not** do:
- It does not read document contents to judge quality.
- It does not score, rank, or issue a compliance verdict.
- It does not replace opening the file, interviewing the owner, or legal analysis.

Interpretation rules:
- `EVIDENCE_FOUND` -> open the file and assign `PRESENT` or `TO_VERIFY` (if effectiveness is unconfirmed).
- `NO_EVIDENCE` -> assign `ABSENT` only after a reasonable search or user confirmation; otherwise `TO_VERIFY`.
- If the repository is not the whole organization, ask where governance artifacts live outside the repository (wiki, GRC tool, shared drive) instead of declaring them absent.
