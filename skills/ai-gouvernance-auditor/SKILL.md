---
name: ai-gouvernance-auditor
description: >-
  Consultative, multi-jurisdiction AI governance audit for projects and AI
  systems (EU, US, UK). Maps applicable laws, standards, roles, and controls,
  reviews repository governance evidence, and produces a prioritized governance
  strategy and roadmap without compliance scores or certifications. Use when
  the user asks about AI governance, EU AI Act, GDPR/DPIA, US or UK AI
  obligations, AI inventory, model/system cards, human oversight, agent
  controls, AI policy, or how to organize AI governance strategy in a project.
---

# AI Governance Auditer (Consultative)

Advisory audit and strategy companion for AI governance in a project. It answers three questions:

1. Which laws and frameworks apply to this AI system or project?
2. What governance roles, evidence, and controls exist or are missing?
3. Which governance strategy and roadmap should the team adopt next?

> **Advisory only.** This skill is not legal advice, does not certify compliance, and does not produce a score or blocking verdict. Every regulatory statement must be checked against official sources and qualified counsel.

---

## 1. Scope & Guardrails

- **Jurisdictions (v1):** European Union, United States, United Kingdom. Other jurisdictions are out of scope: state the limitation and recommend local counsel instead of improvising.
- **Output vocabulary:** use `PRESENT`, `ABSENT`, `TO_VERIFY`, `NOT_APPLICABLE` for observations, and `APPLIES`, `LIKELY`, `UNKNOWN`, `NOT_APPLICABLE` for legal applicability. Never write "compliant", "certified", or a numeric score.
- **No fabrication:** cite the inspected file path or command output for every observation. If evidence cannot be inspected, mark `TO_VERIFY`.
- **Reference snapshot:** `2026-12`. Regulations and guidance evolve: attach a "verify against official source" note to every applicability finding.
- **Boundaries:** use `ship-integrity-gate` for security/performance gates, `modern-web-audit-gate` for website audits, and `repo-readiness` for GitHub launch readiness. This skill does not replace them.
- **Companion safety skill:** technical safety evaluation of agents/LLM applications (guardrails, adversarial behavior, fail-safes) belongs to the independent `ai-safety-auditor` skill. Consume its AHC-1 handoffs with `python evals/handoff_bus.py inbox --to ai-gouvernance-auditor`, inspect via `thread <HO-ID>`, and reply via `reply <HO-ID> --outcome ACKNOWLEDGED|RESOLVED|ESCALATED --summary "..."`; then record the `ai_safety` control domain and carry critical/high findings into the governance roadmap.

---

## 2. Execution Modes

1. **Triage Express** *(fast orientation, no repo scan)*
   - Ask the 6 triage questions in Section 4, then deliver a short triage: likely jurisdictions, risk-tier flags, top 3 governance priorities.
2. **Full Consultative Audit** *(project or AI system, evidence-based)*
   - Check incoming handoffs first when the bus exists: `python evals/handoff_bus.py inbox --to ai-gouvernance-auditor`, then inspect each with `thread <HO-ID>` and acknowledge/close via `reply`.
   - Collect evidence hints: `python scripts/governance_scan.py --target <repo> --out governance-scan.json`.
   - Open the flagged files and ask targeted follow-up questions.
   - Walk the 4 branches (Regulation, Standards & frameworks, Roles, Controls) using only the needed references.
   - Produce the report with `resources/governance-audit-template.md` and the strategy roadmap.
3. **Targeted Question** *(single concern)*
   - Load only the relevant reference module(s) from Section 3 and answer with citations, flagging anything `TO_VERIFY`.

---

## 3. Progressive Disclosure Routing

Load only the reference modules needed for the current mode:

| Map Branch | Question it answers | Reference |
| :--- | :--- | :--- |
| Regulation | Which EU/US/UK laws apply, to which role, at which risk tier? | [01-regulation-eu-us-uk.md](./references/01-regulation-eu-us-uk.md) |
| Standards & frameworks | Which voluntary frameworks and AI security baselines should we align with? | [02-standards-and-frameworks.md](./references/02-standards-and-frameworks.md) |
| Roles & oversight | Who is an operator and which internal roles/oversight gates are needed? | [03-roles-and-oversight.md](./references/03-roles-and-oversight.md) |
| Controls | Which governance controls and evidence belong in the project? | [04-controls-checklist.md](./references/04-controls-checklist.md) |
| Strategy | How to prioritize, sequence (30/60/90 days), and measure governance? | [05-strategy-roadmap.md](./references/05-strategy-roadmap.md) |

