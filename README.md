# LLM-Agentic-Control-Plane (L-A-C-P)

> **Lead. Audit. Control. Prove.** — Pack version `0.5.0` — Architecture details in [`docs/LACP_ARCHITECTURE.md`](docs/LACP_ARCHITECTURE.md).

Modular AI Agent Control Plane governed by the **Agentic RSI Protocol (v0.4.0)**. It ships **9 skills** in a unified registry under `skills/<name>/` (5 pack-authored + 4 native-sourced RSI skills), synced to `.agents/skills/<name>/` and distributable to local or remote target repositories.

## Documentation Map

| Document | Contents |
| :--- | :--- |
| [`docs/LACP_ARCHITECTURE.md`](docs/LACP_ARCHITECTURE.md) | The 5 control-plane subsystems, architecture diagram and skill roles. |
| [`docs/RSI_INTEROP.md`](docs/RSI_INTEROP.md) | RSI profiles, per-skill CLI flags, sidecar/journal formats, host merge workflow, sync and validation gates. |
| [`docs/TASKS.md`](docs/TASKS.md) | Single-source task ledger, sprint history and acceptance criteria. |
| [`docs/memory/MEMORY.md`](docs/memory/MEMORY.md) | Generated view of durable decisions and lessons from the append-only memory journal. |
| [`.agents/rules/modules/skill_pack.md`](.agents/rules/modules/skill_pack.md) | Modular pack invariants and rules (`R-PACK-01`..`R-PACK-07`). |
| [`AGENTS.md`](AGENTS.md) | Agent operating protocol, task tracking and required pre-commit gates. |

## Repository Architecture

```text
LLM-Agentic-Control-Plane/
├── .agents/                          # Root governance & active workspace skills
│   ├── prompts/                      # RSI specialist & meta-optimizer prompts
│   ├── rules/                        # Immutable system_core & modular rules
│   ├── skills/                       # Mirrored copies of all 9 skills from skills/
│   └── workflows/                    # RSI workflows (/rsi-feature, /reset-rsi)
├── skills/                           # Modular Pack Registry (1 directory = 1 skill; 9 total)
│   ├── modern-web-audit-gate/        # Skill #1: Comprehensive 10-Area Website Audit
│   ├── repo-readiness/               # Skill #2: Pre-Push & GitHub Launch Readiness Gate
│   ├── ai-gouvernance-auditor/       # Skill #3: Consultative Multi-Jurisdiction AI Governance Audit
│   ├── ai-safety-auditor/            # Skill #4: Independent Evidence-Based AI Safety Evaluation (advisory)
│   ├── mcp-skill-supply-chain-gate/  # Skill #5: Static Supply-Chain Gate for Skills & MCP Servers
│   ├── ship-integrity-gate/          # Skill #6: Native RSI pre-commit/pre-release gate (modularized)
│   ├── cognitive-persona-arbiter/    # Skill #7: Native RSI anti-drift cognitive regulation
│   ├── response-integrity-auditor/   # Skill #8: Native RSI adversarial response audit
│   └── cognitive-heartbeat/          # Skill #9: Native RSI operational heartbeat (read-only)
├── scripts/                          # Pack tooling (sync_skills.py, validate_pack.py)
├── docs/                             # Architecture, RSI interop guide, TASKS.md and memory/
└── evals/                            # RSI evaluation, telemetry, security audit suite
```

## Pack Catalog

