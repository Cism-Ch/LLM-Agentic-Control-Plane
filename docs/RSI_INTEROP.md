# Pack RSI Interop Guide (Profiles, Sidecars & Memory Journal)

> How skills in `Cism-AI-Skill-Pack` expose optional RSI artifacts and hand them off to a host running the Agentic RSI Protocol.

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
| Modular pack skill (4) | `skills/<name>/` | `.agents/skills/<name>/` via `python scripts/sync_skills.py` | `skills/<name>/resources/rsi-profile.json` (copied with the skill) |
| Native RSI mirror (4) | its own source repository | `.agents/skills/<name>/` copied byte-for-byte (caches excluded) | `.agents/skills/<name>/resources/rsi-profile.json` |

Every profile carries `schema_version: "1.0"`, `skill`, `domain`, `task_prefix`, `record_prefix`, `handoff_target`, and `capabilities {tasks_out, handoff_out, journal_out}`. `scripts/validate_pack.py` enforces the profile contract, `SKILL.md` frontmatter and `< 200` lines, valid relative links, pure ASCII Python scripts, and sync parity for the modular skills.

---

## 3. Skills Covered by the Contract

| Skill | Location | Domain | Task / record prefix | `handoff_target` | Capabilities | CLI entrypoint |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `modern-web-audit-gate` | `skills/` | `web_audit` | `TASK-WEB` / `WEB` | `lead` | all `true` | `skills/modern-web-audit-gate/scripts/report_builder.py --findings ...` |
| `repo-readiness` | `skills/` | `repo_readiness` | `TASK-GH` / `GH` | `lead` | all `true` | `skills/repo-readiness/scripts/report_builder.py --findings ...` |
| `ai-gouvernance-auditor` | `skills/` | `ai_governance` | `TASK-GOV` / `GOV` | `lead` | all `true` | `skills/ai-gouvernance-auditor/scripts/governance_backlog.py --observations ...` |
| `ai-safety-auditor` | `skills/` | `ai_safety` | `TASK-SAFETY` / `SAFETY` | `ai-gouvernance-auditor` | all `true` | `skills/ai-safety-auditor/scripts/safety_evaluate.py --findings ...` |
| `ship-integrity-gate` | mirror | `ship_integrity` | `TASK-SHIP` / `SHIP` | `lead` | all `true` | `.agents/skills/ship-integrity-gate/scripts/ship_integrity_gate.py` |
| `response-integrity-auditor` | mirror | `response_integrity` | `TASK-RESP` / `RESP` | `lead` | all `true` | `.agents/skills/response-integrity-auditor/scripts/response_sidecar.py --findings ...` |
| `cognitive-persona-arbiter` | mirror | `cognitive_arbitration` | `TASK-ARB` / `ARB` | `lead` | `tasks_out: false`, `handoff_out` / `journal_out: true` | `.agents/skills/cognitive-persona-arbiter/scripts/arbiter_audit.py --record ... --handoff-out ... --journal-out ...` |
| `cognitive-heartbeat` | mirror | `cognitive_heartbeat` | `TASK-HB` / `HB` | `lead` | all `false` (read-only aggregator) | no output flags; consumes `handoff_bus.py list` and `memory_journal.py summary` |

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

# Native mirror: ship integrity gate
python .agents/skills/ship-integrity-gate/scripts/ship_integrity_gate.py \
  --tasks-out ship-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Native mirror: response integrity sidecar (findings JSON -> verdict + sidecar)
python .agents/skills/response-integrity-auditor/scripts/response_sidecar.py --findings response-findings.json \
  --tasks-out resp-backlog.md --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl

# Native mirror: persona arbiter (record first, then sidecar/journal outputs)
python .agents/skills/cognitive-persona-arbiter/scripts/arbiter_audit.py --record \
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
python scripts/sync_skills.py          # skills/<name>/ -> .agents/skills/<name>/ (modular only)
python scripts/validate_pack.py        # 4 modular skills + 4 native RSI mirrors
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

- The 4 native RSI skills are edited only in their source repositories, then copied into `.agents/skills/<name>/` byte-for-byte excluding `__pycache__`, `*.pyc`, and `.pytest_cache`.
- Never edit a mirror directly. `validate_pack.py` validates each mirror (`resources/rsi-profile.json`, `SKILL.md` frontmatter and line budget, relative links, pure ASCII scripts).
- `ship-integrity-gate` additionally keeps its `agensi-pack/package/` and release ZIP in sync from its source repository.
- `cognitive-heartbeat` is a read-only aggregator: all capabilities are `false` and it emits no backlog, sidecar, or journal drafts.

---

## 8. Related Documents

- Canonical protocol contract: [`Agentic-RSI-Protocol/docs/RSI_INTEROP.md`](https://github.com/Cism-Ch/Agentic-RSI-Protocol/blob/main/docs/RSI_INTEROP.md)
- Protocol operations: [`Agentic-RSI-Protocol/docs/AGENT_OPERATIONS.md`](https://github.com/Cism-Ch/Agentic-RSI-Protocol/blob/main/docs/AGENT_OPERATIONS.md)
- Pack rule `[R-PACK-05]` / `[R-PACK-06]`: [`.agents/rules/modules/skill_pack.md`](../.agents/rules/modules/skill_pack.md)
- Pack catalog and quick commands: [`README.md`](../README.md)
