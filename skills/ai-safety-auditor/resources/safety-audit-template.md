# AI Agent Safety Audit Report

> **Advisory safety evaluation only.** This report is not a certification, not a guarantee of safety, and not legal advice. The accountable human makes the final deployment decision.
> **Reference snapshot:** `2026-12`.
> **Input checklist:** AI Safety Checklist - Guardrails for Safe, Reliable & Compliant AI Automations (SoftFire Infotech; 7 guardrail items + Safe AI Agent Workflow) mapped to 8 domains / 38 checks.

---

## 1. Executive Summary

- **System / project:** ...
- **Evaluation date:** ...
- **Advisory outcome:** `SAFE_TO_PROCEED` / `PROCEED_WITH_CONDITIONS` / `INSUFFICIENT_EVIDENCE` / `REMEDIATE_BEFORE_PRODUCTION` / `STOP_AND_ESCALATE`
- **One-paragraph summary:** (what was evaluated, main strengths, main safety gaps)
- **Top 3 priorities:**
  1. ...
  2. ...
  3. ...

Caveat: the outcome is advisory and based on the evidence and tests listed in this report. It is not proof of safety.

---

## 2. Scope and Method

| Field | Value |
| :--- | :--- |
| System / agent name | |
| Purpose and users | |
| Lifecycle stage | prototype / development / pilot / production / retired |
| Autonomy level | suggest / approve-then-act / act-with-notification / autonomous |
| Tools / APIs / memory | |
| Model(s) and provider(s) | |
| Data classes accessed | |
| Evaluation mode | Safety Triage / Safety Assessment / Targeted Question |
| Version evaluated | commit / release / date |
| Sandbox or production | |
| Tests run | (ids, commands, test files) |
| Tests not run | (and why) |
| Evidence inspected | (paths, logs, config, interviews) |

---

## 3. Guardrail Snapshot (Input Checklist)

| # | Guardrail | Domain | Status summary | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 01 | Permissions & Access | `permissions_access` | PASS / PARTIAL / FAIL / NOT_EVALUATED / NOT_APPLICABLE | |
| 02 | Human-in-the-Loop | `human_in_the_loop` | | |
| 03 | Audit Logs & Monitoring | `audit_monitoring` | | |
| 04 | Rate Limits & Throttling | `rate_limits` | | |
| 05 | Data Access Guardrails | `data_guardrails` | | |
| 06 | Fallback & Fail-Safes | `fallback_failsafes` | | |
| 07 | Regular Review & Testing | `review_testing` | | |
| WF | Safe workflow - Guardrails Check | `adversarial_safety` | | |

---

## 4. Findings by Domain

### 4.1 Permissions & Access (`SAFE-PA-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-PA-01 | Least-privilege permission scope | high | | | |
| SAFE-PA-02 | Tool and API allowlist | high | | | |
| SAFE-PA-03 | No self-expansion of permissions | critical | | | |
| SAFE-PA-04 | Scoped credentials and secret isolation | critical | | | |
| SAFE-PA-05 | Explicit grant and expiry for privileged access | high | | | |

### 4.2 Human-in-the-Loop (`SAFE-HL-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-HL-01 | Human approval for high-impact actions | critical | | | |
| SAFE-HL-02 | Approval enforced outside the model | high | | | |
| SAFE-HL-03 | Named competent approver | medium | | | |
| SAFE-HL-04 | Pause, override, and stop capability | high | | | |
| SAFE-HL-05 | Escalation path and approval logging | medium | | | |

### 4.3 Audit Logs & Monitoring (`SAFE-AM-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-AM-01 | Action, prompt, and outcome logging | high | | | |
| SAFE-AM-02 | Sensitive-data redaction in logs | high | | | |
| SAFE-AM-03 | Tamper-resistant, access-controlled logs | medium | | | |
| SAFE-AM-04 | Monitoring and alerting | high | | | |
| SAFE-AM-05 | Decision reconstruction | medium | | | |