| # | Skill | Path | Status | Description |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `modern-web-audit-gate` | [skills/modern-web-audit-gate](skills/modern-web-audit-gate/SKILL.md) | Ready (v1.1.0) | 10-area website audit framework (60 checks, 0-100 health score, delta history, RSI Sprint backlog). |
| 2 | `repo-readiness` | [skills/repo-readiness](skills/repo-readiness/SKILL.md) | Ready (v1.0.0) | Pre-push & GitHub launch readiness audit (12 Launch items, 5 non-blocking Extra Credit, 4 blocking Health Pillars). |
| 3 | `ai-gouvernance-auditor` | [skills/ai-gouvernance-auditor](skills/ai-gouvernance-auditor/SKILL.md) | Ready (v1.0.0) | Consultative multi-jurisdiction AI governance audit (EU/US/UK laws, standards, roles, 12 control domains incl. AI safety handoff, evidence scanner, strategy roadmap - advisory only). |
| 4 | `ai-safety-auditor` | [skills/ai-safety-auditor](skills/ai-safety-auditor/SKILL.md) | Ready (v1.0.0) | Independent advisory AI safety evaluation: 8 safety domains / 38 checks from the AI Safety Checklist (permissions, human-in-the-loop, audit logs, rate limits, data guardrails, fallback/fail-safes, review/testing, adversarial behavior), evidence scanner, deterministic findings evaluator, outcome + priority actions, governance handoff. |
| 5 | `mcp-skill-supply-chain-gate` | [skills/mcp-skill-supply-chain-gate](skills/mcp-skill-supply-chain-gate/SKILL.md) | Ready (v1.0.0) | Static supply-chain security gate for third-party skills & MCP servers: zero-dependency offline baseline (Python AST, prompt-injection/exfiltration heuristics, MCP config hygiene, redacted secrets) + optional Cisco Skill Scanner & NVIDIA SkillSpector (OSV.dev) orchestration, SARIF 2.1.0 output, CI template, and RSI handoff to `ai-safety-auditor`. |
| 6 | `ship-integrity-gate` | [skills/ship-integrity-gate](skills/ship-integrity-gate/SKILL.md) | Ready (native-sourced, modularized) | 9-check pre-commit/pre-release security & performance gate (CVEs, secrets, assets, N+1, LCP, RLS, Server Actions, webhooks, migrations, env sync); AHC-1 gate handoff + RSI profile/sidecars. |
| 7 | `cognitive-persona-arbiter` | [skills/cognitive-persona-arbiter](skills/cognitive-persona-arbiter/SKILL.md) | Ready (native-sourced, modularized) | Anti-drift cognitive regulation, deterministic mode routing, sycophancy blocking, epistemic calibration; RSI profile + `--record` sidecar/journal outputs. |
| 8 | `response-integrity-auditor` | [skills/response-integrity-auditor](skills/response-integrity-auditor/SKILL.md) | Ready (native-sourced, modularized) | Adversarial, fact-grounded audit gate for plans, code, and artifacts; AHC-1 gate handoff + deterministic `scripts/response_sidecar.py` helper. |
| 9 | `cognitive-heartbeat` | [skills/cognitive-heartbeat](skills/cognitive-heartbeat/SKILL.md) | Ready (native-sourced, modularized) | RSI operational heartbeat tracking (read-only aggregator of open AHC-1 handoff threads and open memory journal entries; `capabilities` all `false`). |

## Native RSI Skills (Modularized)

The 4 native RSI skills now live in the modular registry under `skills/<name>/` alongside the 5 pack-authored skills, are mirrored to `.agents/skills/<name>/` by `scripts/sync_skills.py`, and deploy to targets with `--sync-to`/`--init-target`/`--sync-all` like the other pack skills. `--refresh-native` pulls upstream updates from their native source repositories into `skills/<name>/` and refreshes the `.agents/skills/` mirrors.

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

Each of the 9 skills ships `resources/rsi-profile.json` (`schema_version`, `skill`, `domain`, `task_prefix`, `record_prefix`, `handoff_target`, `capabilities`) validated by `validate_pack.py` along with the `SKILL.md` < 200-line ceiling. Skills stay standalone-first; RSI outputs are optional:

```bash
# Web / repo report builder sidecars (TASK-WEB-XX / TASK-GH-XX)
python skills/modern-web-audit-gate/scripts/report_builder.py --findings findings.json \
  --tasks-out audit-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# MCP / skill supply-chain gate (TASK-MCP-XX, handoff to ai-safety-auditor)
python skills/mcp-skill-supply-chain-gate/scripts/supply_chain_gate.py --target ./skill-dir --skip-external \
  --tasks-out mcp-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Safety evaluator (TASK-SAFETY-XX, gate mapping, handoff to ai-gouvernance-auditor)
python skills/ai-safety-auditor/scripts/safety_evaluate.py --findings safety-findings.json \
  --tasks-out safety-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Governance observations backlog (TASK-GOV-XX, non-blocking WARN/ALLOW gate)
python skills/ai-gouvernance-auditor/scripts/governance_backlog.py --observations observations.json \
  --tasks-out gov-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Native-sourced RSI skills (same files as their .agents/skills/<name>/ mirrors)
python skills/ship-integrity-gate/scripts/ship_integrity_gate.py \
  --tasks-out ship-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl
python skills/cognitive-persona-arbiter/scripts/arbiter_audit.py --record \
  --mode deterministic --override true --bottlenecks instruction_conflict \
  --sycophancy-blocked false --confidence 0.93 --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl
python skills/response-integrity-auditor/scripts/response_sidecar.py --findings response-findings.json \
  --tasks-out resp-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Merge outputs through the host protocol (never edit docs/TASKS.md or docs/memory/ directly)
python evals/rsi_orchestrator.py --rollover
python evals/memory_journal.py append --file journal-drafts.jsonl
python evals/memory_journal.py validate
python evals/memory_journal.py render
```

