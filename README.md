# Cism-AI-Skill-Pack

Modular AI Agent Skill Pack governed by the **Agentic RSI Protocol (v0.4.0)** and root integrity/quality skills. Pack-level RSI interop layout, commands, and validation gates are documented in [`docs/RSI_INTEROP.md`](docs/RSI_INTEROP.md).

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
│   ├── modern-web-audit-gate/        # Skill #1: Comprehensive 10-Area Website Audit
│   ├── repo-readiness/               # Skill #2: Pre-Push & GitHub Launch Readiness Gate
│   ├── ai-gouvernance-auditor/       # Skill #3: Consultative Multi-Jurisdiction AI Governance Audit
│   └── ai-safety-auditor/            # Skill #4: Independent Evidence-Based AI Safety Evaluation (advisory)
├── scripts/                          # Pack-level tooling (modular skill sync)
├── docs/                             # SSOT task tracking (TASKS.md) + RSI interop guide (RSI_INTEROP.md)
└── evals/                            # RSI evaluation & security audit suite
```

## Pack Catalog

| # | Skill | Path | Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `modern-web-audit-gate` | [skills/modern-web-audit-gate](skills/modern-web-audit-gate/SKILL.md) | Ready (v1.1.0) | 10-area website audit framework (60 checks, 0-100 health score, delta history, RSI Sprint backlog). |
| 2 | `repo-readiness` | [skills/repo-readiness](skills/repo-readiness/SKILL.md) | Ready (v1.0.0) | Pre-push & GitHub launch readiness audit (12 Launch items, 5 non-blocking Extra Credit, 4 blocking Health Pillars). |
| 3 | `ai-gouvernance-auditor` | [skills/ai-gouvernance-auditor](skills/ai-gouvernance-auditor/SKILL.md) | Ready (v1.0.0) | Consultative multi-jurisdiction AI governance audit (EU/US/UK laws, standards, roles, 12 control domains incl. AI safety handoff, evidence scanner, strategy roadmap - advisory only). |
| 4 | `ai-safety-auditor` | [skills/ai-safety-auditor](skills/ai-safety-auditor/SKILL.md) | Ready (v1.0.0) | Independent advisory AI safety evaluation: 8 safety domains / 38 checks from the AI Safety Checklist (permissions, human-in-the-loop, audit logs, rate limits, data guardrails, fallback/fail-safes, review/testing, adversarial behavior), evidence scanner, deterministic findings evaluator, outcome + priority actions, governance handoff. |

## Root Governance Skills Installed

- `response-integrity-auditor`: Adversarial, fact-grounded audit gate for plans, code, and artifacts (AHC-1 gate handoff; RSI profile + deterministic `scripts/response_sidecar.py` helper for `TASK-RESP-XX` backlog, sidecar and journal drafts).
- `cognitive-persona-arbiter`: Anti-drift cognitive regulation and epistemic calibration (RSI profile + `--handoff-out`/`--journal-out` on `--record`).
- `ship-integrity-gate`: 9-check pre-commit/pre-release security & performance gate (AHC-1 gate handoff; RSI profile + `--tasks-out`/`--handoff-out`/`--journal-out`; Agensi package and release ZIP synced).
- `cognitive-heartbeat`: RSI operational heartbeat tracking (read-only aggregator of open AHC-1 handoff threads and open memory journal entries; RSI profile with `capabilities: false`).

## Cross-Skill Handoffs (AHC-1)

Pack and governance skills exchange immutable JSON manifests in `docs/handoffs/HO-YYYYMMDD-NNNN.json` via the RSI handoff bus (synced in `evals/handoff_bus.py`):

```bash
# Emit an AHC-1 manifest draft (validated: task_id, skills, artifacts + sha256, no secrets)
python evals/handoff_bus.py emit --file handoff-draft.json

