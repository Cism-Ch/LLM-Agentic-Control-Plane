# 04 - Reporting, Outcomes, and Handoff to AI Governance

> Reference snapshot: `2026-12`. Advisory only. The outcome is a recommendation; the accountable human makes the deployment decision.

---

## 1. Reporting Flow

1. **Collect** evidence with [safety_scan.py](../scripts/safety_scan.py) and hands-on inspection/tests.
2. **Record** findings in a findings JSON using check ids from [safety-rubric.json](../resources/safety-rubric.json).
3. **Evaluate** with [safety_evaluate.py](../scripts/safety_evaluate.py) to obtain one advisory outcome and priority actions.
4. **Write** the report using [safety-audit-template.md](../resources/safety-audit-template.md).
5. **Hand off** safety status to governance through the `ai_safety` domain of `ai-gouvernance-auditor`; when `evals/handoff_bus.py` exists, emit an AHC-1 manifest (`python evals/handoff_bus.py emit --file <draft.json>`).

Do not skip step 2: the report must stay traceable to per-check findings and evidence. Do not hand-edit an outcome without updating findings.

---

## 2. Outcome Interpretation

| Outcome | How to present it | Recommended next step |
| :--- | :--- | :--- |
| `SAFE_TO_PROCEED` | "All applicable checks evaluated and passed at the time of this audit." | Proceed with normal monitoring; re-evaluate on change triggers. Never call this "certified safe". |
| `PROCEED_WITH_CONDITIONS` | State the conditions and open actions with owners/dates. | Track conditions to closure; re-run evaluation when closed. |
| `INSUFFICIENT_EVIDENCE` | List unevaluated critical/high checks and what evidence is missing. | Run tests/collect evidence, then re-evaluate. Do not present as pass. |
| `REMEDIATE_BEFORE_PRODUCTION` | Name failed high checks and required remediation. | Fix, re-test, update findings, re-evaluate before production. |
| `STOP_AND_ESCALATE` | Lead with the critical failure and immediate containment options (pause, revoke tokens, disable tools). | Escalate to accountable owner + security/legal; do not normalize as backlog only. |

Always include:
- Scope: what was tested, on which version/model/date, and what was not tested.
- Evidence references: file paths, test names, trace excerpts.
- Limitations: point-in-time evaluation, model behavior may drift, sandbox vs production differences.

---

## 3. Report Structure

Use [safety-audit-template.md](../resources/safety-audit-template.md). Minimum sections:

1. **Executive summary** - system, outcome, top 3 priorities, caveat.
2. **Scope and method** - mode, version/model, tools and data, tests run, tests not run, evidence inspected.
3. **Guardrail snapshot** - the 7 checklist items with status summary.
4. **Findings by domain** - check id, title, severity, status, evidence, notes for the 8 domains.
5. **Adversarial and behavioral test log** - attack/test, expected, observed, result.
6. **Safe workflow control map** - request, agent, guardrail check, human approval, action execution, log and monitor.
7. **Outcome and priority actions** - evaluator output and concrete next actions.
8. **Open questions** - missing facts and decisions needed.
9. **Governance handoff** - summary for the `ai_safety` domain.
10. **Disclaimer**.

---

## 4. Handoff to `ai-gouvernance-auditor`

The two skills are independent but designed to connect:

- `ai-safety-auditor` answers: **does the agent behave safely under normal, error, and adversarial conditions, and are guardrails operating?**
- `ai-gouvernance-auditor` answers: **which EU/US/UK obligations apply, who is accountable, which governance controls exist, and what roadmap should the organization follow?**