Supporting assets:
- [governance-controls.json](./resources/governance-controls.json): machine-readable catalog of branches, control domains, and audit questions.
- [governance-audit-template.md](./resources/governance-audit-template.md): consultative report structure.
- [governance_scan.py](./scripts/governance_scan.py): deterministic evidence collector (no scoring).

---

## 4. Triage Questions (Triage Express & Full Audit)

1. **System:** What does the AI system do, who uses it, and are you a provider (product/model) or a deployer (internal use)?
2. **Geography:** Where is the organization established, and where are the system and affected people (EU, US states, UK)?
3. **Data:** Does it process personal data, special-category data, or make automated decisions about people?
4. **Risk domain:** Is it used in a high-impact or regulated context (employment, education, health, finance, essential services, public sector, critical infrastructure)?
5. **Autonomy:** How autonomous is it, including agents that call tools or take irreversible actions? Who approves those actions?
6. **Existing governance:** Is there an AI inventory, policy, risk/impact assessment, named owner, oversight gate, logging, and incident process?

---

## 5. Evidence & Verification Rules

- Treat `governance_scan.py` as an **evidence hint**. `EVIDENCE_FOUND` in the JSON means a matching artifact exists; it does not prove the control works. Open the file before concluding.
- Distinguish **artifact presence** (a document exists) from **operational effectiveness** (named owner, review date, recorded decisions, logs). If only the file exists, use `TO_VERIFY` for effectiveness.
- Use `ABSENT` only after a reasonable scan or explicit user confirmation; otherwise use `TO_VERIFY`.
- For legal applicability, always record: jurisdiction, instrument, role, rationale, confidence (`APPLIES` / `LIKELY` / `UNKNOWN` / `NOT_APPLICABLE`), and "verify by date".
- Never present this skill's output as a legal opinion or as evidence of conformity. Include the disclaimer block from the template.

---

## 6. Deliverable

1. **Applicability map** for EU, US, and UK with rationale and confidence.
2. **Observations** by branch (Regulation, Standards & frameworks, Roles, Controls) with `PRESENT` / `ABSENT` / `TO_VERIFY` and evidence paths.
3. **Governance strategy:** target operating model, quick wins vs structural work, 30/60/90-day roadmap, owners, KPIs, review cadence.
4. **Open questions & disclaimer.**

---

## 7. RSI Integration (Lightweight, Optional)

- **Profile:** Machine-readable contract in [rsi-profile.json](./resources/rsi-profile.json) (`domain: ai_governance`, `task_prefix: TASK-GOV`, `record_prefix: GOV`, `capabilities`).
- **Observations backlog ([governance_backlog.py](./scripts/governance_backlog.py)):** Takes a JSON payload `{"target": "...", "observations": [{"domain": "<control-domain-id>", "status": "PRESENT|ABSENT|TO_VERIFY|NOT_APPLICABLE", "branch": "<optional branch id>", "evidence": "...", "rationale": "...", "action": "..."}]}` validated against `resources/governance-controls.json`. Only `ABSENT` observations generate `TASK-GOV-XX` items (`--tasks-out`); the gate is non-blocking (`WARN` if any `ABSENT`, else `ALLOW`). Never edit `docs/TASKS.md` directly; merge after `python evals/rsi_orchestrator.py --rollover`.
- **Handoff sidecar (`--handoff-out`)** and **journal drafts (`--journal-out`)** follow the pack RSI interop contract: pass `handoff` to `python evals/handoff_bus.py emit --file <draft.json>` and append drafts via `python evals/memory_journal.py append --file <drafts.jsonl>`.
- **Inbox:** `python evals/handoff_bus.py inbox --to ai-gouvernance-auditor` surfaces incoming safety handoffs (domain `ai_safety`).
