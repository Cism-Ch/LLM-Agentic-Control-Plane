# LLM-Agentic-Control-Plane (L-A-C-P)

> **Lead. Audit. Control. Prove.** — Architecture details in [`docs/LACP_ARCHITECTURE.md`](docs/LACP_ARCHITECTURE.md).

Modular AI Agent Control Plane governed by the **Agentic RSI Protocol (v0.4.0)** and root integrity/quality skills. Pack-level RSI interop layout, commands, and validation gates are documented in [`docs/RSI_INTEROP.md`](docs/RSI_INTEROP.md).

## Repository Architecture

```text
LLM-Agentic-Control-Plane/
├── .agents/                          # Root governance & active workspace skills
│   ├── prompts/                      # RSI specialist & meta-optimizer prompts
│   ├── rules/                        # Immutable system_core & modular rules
│   ├── skills/                       # Synced mirrors of all 9 pack skills
│   │   ├── cognitive-heartbeat/
│   │   ├── cognitive-persona-arbiter/
│   │   ├── response-integrity-auditor/
│   │   └── ship-integrity-gate/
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
├── scripts/                          # Pack-level tooling (modular sync, multi-target distribution, native refresh)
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
| 5 | `mcp-skill-supply-chain-gate` | [skills/mcp-skill-supply-chain-gate](skills/mcp-skill-supply-chain-gate/SKILL.md) | Ready (v1.0.0) | Static supply-chain security gate for third-party skills & MCP servers: zero-dependency offline baseline (Python AST, prompt-injection/exfiltration heuristics, MCP config hygiene, redacted secrets) + optional Cisco Skill Scanner & NVIDIA SkillSpector (OSV.dev) orchestration, SARIF 2.1.0 output, CI template, and RSI handoff to `ai-safety-auditor`. |
| 6 | `ship-integrity-gate` | [skills/ship-integrity-gate](skills/ship-integrity-gate/SKILL.md) | Mirrored (native source) | 9-check pre-commit/pre-release security & performance gate (CVEs, secrets, assets, N+1, LCP, RLS, Server Actions, webhooks, migrations, env sync); AHC-1 gate handoff + RSI profile/sidecars. |
| 7 | `cognitive-persona-arbiter` | [skills/cognitive-persona-arbiter](skills/cognitive-persona-arbiter/SKILL.md) | Mirrored (native source) | Anti-drift cognitive regulation, deterministic mode routing, sycophancy blocking, epistemic calibration; RSI profile + `--record` sidecar/journal outputs. |
| 8 | `response-integrity-auditor` | [skills/response-integrity-auditor](skills/response-integrity-auditor/SKILL.md) | Mirrored (native source) | Adversarial, fact-grounded audit gate for plans, code, and artifacts; AHC-1 gate handoff + deterministic `scripts/response_sidecar.py` helper. |
| 9 | `cognitive-heartbeat` | [skills/cognitive-heartbeat](skills/cognitive-heartbeat/SKILL.md) | Mirrored (native source) | RSI operational heartbeat tracking (read-only aggregator of open AHC-1 handoff threads and open memory journal entries; `capabilities` all `false`). |

## Native RSI Skills (Now Modular)

The 4 native RSI skills now live in the modular registry under `skills/<name>/`, are mirrored to `.agents/skills/<name>/` by `scripts/sync_skills.py`, and deploy to targets with `--sync-to`/`--init-target`/`--sync-all` like the other pack skills. `--refresh-native` pulls upstream updates from their native source repositories into `skills/<name>/` and refreshes the `.agents/skills/` mirrors.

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

# Native RSI skills (modularized under skills/, mirrored to .agents/skills/)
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

- **Native RSI skills (modularized):** `ship-integrity-gate` (`TASK-SHIP`/`SHIP`, gate `ALLOW|WARN|BLOCK|ESCALATE`), `cognitive-persona-arbiter` (`TASK-ARB`/`ARB`, no `--tasks-out`, gate mapping on arbitration), `response-integrity-auditor` (`TASK-RESP`/`RESP`, deterministic helper), and `cognitive-heartbeat` (`TASK-HB`/`HB`, read-only aggregator, `capabilities` all `false`). Each lives in `skills/<name>/` and is mirrored to `.agents/skills/<name>/`; `validate_pack.py` validates all 9 skills (profiles, `SKILL.md` < 200 lines, pure ASCII scripts, valid links and mirror parity).
- **Sidecar (`rsi-handoff.json`):** `schema_version`, `skill`, `mode`, `target`, `generated_at`, `outcome`, `gate`, `artifacts` (with `sha256`), `task_ids`, `handoff` (emit-ready AHC-1 draft), `learning_candidates`, `journal_events`.
- **Memory Journal (`docs/memory/journal.jsonl`):** Append-only `DECISION`, `FINDING`, `LESSON`, `QUESTION`, `TELEMETRY`, `STATUS` events; status is derived via `supersedes`; `docs/memory/MEMORY.md` is generated with `render`. Detailed local run telemetry appends to gitignored `.agents/telemetry/telemetry_history.jsonl`.

## Multi-Target Skill Distribution

`scripts/sync_skills.py` distributes all 9 modular pack skills from `skills/` (5 pack-authored + 4 native RSI skills) into target repositories under `.agents/skills/<name>/`, excluding caches (`.git`, `__pycache__`, `*.pyc`, `.pytest_cache`):

- `--sync-to <TARGET_DIR_OR_GIT_URL>`: update an existing local project directory, or clone a remote git repository, install the skills, commit, and push only when files changed.
- `--init-target <NEW_TARGET_DIR>`: create a new local project directory and install all pack skills (remote targets must already exist).
- `--sync-targets`: list locally registered targets (gitignored registry `.agents/telemetry/skill_sync_targets.json`).
- `--sync-all`: re-distribute to every registered local or remote target.
- `--refresh-native`: refresh the 4 native RSI skills in `skills/<name>/` from their source repositories, then sync `.agents/skills/<name>/` mirrors (`ship-integrity-gate`, `cognitive-persona-arbiter`, `response-integrity-auditor` have default remotes; pass `--native-source cognitive-heartbeat=<local-path-or-git-url>` for the heartbeat source, which has no remote).
- `--skill <name>`: restrict the operation to one skill; `--dry-run`: preview without writing, committing, or pushing.

Targets are resolved and validated (no symlinks, pack source repo, filesystem root/home, system/credential directories, or literal credentials in remote URLs). Custom skills already present in a target are preserved.

## Quick Commands

```bash
# Check RSI protocol status (includes memory journal counters)
python evals/rsi_orchestrator.py --pulse

# Sync all 9 modular pack skills (including native RSI skills) into .agents/skills/ for local activation
python scripts/sync_skills.py

# Distribute all 9 modular pack skills to target projects (registry: .agents/telemetry/skill_sync_targets.json)
python scripts/sync_skills.py --sync-to <TARGET_DIR_OR_GIT_URL>
python scripts/sync_skills.py --init-target <NEW_TARGET_DIR>
python scripts/sync_skills.py --sync-targets
python scripts/sync_skills.py --sync-all

# Refresh native RSI skills in skills/<name>/ from source repositories (then sync mirrors)
python scripts/sync_skills.py --refresh-native --skill ship-integrity-gate
python scripts/sync_skills.py --refresh-native --skill cognitive-heartbeat --native-source cognitive-heartbeat=<LOCAL_PATH_OR_GIT_URL>

# Validate all 9 modular skills (including 4 native RSI skills) and .agents/skills/ sync parity
python scripts/validate_pack.py
```
