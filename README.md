# Cism-AI-Skill-Pack

Modular AI Agent Skill Pack governed by the **Agentic RSI Protocol (v0.4.0)** and root integrity/quality skills.

## Repository Architecture

```text
Cism-AI-Skill-Pack/
├── .agents/                          # Root governance & active workspace skills
│   ├── prompts/                      # RSI specialist & meta-optimizer prompts
│   ├── rules/                        # Immutable system_core & modular rules
│   ├── skills/                       # Installed governance + synced pack skills
│   │   ├── cognitive-heartbeat/
│   │   ├── cognitive-persona-arbiter/
│   │   ├── response-integrity-auditor/
│   │   └── ship-integrity-gate/
│   └── workflows/                    # RSI workflows (/rsi-feature, /reset-rsi)
├── skills/                           # Modular Pack Registry (1 directory = 1 skill)
│   └── website-audit/                # Skill #1: Comprehensive 10-Area Website Audit
├── scripts/                          # Pack-level tooling (modular skill sync)
├── docs/                             # SSOT task tracking (TASKS.md)
└── evals/                            # RSI evaluation & security audit suite
```

## Pack Catalog

| # | Skill | Path | Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `website-audit` | [skills/website-audit](skills/website-audit/SKILL.md) | Ready (v1.0.0) | 10-area website audit framework (60 checks, 0-100 health score, Quick Wins, 4-step Action Plan). |

## Root Governance Skills Installed

- `response-integrity-auditor`: Adversarial, fact-grounded audit gate for plans, code, and artifacts.
- `cognitive-persona-arbiter`: Anti-drift cognitive regulation and epistemic calibration.
- `ship-integrity-gate`: 9-check pre-commit/pre-release security & performance gate.
- `cognitive-heartbeat`: RSI operational heartbeat tracking.

## Quick Commands

```bash
# Check RSI protocol status
python evals/rsi_orchestrator.py --pulse

# Sync modular pack skills into .agents/skills/ for local activation
python scripts/sync_skills.py

# Validate all modular skills and .agents/skills/ sync parity
python scripts/validate_pack.py
```
