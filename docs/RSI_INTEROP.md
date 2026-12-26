# Pack RSI Interop Guide (Profiles, Sidecars & Memory Journal)

> How skills in `LLM-Agentic-Control-Plane` expose optional RSI artifacts and hand them off to a host running the Agentic RSI Protocol.

Canonical contract and file formats: [`Agentic-RSI-Protocol/docs/RSI_INTEROP.md`](https://github.com/Cism-Ch/Agentic-RSI-Protocol/blob/main/docs/RSI_INTEROP.md). This guide is the concrete integration map for this pack: where each profile lives, which CLI flags exist, and which commands validate and merge the outputs.

---

## 1. Standalone-First Integration Model

- Skills run without the protocol repository. RSI outputs are opt-in CLI flags.
- The pack embeds the protocol tools in `evals/` (`handoff_bus.py`, `memory_journal.py`, `rsi_orchestrator.py`, `security_audit.py`, `run_fullstack_eval.py`).
- Skills never write `docs/TASKS.md`, `docs/handoffs/`, or `docs/memory/` directly. They write standalone files at caller-selected paths; the host merges those files.

```text
skills/<modular>/ or .agents/skills/<mirror>/
  resources/rsi-profile.json     # capability & identity contract
  scripts/<helper>.py            # optional --tasks-out / --handoff-out / --journal-out
        |
        v  (files written outside SSOT)
  backlog.md   rsi-handoff.json   journal-drafts.jsonl
        |
        v  (host merge commands)
  docs/TASKS.md   docs/handoffs/   docs/memory/journal.jsonl
```

---

## 2. Skill Layout and Profile Locations

| Kind | Source of truth | Synced copy | Profile path |
| :--- | :--- | :--- | :--- |
| Pack skill (5 pack-authored) | `skills/<name>/` | `.agents/skills/<name>/` via `python scripts/sync_skills.py` | `skills/<name>/resources/rsi-profile.json` (copied with the skill) |
| Native RSI skill (4, modularized) | `skills/<name>/` (refreshed from its native repo via `--refresh-native`) | `.agents/skills/<name>/` via `python scripts/sync_skills.py` | `skills/<name>/resources/rsi-profile.json` (mirrored with the skill) |

All 9 skills are now in the modular registry under `skills/<name>/`. Every profile carries `schema_version: "1.0"`, `skill`, `domain`, `task_prefix`, `record_prefix`, `handoff_target`, and `capabilities {tasks_out, handoff_out, journal_out}`. `scripts/validate_pack.py` enforces the profile contract, `SKILL.md` frontmatter and `< 200` lines, valid relative links, pure ASCII Python scripts, and `.agents/skills/` sync parity for all 9 skills (including the 4 native RSI skills).

---

## 3. Skills Covered by the Contract

| Skill | Location | Domain | Task / record prefix | `handoff_target` | Capabilities | CLI entrypoint |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `modern-web-audit-gate` | `skills/` | `web_audit` | `TASK-WEB` / `WEB` | `lead` | all `true` | `skills/modern-web-audit-gate/scripts/report_builder.py --findings ...` |
| `repo-readiness` | `skills/` | `repo_readiness` | `TASK-GH` / `GH` | `lead` | all `true` | `skills/repo-readiness/scripts/report_builder.py --findings ...` |
| `ai-gouvernance-auditor` | `skills/` | `ai_governance` | `TASK-GOV` / `GOV` | `lead` | all `true` | `skills/ai-gouvernance-auditor/scripts/governance_backlog.py --observations ...` |
| `ai-safety-auditor` | `skills/` | `ai_safety` | `TASK-SAFETY` / `SAFETY` | `ai-gouvernance-auditor` | all `true` | `skills/ai-safety-auditor/scripts/safety_evaluate.py --findings ...` |
| `mcp-skill-supply-chain-gate` | `skills/` | `mcp_supply_chain` | `TASK-MCP` / `MCP` | `ai-safety-auditor` | all `true` | `skills/mcp-skill-supply-chain-gate/scripts/supply_chain_gate.py --target ...` |
| `ship-integrity-gate` | `skills/` (native) | `ship_integrity` | `TASK-SHIP` / `SHIP` | `lead` | all `true` | `skills/ship-integrity-gate/scripts/ship_integrity_gate.py` |
| `response-integrity-auditor` | `skills/` (native) | `response_integrity` | `TASK-RESP` / `RESP` | `lead` | all `true` | `skills/response-integrity-auditor/scripts/response_sidecar.py --findings ...` |
| `cognitive-persona-arbiter` | `skills/` (native) | `cognitive_arbitration` | `TASK-ARB` / `ARB` | `lead` | `tasks_out: false`, `handoff_out` / `journal_out: true` | `skills/cognitive-persona-arbiter/scripts/arbiter_audit.py --record ... --handoff-out ... --journal-out ...` |
| `cognitive-heartbeat` | `skills/` (native) | `cognitive_heartbeat` | `TASK-HB` / `HB` | `lead` | all `false` (read-only aggregator) | no output flags; consumes `handoff_bus.py list` and `memory_journal.py summary` |

Notes:
- `ai-safety-auditor` hands off to `ai-gouvernance-auditor` (`inbox --to ai-gouvernance-auditor`).
- `cognitive-persona-arbiter` only accepts `--handoff-out` / `--journal-out` together with `--record`.
- `cognitive-heartbeat` never emits drafts; it reports open threads and memory entries.

---

## 4. Concrete Output Commands

Run from the pack root. All output paths are caller-selected and workspace-relative.

```bash
# Modular skill: website audit report + RSI outputs
python skills/modern-web-audit-gate/scripts/report_builder.py --findings findings.json \
  --out audit-report.md --tasks-out audit-backlog.md \
  --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Modular skill: repository launch readiness
python skills/repo-readiness/scripts/report_builder.py --findings readiness.json \
  --out readiness-report.md --tasks-out gh-backlog.md \
  --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Modular skill: governance observations backlog (non-blocking ALLOW/WARN gate)
python skills/ai-gouvernance-auditor/scripts/governance_backlog.py --observations observations.json \
  --tasks-out gov-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Modular skill: AI safety evaluation (handoff_target: ai-gouvernance-auditor)
python skills/ai-safety-auditor/scripts/safety_evaluate.py --findings safety-findings.json \
  --tasks-out safety-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Native RSI skill (modular under skills/, mirrored to .agents/skills/): ship integrity gate
python skills/ship-integrity-gate/scripts/ship_integrity_gate.py \
  --tasks-out ship-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Native RSI skill: response integrity sidecar (findings JSON -> verdict + sidecar)
python skills/response-integrity-auditor/scripts/response_sidecar.py --findings response-findings.json \
  --tasks-out resp-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Native RSI skill: persona arbiter (record first, then sidecar/journal outputs)
python skills/cognitive-persona-arbiter/scripts/arbiter_audit.py --record \
  --mode deterministic --override true --bottlenecks instruction_conflict \
  --sycophancy-blocked false --confidence 0.93 \
  --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl
```

Output formats (defined in the protocol contract):
- `--tasks-out`: Markdown snippet with deterministic `TASK-<PREFIX>-XX` entries.
- `--handoff-out`: `rsi-handoff.json` sidecar containing `schema_version`, `skill`, `mode`, `target`, `generated_at`, `outcome`, `gate`, `artifacts` (with `sha256`), `task_ids`, an emit-ready AHC-1 `handoff` draft, `learning_candidates`, and `journal_events`. `response-integrity-auditor` also adds `verdict`, `proof_level`, and `residual_summary`.
- `--journal-out`: JSONL memory journal drafts (`FINDING` / `TELEMETRY` with `actor`, `status: "OPEN"`, no `id`/`created_at`/`evidence`).

Gate mapping: `ALLOW` (clean), `WARN` (warnings only), `BLOCK` (failing findings or `P0`), `ESCALATE` (unverified premise, `P2`, Secret Shield FAIL, CRITICAL CVE, destructive SQL migration). Never downgrade `BLOCK` or `ESCALATE` without a verified re-run or human decision.

---

## 5. Merging Outputs into the Host Protocol

```bash
# 1. Archive completed sprint task blocks before manual TASKS.md merge
#    (--rollover does not import backlog snippets; review and merge TASK-*-XX manually)
python evals/rsi_orchestrator.py --rollover

# 2. Publish the emit-ready handoff draft as an immutable docs/handoffs/HO-YYYYMMDD-NNNN.json
python -c "import json; d=json.load(open('rsi-handoff.json', encoding='utf-8')); json.dump(d['handoff'], open('handoff-draft.json', 'w', encoding='utf-8'), indent=2)"
python evals/handoff_bus.py emit --file handoff-draft.json
python evals/handoff_bus.py inbox --to ai-gouvernance-auditor
python evals/handoff_bus.py reply <HO-ID> --outcome ACKNOWLEDGED --summary "Received"

# 3. Append journal drafts, validate, and regenerate the human-readable memory view
python evals/memory_journal.py append --file journal-drafts.jsonl
python evals/memory_journal.py validate
python evals/memory_journal.py render
```

`memory_journal.py append` assigns `MEM-YYYYMMDD-NNNN` IDs and timestamps and rejects secret-like content or out-of-workspace evidence. `handoff_bus.py emit` enforces workspace-confined artifacts with `sha256`, existing `task_id`, and no secret-like content.

---

## 6. Validation and Sync Gates

```bash
python scripts/sync_skills.py          # skills/<name>/ -> .agents/skills/<name>/ (all 9 modular skills)
python scripts/sync_skills.py --sync-to <TARGET_DIR_OR_GIT_URL>  # distribute all 9 skills to one target
python scripts/sync_skills.py --init-target <NEW_TARGET_DIR>    # create new target + distribute
python scripts/sync_skills.py --sync-targets                    # list registered targets
python scripts/sync_skills.py --sync-all                        # distribute to all registered targets
python scripts/sync_skills.py --refresh-native                  # refresh native skills in skills/ + mirrors
python scripts/validate_pack.py        # 9 modular skills (incl. 4 native RSI skills) + mirror parity
python evals/handoff_bus.py validate   # existing docs/handoffs manifests
python evals/memory_journal.py validate
python evals/security_audit.py
python evals/rsi_orchestrator.py --guardrail
python evals/rsi_orchestrator.py --sprint-gate
python evals/run_fullstack_eval.py     # expected 100/100 PASS
python -m unittest discover -s skills -p "test_*.py"
```

---

## 7. Native Mirror Policy

- The 4 native RSI skills (`ship-integrity-gate`, `cognitive-persona-arbiter`, `response-integrity-auditor`, `cognitive-heartbeat`) are now part of the modular registry in `skills/<name>/` and copied byte-for-byte into `.agents/skills/<name>/` excluding `.git`, `__pycache__`, `*.pyc`, `*.pyo`, and `.pytest_cache`.
- Never edit `.agents/skills/<name>/` directly. Edit `skills/<name>/` for pack-level deployment changes (and propagate upstream to the native source repo when applicable), then run `python scripts/sync_skills.py`. `validate_pack.py` validates all 9 skills including mirror parity (`resources/rsi-profile.json`, `SKILL.md` frontmatter and line budget, relative links, pure ASCII scripts).
- `scripts/sync_skills.py --refresh-native` pulls upstream changes from native source repositories into `skills/<name>/` and immediately refreshes the `.agents/skills/<name>/` mirror. Default remotes are configured for `ship-integrity-gate`, `cognitive-persona-arbiter`, and `response-integrity-auditor`; `cognitive-heartbeat` (`cognitive-rsi-ops`) has no remote, so pass `--native-source cognitive-heartbeat=<local-path-or-git-url>`.
- `ship-integrity-gate` additionally keeps its `agensi-pack/package/` and release ZIP in sync from its source repository.
- `cognitive-heartbeat` is a read-only aggregator: all capabilities are `false` and it emits no backlog, sidecar, or journal drafts.

---

## 8. Multi-Target Skill Distribution

`python scripts/sync_skills.py` supports distributing all 9 modular pack skills (5 pack-authored + 4 native RSI skills, all sourced from `skills/`) into target projects:

| Option | Behavior |
| :--- | :--- |
| `--sync-to <TARGET>` | Existing local project directory, or remote git URL (`https://`, `ssh://`, `git://`, `file://`, SCP-like). Remote targets are shallow-cloned, updated under `.agents/skills/`, committed and pushed only when files changed. |
| `--init-target <TARGET_DIR>` | Creates a new local target directory (including parents) and installs all pack skills. Remote targets must already exist. |
| `--sync-targets` | Lists locally registered targets from gitignored `.agents/telemetry/skill_sync_targets.json` (`kind`, skill count, last sync, pack version). |
| `--sync-all` | Re-distributes to every registered local or remote target. |
| `--refresh-native` | Refreshes the 4 native RSI skills in `skills/<name>/` from their source repos and syncs `.agents/skills/<name>/` (`--native-source NAME=SOURCE` overrides/adds a source). |
| `--skill <name>` / `--dry-run` | Restricts to one skill / previews without writing, committing, or pushing. |

Safety guards reject symlinked targets, the pack repository itself (and paths inside it), filesystem root/home, system or credential directories (`.ssh`, `.aws`, `.gnupg`, etc.), and remote URLs containing credentials. Distributed skills exclude `.git`, `__pycache__`, `*.pyc`, and `.pytest_cache`; unrelated/custom skills already in a target are left untouched. Local targets are registered after a successful non-dry-run sync; remote URLs are registered the same way.

---

## 9. Related Documents

- Canonical protocol contract: [`Agentic-RSI-Protocol/docs/RSI_INTEROP.md`](https://github.com/Cism-Ch/Agentic-RSI-Protocol/blob/main/docs/RSI_INTEROP.md)
- Protocol operations: [`Agentic-RSI-Protocol/docs/AGENT_OPERATIONS.md`](https://github.com/Cism-Ch/Agentic-RSI-Protocol/blob/main/docs/AGENT_OPERATIONS.md)
- Pack rule `[R-PACK-05]` / `[R-PACK-06]`: [`.agents/rules/modules/skill_pack.md`](../.agents/rules/modules/skill_pack.md)
- Pack catalog and quick commands: [`README.md`](../README.md)