# Consume inbox / thread / reply (immutable event log, derived status)
python evals/handoff_bus.py inbox --to ai-gouvernance-auditor
python evals/handoff_bus.py thread <HO-ID>
python evals/handoff_bus.py reply <HO-ID> --outcome ACKNOWLEDGED --summary "Received"
python evals/handoff_bus.py validate
```

## Lightweight RSI Interop (Profiles, Sidecars & Memory Journal)

Pack integration guide (profile locations, per-skill flags, mirror policy, sync and merge gates): [`docs/RSI_INTEROP.md`](docs/RSI_INTEROP.md). Canonical protocol contract: [`Agentic-RSI-Protocol/docs/RSI_INTEROP.md`](https://github.com/Cism-Ch/Agentic-RSI-Protocol/blob/main/docs/RSI_INTEROP.md).

Each skill ships `resources/rsi-profile.json` (`schema_version`, `skill`, `domain`, `task_prefix`, `record_prefix`, `handoff_target`, `capabilities`) validated by `validate_pack.py` along with the `SKILL.md` < 200-line ceiling. Skills stay standalone-first; RSI outputs are optional:

```bash
# Web / repo report builder sidecars (TASK-WEB-XX / TASK-GH-XX)
python skills/modern-web-audit-gate/scripts/report_builder.py --findings findings.json \
  --tasks-out audit-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Safety evaluator (TASK-SAFETY-XX, gate mapping, handoff to ai-gouvernance-auditor)
python skills/ai-safety-auditor/scripts/safety_evaluate.py --findings safety-findings.json \
  --tasks-out safety-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Governance observations backlog (TASK-GOV-XX, non-blocking WARN/ALLOW gate)
python skills/ai-gouvernance-auditor/scripts/governance_backlog.py --observations observations.json \
  --tasks-out gov-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Native RSI mirrors (byte-synced from their source repos under .agents/skills/)
python .agents/skills/ship-integrity-gate/scripts/ship_integrity_gate.py \
  --tasks-out ship-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl
python .agents/skills/cognitive-persona-arbiter/scripts/arbiter_audit.py --record \
  --mode deterministic --override true --bottlenecks instruction_conflict \
  --sycophancy-blocked false --confidence 0.93 --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl
python .agents/skills/response-integrity-auditor/scripts/response_sidecar.py --findings response-findings.json \
  --tasks-out resp-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Merge outputs through the host protocol (never edit docs/TASKS.md or docs/memory/ directly)
python evals/rsi_orchestrator.py --rollover
python evals/memory_journal.py append --file journal-drafts.jsonl
python evals/memory_journal.py validate
python evals/memory_journal.py render
```

- **Mirrored native RSI skills:** `ship-integrity-gate` (`TASK-SHIP`/`SHIP`, gate `ALLOW|WARN|BLOCK|ESCALATE`), `cognitive-persona-arbiter` (`TASK-ARB`/`ARB`, no `--tasks-out`, gate mapping on arbitration), `response-integrity-auditor` (`TASK-RESP`/`RESP`, deterministic helper), and `cognitive-heartbeat` (`TASK-HB`/`HB`, read-only aggregator, `capabilities` all `false`). Each ships `resources/rsi-profile.json`; `validate_pack.py` validates the 4 mirrors (profile contract, `SKILL.md` < 200 lines, pure ASCII scripts, valid links).
- **Sidecar (`rsi-handoff.json`):** `schema_version`, `skill`, `mode`, `target`, `generated_at`, `outcome`, `gate`, `artifacts` (with `sha256`), `task_ids`, `handoff` (emit-ready AHC-1 draft), `learning_candidates`, `journal_events`.
- **Memory Journal (`docs/memory/journal.jsonl`):** Append-only `DECISION`, `FINDING`, `LESSON`, `QUESTION`, `TELEMETRY`, `STATUS` events; status is derived via `supersedes`; `docs/memory/MEMORY.md` is generated with `render`. Detailed local run telemetry appends to gitignored `.agents/telemetry/telemetry_history.jsonl`.

## Quick Commands

```bash
# Check RSI protocol status (includes memory journal counters)
python evals/rsi_orchestrator.py --pulse

# Sync modular pack skills into .agents/skills/ for local activation
python scripts/sync_skills.py

# Validate all modular skills, .agents/skills/ sync parity and the 4 native RSI mirrors
python scripts/validate_pack.py
```
