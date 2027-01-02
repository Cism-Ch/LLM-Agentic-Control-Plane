<div align="center">

# LLM-Agentic-Control-Plane (L-A-C-P)

**Lead. Audit. Control. Prove.**

A modular, deterministic AI agent control plane governed by the **Agentic RSI Protocol (v0.4.0)**.
Unifies **10 standalone-first skills** (6 pack-authored + 4 native-sourced RSI skills) with immutable inter-agent handoffs, append-only decision memory, and zero-dependency security/quality gates.

![Version](https://img.shields.io/badge/version-0.5.0-blue)
![Protocol](https://img.shields.io/badge/RSI%20Protocol-v0.5.0-indigo)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)
![Skills](https://img.shields.io/badge/modular%20skills-10-success)
![Baseline](https://img.shields.io/badge/baseline%20checks-zero--dependency-informational)

[Architecture](docs/LACP_ARCHITECTURE.md) | [RSI Interop](docs/RSI_INTEROP.md) | [Task Ledger](docs/TASKS.md) | [Memory Journal](docs/memory/MEMORY.md)

</div>

---

## Table of Contents

- [Why L-A-C-P](#why-l-a-c-p)
- [Quick Start](#quick-start)
- [Architecture Overview](#architecture-overview)
- [Pack Catalog (10 Skills)](#pack-catalog-10-skills)
- [Tech Stack](#tech-stack)
- [Cross-Skill Handoffs & RSI Interop](#cross-skill-handoffs--rsi-interop)
- [Multi-Target Distribution](#multi-target-distribution)
- [Validation & Quality Gates](#validation--quality-gates)
- [Regulatory, Governance & Advisory Disclaimers](#regulatory-governance--advisory-disclaimers)
- [Security, Privacy & Vulnerability Disclosure](#security-privacy--vulnerability-disclosure)
- [Contributing](#contributing)
- [Documentation Map](#documentation-map)
- [License](#license)

---

## Why L-A-C-P

Autonomous coding and workflow agents rarely fail from weak generation; they fail from **missing systems control**: lost state across sessions, sycophancy or unverified claims, untracked scope drift, opaque agent-to-agent handoffs, and subjective self-assessments.

**L-A-C-P** replaces subjective prompts with **reproducible, auditable, standalone-first Python tooling**:
- **Deterministic gates** before commit, sync, release, or third-party skill installation.
- **Immutable contracts (`AHC-1`)** between skills with workspace-confined artifacts and `sha256` verification.
- **Append-only memory** separating durable architectural decisions from ephemeral chat context.
- **Offline-first baselines** requiring zero third-party packages; optional external scanners fail transparently (`NOT_INSTALLED`), never silently passing.

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Cism-Ch/LLM-Agentic-Control-Plane.git
cd LLM-Agentic-Control-Plane

# 2. Sync and validate all 9 modular skills and mirrors
python scripts/sync_skills.py
python scripts/validate_pack.py

# 3. Run the full quality, security, and unit-test suite
python evals/run_fullstack_eval.py
```

Run a standalone supply-chain scan on any third-party skill or MCP server directory:

```bash
python skills/mcp-skill-supply-chain-gate/scripts/supply_chain_gate.py \
  --target path/to/skill --skip-external --format text
```

---

## Architecture Overview

```mermaid
flowchart TB
    K["Kernel / Orchestration<br/>docs/TASKS.md + evals/rsi_orchestrator.py"]
    R["Runtime Guard<br/>cognitive-persona-arbiter + response-integrity-auditor"]
    M["Persistent Memory<br/>evals/memory_journal.py + cognitive-heartbeat"]
    B["IPC Message Bus (AHC-1)<br/>evals/handoff_bus.py (JSON + sha256 + threads)"]
    V["Deterministic Verifiers<br/>ship-integrity-gate | mcp-skill-supply-chain-gate<br/>modern-web-audit-gate | repo-readiness | ai-safety-auditor | ai-gouvernance-auditor"]

    K --> R
    K --> M
    R --> B
    B --> V
    V --> K
```

```text
LLM-Agentic-Control-Plane/
|-- .agents/                          # Active workspace governance, rules & synced mirrors
|   |-- prompts/                      # RSI specialist & meta-optimizer prompts
|   |-- rules/                        # Immutable system_core & modular rule packs
|   |-- skills/                       # Mirrored copies of all 9 skills from skills/
|   `-- workflows/                    # RSI workflows (/rsi-feature, /reset-rsi)
|-- skills/                           # Unified Modular Pack Registry (1 dir = 1 skill)
|   |-- modern-web-audit-gate/        # Skill #1: 10-area website audit
|   |-- repo-readiness/               # Skill #2: GitHub launch readiness gate
|   |-- ai-gouvernance-auditor/       # Skill #3: Multi-jurisdiction AI governance audit
|   |-- ai-safety-auditor/            # Skill #4: Independent AI safety evaluation
|   |-- mcp-skill-supply-chain-gate/  # Skill #5: Supply-chain gate for skills & MCP servers
|   |-- doc-drift-gate/               # Skill #10: Documentary watch & drift gate
|   |-- ship-integrity-gate/          # Skill #6: Native RSI pre-release security/perf gate
|   |-- cognitive-persona-arbiter/    # Skill #7: Native RSI anti-drift cognitive regulation
|   |-- response-integrity-auditor/   # Skill #8: Native RSI adversarial response auditor
|   `-- cognitive-heartbeat/          # Skill #9: Native RSI read-only operational heartbeat
|-- scripts/                          # Pack tooling (sync_skills.py, validate_pack.py)
|-- docs/                             # Architecture, RSI interop, TASKS.md & memory/
`-- evals/                            # RSI evaluation, handoff bus, telemetry & security audit
```

---

## Pack Catalog (10 Skills)

### Pack-Authored Audit, Readiness & Supply-Chain Skills (6)

| # | Skill | Version | Purpose | Handoff Target |
| :--- | :--- | :--- | :--- | :--- |
| 1 | [`modern-web-audit-gate`](skills/modern-web-audit-gate/SKILL.md) | `v1.1.0` | 10-area website audit (60 checks, 0-100 health score, delta history, `TASK-WEB-XX` backlog). | `lead` |
| 2 | [`repo-readiness`](skills/repo-readiness/SKILL.md) | `v1.0.0` | Pre-push & GitHub launch readiness gate (12 Launch items, 5 non-blocking Extra Credit, 4 blocking Health Pillars). | `lead` |
| 3 | [`ai-gouvernance-auditor`](skills/ai-gouvernance-auditor/SKILL.md) | `v1.0.0` | Consultative multi-jurisdiction AI governance audit (EU/US/UK laws, standards, roles, 12 control domains, evidence scanner, roadmap - **advisory only**). | `lead` |
| 4 | [`ai-safety-auditor`](skills/ai-safety-auditor/SKILL.md) | `v1.0.0` | Independent evidence-based AI safety evaluation (8 domains / 38 checks, deterministic evaluator, priority actions - **advisory only**). | `ai-gouvernance-auditor` |
| 5 | [`mcp-skill-supply-chain-gate`](skills/mcp-skill-supply-chain-gate/SKILL.md) | `v1.0.0` | Static supply-chain gate for third-party skills & MCP servers: offline Python AST/text/MCP baseline + optional Cisco Skill Scanner & NVIDIA SkillSpector (OSV.dev), SARIF 2.1.0, secret redaction, CI workflow template. | `ai-safety-auditor` |
| 6 | [`doc-drift-gate`](skills/doc-drift-gate/SKILL.md) | `v1.0.0` | Documentary watch gate: code-to-doc drift against `doc-map.json`, broken local Markdown links, orphaned `docs/specs/` files, doc bloat budgets, progressive disclosure blueprint, RSI sidecars. | `lead` |

### Native-Sourced RSI Governance Skills (4, Modularized)

| # | Skill | Source Policy | Purpose | Capabilities |
| :--- | :--- | :--- | :--- | :--- |
| 6 | [`ship-integrity-gate`](skills/ship-integrity-gate/SKILL.md) | Modularized mirror | 9-check pre-commit/pre-release gate (CVEs via OSV.dev + PM CLI, secrets, assets, N+1, LCP, RLS, Server Actions, webhooks, migrations, env sync). | `tasks_out`, `handoff_out`, `journal_out` |
| 7 | [`cognitive-persona-arbiter`](skills/cognitive-persona-arbiter/SKILL.md) | Modularized mirror | Deterministic mode routing, anti-sycophancy, epistemic calibration, opt-in Reach audit (9 factors) & 50-bias watchlist, compact agent contract (`--contract`), RSI gate sidecars (`--record`). | `tasks_out`, `handoff_out`, `journal_out` |
| 8 | [`response-integrity-auditor`](skills/response-integrity-auditor/SKILL.md) | Modularized mirror | Adversarial, fact-grounded audit gate (`[VERIFIED]` vs `[HYPOTHESIS]`, `P0`/`P1`/`P2`) with `response_sidecar.py`. | `tasks_out`, `handoff_out`, `journal_out` |
| 9 | [`cognitive-heartbeat`](skills/cognitive-heartbeat/SKILL.md) | Modularized mirror | Read-only aggregator of open AHC-1 handoff threads and open memory journal entries. | Read-only (`all false`) |

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| Runtime & Tooling | Python 3.10+ (standard library only for all baseline scripts) |
| Formats & Interop | JSON, JSONL (append-only journal), Markdown (`< 200L` per `SKILL.md`), SARIF 2.1.0 |
| Optional External Scanners | Cisco AI Defense `skill-scanner`, NVIDIA `skillspector` (OSV.dev), local PM CVE CLIs |
| Static Type Check Config | Pyright (`pyproject.toml` `extraPaths` covering all skill script directories) |
| Source & Distribution | Git (local directories & shallow-cloned remote repositories via `sync_skills.py`) |

---

## Cross-Skill Handoffs & RSI Interop

Skills remain **standalone-first**: they never write to `docs/TASKS.md`, `docs/handoffs/`, or `docs/memory/` directly. Optional sidecars are emitted to caller-selected paths and merged through the host protocol:

- **Profile contract:** Every skill ships `resources/rsi-profile.json` validated by `scripts/validate_pack.py`.
- **Optional CLI flags:** `--tasks-out` (Markdown `TASK-*-XX` backlog), `--handoff-out` (`rsi-handoff.json` emit-ready AHC-1 draft), `--journal-out` (JSONL draft events).
- **Immutable handoffs (`AHC-1`):** Exchanged via `evals/handoff_bus.py` (`emit`, `inbox`, `thread`, `reply`, `validate`) with `sha256` artifact hashes and secret rejection.
- **Gate vocabulary:** `ALLOW | WARN | BLOCK | ESCALATE` (never silently downgraded without re-verification or human sign-off).

```bash
# Example: emit AHC-1 handoff and consume in downstream skill
python evals/handoff_bus.py emit --file handoff-draft.json
python evals/handoff_bus.py inbox --to ai-gouvernance-auditor
python evals/handoff_bus.py reply <HO-ID> --outcome ACKNOWLEDGED --summary "Received"

# Append memory journal drafts, validate, and regenerate docs/memory/MEMORY.md
python evals/memory_journal.py append --file journal-drafts.jsonl
python evals/memory_journal.py validate
python evals/memory_journal.py render
```

Full integration guide and per-skill CLI matrix: [`docs/RSI_INTEROP.md`](docs/RSI_INTEROP.md).

---

## Multi-Target Distribution

`scripts/sync_skills.py` distributes all 9 skills from `skills/` into local or remote target repositories under `.agents/skills/<name>/` (excluding `.git`, `__pycache__`, `*.pyc`, `.pytest_cache`):

```bash
python scripts/sync_skills.py --sync-to <TARGET_DIR_OR_GIT_URL>   # update local or remote target
python scripts/sync_skills.py --init-target <NEW_TARGET_DIR>      # bootstrap a new local target
python scripts/sync_skills.py --sync-targets                      # list locally registered targets
python scripts/sync_skills.py --sync-all                          # propagate to all registered targets
python scripts/sync_skills.py --refresh-native --skill <NAME>     # pull upstream native RSI skill
```

Safety guards refuse symlinks, the pack source repo itself, filesystem root/home, system/credential directories, and remote URLs containing embedded credentials. The target registry (`.agents/telemetry/skill_sync_targets.json`) is local and gitignored. Pass `--dry-run` to preview without writing or pushing.

---

## Validation & Quality Gates

```bash
python scripts/sync_skills.py                        # sync skills/ -> .agents/skills/ mirrors
python scripts/validate_pack.py                      # 9 skills, profiles, <200L SKILL.md, ASCII, parity
python -m unittest discover -s evals/tests -p "test_*.py"
python evals/memory_journal.py validate              # append-only journal & sha256 integrity
python evals/security_audit.py                       # secrets, anti-patterns, ASCII & hygiene
python evals/rsi_orchestrator.py --guardrail         # task protocol, scope drift, line budgets
python evals/rsi_orchestrator.py --sprint-gate       # prod CVEs, assets, N+1, LCP checks
python evals/run_fullstack_eval.py                   # full evaluation (expected: 100/100 PASS)
```

---

## Regulatory, Governance & Advisory Disclaimers

### Non-Certification & Legal Disclaimer

- **No legal advice:** `ai-gouvernance-auditor` and `ai-safety-auditor` provide **structured, consultative, evidence-based orientation only**. They do not constitute legal counsel, regulatory interpretation, formal compliance certification, or a guarantee of legal compliance.
- **No numeric safety scores:** `ai-safety-auditor` intentionally avoids converting evaluation statuses (`PASS`, `PARTIAL`, `FAIL`, `NOT_EVALUATED`, `NOT_APPLICABLE`) into a safety percentage or compliance grade.
- **Human accountability:** Final risk acceptance, deployment authorization, regulatory classification, and legal sign-off remain strictly the responsibility of accountable human decision-makers and qualified legal counsel.

### Referenced Regulatory & Standards Frameworks

The governance and safety skills map controls and evidence against the following public reference frameworks (orientative snapshots; verify current effective dates with official authorities):

| Jurisdiction / Scope | Referenced Frameworks & Standards |
| :--- | :--- |
| European Union | EU AI Act (Regulation (EU) 2024/1689), GDPR (Regulation (EU) 2016/679, DPIA principles) |
| United States | NIST AI RMF 1.0, NIST AI 600-1 (Generative AI Profile), sectoral governance principles |
| United Kingdom | UK Pro-Innovation AI Regulation principles (safety, transparency, fairness, accountability, contestability) |
| International / Technical | ISO/IEC 42001, ISO/IEC 23894, OWASP LLM Top 10, MITRE ATLAS, AI Safety Checklist |

---

## Security, Privacy & Vulnerability Disclosure

### Security Design Principles

- **Offline-first & zero-dependency baselines:** Core scanners run locally using only the Python standard library.
- **Secret redaction by default:** `ship-integrity-gate`, `mcp-skill-supply-chain-gate`, `evals/security_audit.py`, and `evals/handoff_bus.py` redact secret-like values (`<REDACTED>`) and reject raw secrets in AHC-1 manifests and memory journal entries.
- **Transparent scanner status:** Optional external tools (`skill-scanner`, `skillspector`, PM CVE CLIs) are reported explicitly as `NOT_INSTALLED` or `SKIPPED` when unavailable.
- **No silent downgrade:** Gate verdicts `BLOCK` and `ESCALATE` cannot be silently lowered without remediation and a clean re-run or explicit human decision.

### Data Privacy & Local Telemetry

- All evaluation runs operate locally on repository files. Baseline scripts transmit **no telemetry** and make no outbound network calls (external CVE lookups occur only via optional engines such as OSV.dev or `skillspector` when invoked).
- Local run telemetry is appended solely to gitignored `.agents/telemetry/telemetry_history.jsonl`.
- Never commit `.env*` files, private keys, or customer/personal data to `docs/handoffs/`, `docs/memory/`, or skill fixtures.

### Reporting a Vulnerability

If you discover a security vulnerability in this repository or any packaged skill:
1. **Do not** open a public issue containing exploit details, credentials, or sensitive data.
2. Report it privately via GitHub **Security Advisories** on [`Cism-Ch/LLM-Agentic-Control-Plane`](https://github.com/Cism-Ch/LLM-Agentic-Control-Plane/security/advisories) (or contact the repository maintainer directly).
3. Include affected skill/script path, reproduction steps using synthetic data, and potential impact.

---

## Contributing

Contributions must respect the repository's governance invariants (see [`AGENTS.md`](AGENTS.md)):

1. **Task-first tracking:** Register changes in [`docs/TASKS.md`](docs/TASKS.md) (`TASK-DOMAIN-XX`) with target files and acceptance criteria.
2. **Modular skill standards:** Place new skills under `skills/<name>/` with `SKILL.md` (`< 200` lines), `resources/rsi-profile.json`, pure ASCII Python scripts, and unit tests. Never edit `.agents/skills/<name>/` directly.
3. **Sync & validate before opening a PR:**
   - Run `python scripts/sync_skills.py`
   - Run `python scripts/validate_pack.py`
   - Run `python evals/security_audit.py`
   - Run `python evals/run_fullstack_eval.py` (must report `100/100 PASS`)

---

## Documentation Map

| Document | Contents |
| :--- | :--- |
| [`docs/LACP_ARCHITECTURE.md`](docs/LACP_ARCHITECTURE.md) | The 5 control-plane subsystems, architecture diagram, and skill roles. |
| [`docs/RSI_INTEROP.md`](docs/RSI_INTEROP.md) | RSI profiles, per-skill CLI flags, sidecar/journal formats, merge workflow, and sync gates. |
| [`docs/TASKS.md`](docs/TASKS.md) | Single-source task ledger, sprint history, and acceptance criteria (`< 250` lines). |
| [`docs/memory/MEMORY.md`](docs/memory/MEMORY.md) | Generated summary of durable decisions and lessons from append-only `journal.jsonl`. |
| [`.agents/rules/modules/skill_pack.md`](.agents/rules/modules/skill_pack.md) | Modular pack invariants (`R-PACK-01`..`R-PACK-07`). |
| [`AGENTS.md`](AGENTS.md) | Agent operating protocol, task tracking, and required pre-commit gates. |

---

## License

No `LICENSE` file is currently committed in this repository. All rights are reserved by the repository owner until an explicit open-source or commercial license is added.
