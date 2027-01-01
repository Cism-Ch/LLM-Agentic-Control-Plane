---
name: mcp-skill-supply-chain-gate
description: >-
  Static supply-chain security gate for third-party AI agent skills and MCP
  servers before installation or merge. Combines a zero-dependency offline
  baseline (Python AST, prompt-injection/exfiltration heuristics, MCP config
  hygiene, redacted secret check) with optional Cisco AI Defense Skill Scanner
  (YAML, YARA, AST) and NVIDIA SkillSpector (static patterns + OSV.dev CVEs)
  orchestration. Emits text, JSON, or SARIF 2.1.0 plus optional RSI sidecars.
---

# MCP & Skill Supply-Chain Gate

Analyze third-party AI agent skills and MCP server definitions **like software dependencies** before installing, syncing, or merging them.

## 1. Layered Analysis Pipeline

1. **Baseline Static Scan (always on, offline, zero-dependency)**
   - **Python AST:** flags `eval`, `exec`, `compile`, `__import__`, `subprocess.*(..., shell=True)`, `os.system`, `os.popen`, `pickle.loads`, `marshal.loads`, and unsafe `yaml.load`.
   - **Skill / Markdown / YAML Heuristics:** detects prompt-injection directives, remote script piping (`curl`/`wget` piped into a shell interpreter), credential-file harvesting (SSH private keys, cloud credential stores), and hidden base64 shell payloads.
   - **MCP Config Hygiene:** scans `mcp.json`, `.mcp.json`, `mcp_config.json`, `mcp-servers.json`, and `claude_desktop_config.json` for unpinned `npx`/`uvx` packages, shell wrappers, broad root paths, and hardcoded secret-like env values (redacted immediately).
2. **Cisco AI Defense Skill Scanner (optional external CLI)**
   - Repo: `https://github.com/cisco-ai-defense/skill-scanner` (`pip install cisco-ai-skill-scanner[all]`).
   - Runs automatically when `skill-scanner` is on `PATH` (unless `--skip-external` or `--engine baseline`).
3. **NVIDIA SkillSpector (optional external CLI)**
   - Repo: `https://github.com/NVIDIA/skillspector` (`uv tool install git+https://github.com/NVIDIA/skillspector.git`).
   - Runs automatically when `skillspector` is on `PATH`, adding pattern checks and OSV.dev CVE lookup.

> **Transparency rule:** When `skill-scanner` or `skillspector` is not installed locally, the report records `NOT_INSTALLED` (never silently claimed as passed).

## 2. Usage

```bash
# Scan a skill or MCP directory (auto-detects external scanners)
python skills/mcp-skill-supply-chain-gate/scripts/supply_chain_gate.py --target path/to/skill

# Offline baseline only with SARIF 2.1.0 output
python skills/mcp-skill-supply-chain-gate/scripts/supply_chain_gate.py \
  --target path/to/skill --skip-external --format sarif --out scan.sarif

# Pre-install check with RSI outputs (tasks, AHC-1 handoff, memory journal drafts)
python skills/mcp-skill-supply-chain-gate/scripts/supply_chain_gate.py \
  --target path/to/skill --out scan.json \
  --tasks-out mcp-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl
```

### Key CLI Flags

| Flag | Purpose |
| :--- | :--- |
| `--target <path>` | Skill directory, MCP server directory, or MCP config file (default: `.`). |
| `--engine {auto,baseline,skill-scanner,skillspector}` | Select analyzer(s). Default `auto` runs baseline + installed external CLIs. |
| `--skip-external` | Run only the zero-dependency offline baseline. |
| `--fail-on {critical,high,medium,low,none}` | Exit code `1` when findings meet or exceed threshold (default: `high`). |
| `--format {text,json,sarif}` | Output format (default: `text`). |
| `--out <path>` | Write report to file instead of stdout. |
| `--tasks-out <path>` | Write standalone `TASK-MCP-XX` RSI backlog (Markdown). |
| `--handoff-out <path>` | Write `rsi-handoff.json` sidecar (emit-ready AHC-1 draft). |
| `--journal-out <path>` | Write memory journal draft events (JSONL). |

## 3. Gate Mapping & Verdict

| Verdict | Gate | Condition |
| :--- | :--- | :--- |
| `SAFE_TO_INSTALL` | `ALLOW` | Zero findings. |
| `REVIEW_BEFORE_INSTALL` | `WARN` | Only `low` or `medium` findings. |
| `BLOCK_INSTALL` | `BLOCK` | At least one `high` finding. |
| `STOP_AND_ESCALATE` | `ESCALATE` | At least one `critical` finding (e.g., secret leak, remote shell pipe, prompt injection + code exec). |

Never downgrade `BLOCK` or `ESCALATE` without remediation and a clean re-scan (or explicit human sign-off).

## 4. CI Integration (GitHub Actions)

A reusable workflow template lives at [references/ci-github-actions.md](./references/ci-github-actions.md) and this repository activates it at `.github/workflows/skill-mcp-scan.yml`. The baseline SARIF job always runs; Cisco Skill Scanner and NVIDIA SkillSpector are opt-in via repository variables (`ENABLE_CISCO_SKILL_SCANNER`, `ENABLE_SKILLSPECTOR`) or manual `workflow_dispatch` inputs. Use `python scripts/sync_skills.py --supply-chain-gate` for a local pre-sync baseline gate.

## 5. Verification

```bash
python skills/mcp-skill-supply-chain-gate/evals/test_supply_chain_gate.py -v
```

## 6. RSI Interop (Optional)

- **Profile:** [resources/rsi-profile.json](./resources/rsi-profile.json) (`domain: mcp_supply_chain`, `task_prefix: TASK-MCP`, `record_prefix: MCP`, `handoff_target: ai-safety-auditor`).
- **Never edits SSOT directly:** merge `--tasks-out`, `--handoff-out`, and `--journal-out` via host protocol commands (`handoff_bus.py emit`, `memory_journal.py append`).