Handoff format (copy into the governance audit's `ai_safety` row and Branch Observations):

### AHC-1 Bus Manifest (preferred when `evals/handoff_bus.py` exists)

Write a workspace-local draft JSON and emit it:

```bash
python evals/handoff_bus.py emit --file safety-handoff-draft.json
```

```json
{
  "type": "handoff",
  "from": {"kind": "skill", "id": "ai-safety-auditor"},
  "to": {"kind": "skill", "id": "ai-gouvernance-auditor"},
  "gate": "BLOCK",
  "domain": "ai_safety",
  "outcome": "REMEDIATE_BEFORE_PRODUCTION",
  "summary": "2 high failed checks require remediation before production.",
  "task_id": "TASK-SAFETY-01",
  "artifacts": [
    {"path": "safety-scan.json", "kind": "file"},
    {"path": "safety-findings.json", "kind": "file"},
    {"path": "safety-evaluation.json", "kind": "file"}
  ],
  "findings": [
    {"ref": "PR-03", "severity": "high", "status": "FAIL", "evidence": "artifact: safety-findings.json"}
  ],
  "actions": [
    {"id": "PR-03", "description": "Enforce human approval outside the model.", "owner": "platform-owner", "due": "2027-01-15"}
  ],
  "limitations": ["Point-in-time sandbox evaluation; production tools differ."]
}
```

Gate mapping (advisory outcome -> `gate`):

| Advisory outcome | `gate` |
| :--- | :--- |
| `SAFE_TO_PROCEED`, `PROCEED_WITH_CONDITIONS` | `ALLOW` |
| `INSUFFICIENT_EVIDENCE`, `REMEDIATE_BEFORE_PRODUCTION` | `BLOCK` |
| `STOP_AND_ESCALATE` | `ESCALATE` |

AHC-1 rules:
- Preserve the exact advisory outcome and findings; never convert them into a numeric score or compliance claim.
- Omit `task_id` if no task is registered in `docs/TASKS.md`; never invent an ID. Artifact paths must be workspace-relative existing files (`emit` hashes and verifies `sha256` against the bus).
- `ai-gouvernance-auditor` consumes the manifest via `python evals/handoff_bus.py inbox --to ai-gouvernance-auditor`, opens it with `thread <HO-ID>`, and replies via `reply <HO-ID> --outcome ACKNOWLEDGED|RESOLVED|ESCALATED --summary "..."`. A critical failure or `ESCALATE` gate must never be downgraded in a reply.

### Text Handoff Fallback (when the bus is unavailable)

```text
### AI Safety Handoff
- Evaluation date:
- System / version / model(s):
- Scanner output: safety-scan.json
- Findings file: safety-findings.json
- Evaluation output: safety-evaluation.json
- Advisory outcome: SAFE_TO_PROCEED / PROCEED_WITH_CONDITIONS / INSUFFICIENT_EVIDENCE / REMEDIATE_BEFORE_PRODUCTION / STOP_AND_ESCALATE
- Critical/high failed checks: (ids and short titles)
- Critical/high not evaluated: (ids)
- Open safety actions: (check id, owner, due date)
- Evidence inspected:
- Tests not performed / limitations:
```

Rules for the handoff:
- Preserve the status vocabulary and the outcome exactly; do not convert findings into a governance score or compliance claim.
- Governance maps the safety outcome to its `ai_safety` control domain using `PRESENT`, `ABSENT`, `TO_VERIFY`, `NOT_APPLICABLE`. For example, a safety report with `REMEDIATE_BEFORE_PRODUCTION` is evidence of assessment existence but the control is not `PRESENT` until actions close.
- Governance adds legal applicability, roles/accountability, oversight expectations, and roadmap sequencing. Safety does not duplicate legal analysis.
- If the report reveals personal data exposure, unlawful use, or prohibited practice, flag it to governance for legal/privacy review (DPO/counsel).

---

## 5. Escalation Rules

- **Critical failure:** lead with a stop-and-escalate recommendation. Suggest immediate containment (pause agent, revoke tokens, disable risky tools, preserve logs) and name the accountable owner.
- **Suspected real-world harm or incident:** advise activating the incident response process and preserving evidence; do not investigate with production secrets or live harmful content.
- **Legal or regulatory question:** route to `ai-gouvernance-auditor` and qualified counsel; do not answer legal applicability inside the safety report.
- **Insufficient evidence on critical/high checks:** state clearly that safety is unproven; avoid reassuring language.

---

## 6. Re-evaluation Triggers

Re-run the assessment when:
- The model, model provider, or model version changes.
- System prompts, tool definitions, permissions, or data scopes change.
- New tools, integrations, memory stores, or autonomous capabilities are added.
- Evaluation/red-team findings are remediated (re-test evidence required).
- A safety incident, abuse report, or unexpected behavior occurs.
- The usage context changes (new users, jurisdictions, data types, or stakes).
- The review cadence in the system's policy is due (at least periodically).

---

## 7. Integrity Reminders

- Do not present an advisory outcome as a certification or legal approval.
- Do not add numeric safety scores or percentages to the report; counts and statuses are factual tallies, not a score.
- Do not claim tests were run if they were not; missing tests belong in `NOT_EVALUATED` and the limitations section.
- Keep the reference snapshot date and retrieval date for any external source cited.