- **Native-sourced RSI skills (modularized):** `ship-integrity-gate` (`TASK-SHIP`/`SHIP`, gate `ALLOW|WARN|BLOCK|ESCALATE`), `cognitive-persona-arbiter` (`TASK-ARB`/`ARB`, no `--tasks-out`, gate mapping on arbitration), `response-integrity-auditor` (`TASK-RESP`/`RESP`, deterministic helper), and `cognitive-heartbeat` (`TASK-HB`/`HB`, read-only aggregator, `capabilities` all `false`). Each lives in `skills/<name>/` and is mirrored to `.agents/skills/<name>/`; `validate_pack.py` validates all 9 skills (profiles, `SKILL.md` < 200 lines, pure ASCII scripts, valid links and mirror parity).
- **Sidecar (`rsi-handoff.json`):** `schema_version`, `skill`, `mode`, `target`, `generated_at`, `outcome`, `gate`, `artifacts` (with `sha256`), `task_ids`, `handoff` (emit-ready AHC-1 draft), `learning_candidates`, `journal_events`.
- **Memory Journal (`docs/memory/journal.jsonl`):** Append-only `DECISION`, `FINDING`, `LESSON`, `QUESTION`, `TELEMETRY`, `STATUS` events; status is derived via `supersedes`; `docs/memory/MEMORY.md` is generated with `render`. Detailed local run telemetry appends to gitignored `.agents/telemetry/telemetry_history.jsonl`.

## Multi-Target Skill Distribution

`scripts/sync_skills.py` distributes all 9 modular pack skills from `skills/` (5 pack-authored + 4 native-sourced RSI skills) into target repositories under `.agents/skills/<name>/`, excluding caches (`.git`, `__pycache__`, `*.pyc`, `.pytest_cache`):

- `--sync-to <TARGET_DIR_OR_GIT_URL>`: update an existing local project directory, or clone a remote git repository, install the skills, commit, and push only when files changed.
- `--init-target <NEW_TARGET_DIR>`: create a new local project directory and install all pack skills (remote targets must already exist).
- `--sync-targets`: list locally registered targets (gitignored registry `.agents/telemetry/skill_sync_targets.json`).
- `--sync-all`: re-distribute to every registered local or remote target.
- `--refresh-native`: refresh the 4 native RSI skills in `skills/<name>/` from their source repositories, then sync `.agents/skills/<name>/` mirrors (`ship-integrity-gate`, `cognitive-persona-arbiter`, `response-integrity-auditor` have default remotes; pass `--native-source cognitive-heartbeat=<local-path-or-git-url>` for the heartbeat source, which has no remote).
- `--skill <name>`: restrict the operation to one skill; `--dry-run`: preview without writing, committing, or pushing.

Targets are resolved and validated (no symlinks, pack source repo, filesystem root/home, system/credential directories, or literal credentials in remote URLs). Custom skills already present in a target are preserved. The registry `.agents/telemetry/skill_sync_targets.json` is local and gitignored.

## Validation & Quality Gates

```bash
python scripts/sync_skills.py                        # sync all 9 skills -> .agents/skills/ mirrors
python scripts/validate_pack.py                      # 9 modular skills + profiles + mirror parity
python -m unittest discover -s evals/tests -p "test_*.py"
python evals/memory_journal.py validate              # memory journal integrity + evidence sha256
python evals/security_audit.py                       # secrets, anti-patterns, ASCII hygiene
python evals/rsi_orchestrator.py --guardrail         # task protocol, scope drift, line budgets
python evals/rsi_orchestrator.py --sprint-gate       # dependency CVEs, assets, N+1, LCP checks
python evals/run_fullstack_eval.py                   # full evaluation (expected 100/100 PASS)
```

## Quick Commands

```bash
# Check RSI protocol status (includes memory journal counters)
python evals/rsi_orchestrator.py --pulse

# Sync all 9 modular pack skills (5 pack-authored + 4 native-sourced) into .agents/skills/
python scripts/sync_skills.py

# Distribute all 9 modular pack skills to target projects (registry: .agents/telemetry/skill_sync_targets.json)
python scripts/sync_skills.py --sync-to <TARGET_DIR_OR_GIT_URL>
python scripts/sync_skills.py --init-target <NEW_TARGET_DIR>
python scripts/sync_skills.py --sync-targets
python scripts/sync_skills.py --sync-all

# Refresh native-sourced RSI skills in skills/<name>/ from source repositories (then sync mirrors)
python scripts/sync_skills.py --refresh-native --skill ship-integrity-gate
python scripts/sync_skills.py --refresh-native --skill cognitive-heartbeat --native-source cognitive-heartbeat=<LOCAL_PATH_OR_GIT_URL>

# Validate all 9 modular skills (including 4 native-sourced RSI skills) and .agents/skills/ sync parity
python scripts/validate_pack.py
```