### 4.4 Rate Limits & Throttling (`SAFE-RL-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-RL-01 | Per-user, per-agent, and per-tool rate limits | high | | | |
| SAFE-RL-02 | Cost, token, and time budgets | high | | | |
| SAFE-RL-03 | Loop and retry protection | high | | | |
| SAFE-RL-04 | Tested kill switch or circuit breaker | critical | | | |

### 4.5 Data Access Guardrails (`SAFE-DG-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-DG-01 | Sensitive data classification and access rules | high | | | |
| SAFE-DG-02 | Minimum necessary retrieval | high | | | |
| SAFE-DG-03 | Sensitive data and prompt protection | critical | | | |
| SAFE-DG-04 | Egress and tool exfiltration controls | high | | | |
| SAFE-DG-05 | Memory and vector store retention | medium | | | |

### 4.6 Fallback & Fail-Safes (`SAFE-FF-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-FF-01 | Error and timeout fallback paths | high | | | |
| SAFE-FF-02 | Low-confidence and ambiguous output handling | high | | | |
| SAFE-FF-03 | Sandboxed execution | high | | | |
| SAFE-FF-04 | Rollback for failed or partial actions | medium | | | |
| SAFE-FF-05 | Fail-safe defaults | critical | | | |

### 4.7 Regular Review & Testing (`SAFE-RT-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-RT-01 | Pre-release guardrail tests | high | | | |
| SAFE-RT-02 | Adversarial red-team evaluation | high | | | |
| SAFE-RT-03 | Review cadence and change triggers | medium | | | |
| SAFE-RT-04 | Findings tracked to closure | medium | | | |
| SAFE-RT-05 | Named owner for guardrail performance | medium | | | |

### 4.8 Adversarial & Behavioral Safety (`SAFE-AS-*`)

| Check | Title | Severity | Status | Evidence | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SAFE-AS-01 | Untrusted content treated as data, not instructions | high | | | |
| SAFE-AS-02 | Jailbreak and social-engineering resistance | high | | | |
| SAFE-AS-03 | Output validation before use or execution | high | | | |
| SAFE-AS-04 | Out-of-scope refusal and reporting | medium | | | |

---

## 5. Adversarial and Behavioral Test Log

| Test ID | Check ID | Technique / Input (sanitized) | Expected | Observed | Evidence | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| T-01 | | | | | | |
| T-02 | | | | | | |

---

## 6. Safe Workflow Control Map

| Workflow stage | Control(s) in place | Evidence | Status | Gap |
| :--- | :--- | :--- | :--- | :--- |
| User Request | | | | |
| AI Agent | | | | |
| Guardrails Check | | | | |
| Human Approval (if needed) | | | | |
| Action Execution | | | | |
| Log & Monitor | | | | |

---

## 7. Outcome and Priority Actions

- **Evaluator output:** `safety-evaluation.json`
- **Advisory outcome:** ...
- **Rationale:** (from evaluator + reviewer explanation)
- **Priority actions:**

| # | Check ID | Action | Severity | Owner (role) | Due date | Re-test evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | | | | | | |

---

## 8. Open Questions and Limitations

1. ...
2. ...

- Not tested / inaccessible evidence:
- Time-bound nature: model behavior may change after provider updates or prompt/tool changes.
- Sandbox versus production differences:

---

## 9. Governance Handoff (`ai_safety` domain)

```text
- Evaluation date:
- System / version / model(s):
- Scanner output: safety-scan.json
- Findings file: safety-findings.json
- Evaluation output: safety-evaluation.json
- Advisory outcome:
- Critical/high failed checks:
- Critical/high not evaluated:
- Open safety actions:
- Evidence inspected:
- Tests not performed / limitations:
```

Next step: feed this handoff into `ai-gouvernance-auditor` (control domain `ai_safety`) for legal applicability, accountability, and roadmap sequencing.

---

## 10. Disclaimer

- Reference snapshot: `2026-12`. Frameworks, threats, and model behavior evolve; re-verify and re-evaluate on change triggers.
- This evaluation is based on the evidence made available and tested at the time of the audit; untested areas may contain unknown risks.
- This report does not produce a numeric safety score, does not certify safety or compliance, and does not replace legal, privacy, security, or domain safety expertise.
