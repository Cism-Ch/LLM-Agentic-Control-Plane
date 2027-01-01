# Archived Sprint Tasks (2027-01)

- [x] **`TASK-PACK-06` - Pack RSI Interop Integration Guide & Cross-Links**
  - **Target files:** `docs/RSI_INTEROP.md`, `README.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`, `docs/memory/`
  - **Acceptance criteria:** document pack layout, profile locations, 8-skill capability table, concrete `--tasks-out`/`--handoff-out`/`--journal-out` commands, host merge workflow, validation gates and mirror policy; link from README, AGENTS.md and skill_pack.md; `validate_pack.py`, `memory_journal.py validate`, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-MCP-01` - Modular skill `mcp-skill-supply-chain-gate` (baseline + Cisco Skill Scanner + NVIDIA SkillSpector)**
  - **Target files:** `skills/mcp-skill-supply-chain-gate/*`, `.agents/skills/mcp-skill-supply-chain-gate/*`, `README.md`, `docs/RSI_INTEROP.md`, `docs/TASKS.md`
  - **Acceptance criteria:** standalone zero-dependency Python AST/YAML/MCP baseline scanner with optional `skill-scanner` and `skillspector` CLI orchestration, SARIF/JSON/text output, secret redaction, `resources/rsi-profile.json`, `--tasks-out`/`--handoff-out`/`--journal-out` sidecars, CI workflow template, unit tests passing, `sync_skills.py`, `validate_pack.py`, `security_audit.py` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-PACK-07` - Pack multi-target sync (`--sync-to`, `--init-target`, `--sync-targets`, `--sync-all`, `--refresh-native`)**
  - **Target files:** `scripts/sync_skills.py`, `evals/tests/test_pack_sync.py`, `README.md`, `docs/RSI_INTEROP.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`
  - **Acceptance criteria:** all pack skills (5 modular + 4 native mirrors) distribute to local or remote git targets under `.agents/skills/` excluding caches, remote targets are shallow-cloned/committed/pushed only on changes, new targets via `--init-target`, registry `.agents/telemetry/skill_sync_targets.json` gitignored, `--refresh-native` refreshes native mirrors with `--native-source` overrides, safety guards (symlinks, inside/self pack, root/home, system/credential dirs, credential URLs) covered by unit tests; `sync_skills.py`, `validate_pack.py`, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-PACK-08` - Promote the 4 native RSI skills into the `skills/` modular registry**
  - **Target files:** `skills/ship-integrity-gate/*`, `skills/cognitive-persona-arbiter/*`, `skills/response-integrity-auditor/*`, `skills/cognitive-heartbeat/*`, `.agents/skills/{ship-integrity-gate,cognitive-persona-arbiter,response-integrity-auditor,cognitive-heartbeat}/*`, `scripts/sync_skills.py`, `scripts/validate_pack.py`, `evals/tests/test_pack_sync.py`, `README.md`, `docs/RSI_INTEROP.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`, `docs/memory/*`
  - **Acceptance criteria:** the 4 native skills are authored in `skills/<name>/` (caches excluded) and mirrored byte-for-byte in `.agents/skills/<name>/`; default `sync_skills.py` syncs all 9 modular skills; `--refresh-native` updates `skills/<name>/` then its mirror; `--sync-to`/`--sync-all` distribute all 9 from the modular registry; `validate_pack.py` validates 9 skills + mirror parity; unit tests, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-DOC-01` - Refresh README and documentation for the unified 9-skill registry**
  - **Target files:** `README.md`, `docs/RSI_INTEROP.md`, `docs/LACP_ARCHITECTURE.md`, `AGENTS.md`, `docs/TASKS.md`, `docs/memory/*`
  - **Acceptance criteria:** README, RSI interop guide and architecture doc consistently describe all 9 modular skills (5 pack-authored + 4 native-sourced, including `mcp-skill-supply-chain-gate`), mirror parity, multi-target distribution, native refresh, validation gates and version 0.5.0; no broken local links or stale docs references; `validate_pack.py`, `memory_journal.py validate`, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-EVAL-02` - Fix guardrail fallback to select the latest closed task**
  - **Target files:** `evals/rsi_orchestrator.py`, `evals/tests/test_evals.py`, `docs/TASKS.md`, `docs/memory/*`
  - **Acceptance criteria:** when no `[-]` task exists, `parse_active_tasks(include_just_closed=True)` returns the most recently listed `[x]` sprint task instead of the first; unit test covers multiple closed tasks; `eval_unit_tests`, `security_audit.py`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-DOC-02` - Upgrade README.md for presentation, regulatory disclaimers, and security posture**
  - **Target files:** `README.md`, `docs/TASKS.md`
  - **Acceptance criteria:** badges, table of contents, Mermaid diagram, Quick Start, Tech Stack, clean 9-skill catalog, AHC-1/RSI interop, multi-target sync, quality gates, regulatory & advisory disclaimer, security/privacy/disclosure policy, contributing guide, accurate license notice; pure ASCII; `validate_pack.py`, `security_audit.py` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-RSI-01` - Controlled autocapitalization (`--capture`, `--promote`, `--apply`, `--consolidate`) & auto-trigger module**
  - **Target files:** `evals/memory_engine.py`, `evals/tests/test_memory_autocap.py`, `.agents/rules/modules/rsi_autocap.md`, `AGENTS.md`, `docs/TASKS.md`
  - **Acceptance criteria:** pure-ASCII lifecycle engine (`CANDIDATE -> APPROVED -> PROBATION -> PROVEN | RETIRED | SUPERSEDED | BLOCKED`), anti-weakening guard, local-reversible vs global-approval policy, 3-attempt circuit breaker, atomic apply & rollback respecting `<80L` module ceiling, `.agents/rules/modules/rsi_autocap.md` linked from `AGENTS.md`, unit tests passing, `memory_engine.py --audit`, `security_audit.py` and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-RSI-CAP-01` - Add candidate lifecycle status report**
  - **Target files:** `evals/memory_engine.py`, `evals/tests/test_memory_autocap.py`, `.agents/rules/modules/rsi_autocap.md`, `docs/TASKS.md`
  - **Acceptance criteria:** add `--status` JSON/text report, expose lifecycle counters and candidate risk metrics, add unit tests, run full eval 100/100.

- [x] **`TASK-RSI-CAP-02` - Evidence-weighted rule consolidation**
  - **Target files:** `evals/memory_engine.py`, `evals/tests/test_memory_autocap.py`, `.agents/rules/modules/rsi_autocap.md`, `docs/TASKS.md`
  - **Acceptance criteria:** deterministic composite score from recurrence, hits, recurrences since apply, gate failures and age; promote only proven evidence; unit tests pass.

- [x] **`TASK-RSI-CAP-03` - Cross-project heartbeat convergence**
  - **Target files:** `evals/memory_engine.py`, `evals/cognitive_heartbeat.py`, `evals/tests/test_memory_autocap.py`, `docs/TASKS.md`
  - **Acceptance criteria:** compare registered targets, report duplicate/conflicting/stale rules, emit review-only findings, no silent cross-project mutations.

- [x] **`TASK-RSI-CAP-04` - Gate findings to learning candidates**
  - **Target files:** `evals/memory_engine.py`, `evals/rsi_orchestrator.py`, `evals/tests/test_memory_autocap.py`, `docs/TASKS.md`
  - **Acceptance criteria:** ship/security/response findings feed reviewed candidates with evidence, deduplication and anti-weakening guard.

- [x] **`TASK-RSI-CAP-05` - CI-native RSI reports**
  - **Target files:** `evals/memory_engine.py`, `evals/cognitive_heartbeat.py`, `evals/rsi_orchestrator.py`, `evals/run_fullstack_eval.py`, `evals/security_audit.py`, `evals/version_manager.py`, `evals/tests/test_memory_autocap.py`, `evals/tests/test_evals.py`, `.agents/rules/modules/rsi_autocap.md`, `docs/memory/journal.jsonl`, `docs/memory/MEMORY.md`, `docs/TASKS.md`
  - **Acceptance criteria:** JSON/SARIF-compatible lifecycle and gate output with stable exit codes, CI-safe no-transcript fallback, restored guardrail post-closure fallback regression (`closed_sprint_tasks[-1:]`) and unit tests.

- [x] **`TASK-ARB-01` - Agent contract, Reach audit, 50-bias watchlist & RSI link**
  - **Target files:** `skills/cognitive-persona-arbiter/*`, `.agents/skills/cognitive-persona-arbiter/*`, `scripts/validate_pack.py`, `docs/TASKS.md`
  - **Acceptance criteria:** compact `resources/agent-contract.json` + `references/agent-contract.md` linked from `rsi-profile.json`; opt-in 9-factor Reach audit (`references/reach_audit.md`); 50-bias catalog JSON/markdown; `arbiter_audit.py` supports `--contract`, `--validate-contract`, `--biases`, `--reach-gaps`, new bottlenecks, optional telemetry fields with v2.2 compatibility, and RSI sidecar findings; `validate_pack.py` checks optional profile contract; sync + validate_pack pass.

- [x] **`TASK-ARB-02` - Unit tests, documentation & validation gates**
  - **Target files:** `skills/cognitive-persona-arbiter/*`, `.agents/skills/cognitive-persona-arbiter/*`, `scripts/validate_pack.py`, `evals/tests/test_arbiter_skill.py`, `README.md`, `docs/RSI_INTEROP.md`, `docs/LACP_ARCHITECTURE.md`, `docs/memory/*`, `docs/TASKS.md`
  - **Acceptance criteria:** tests cover contract validation, 50 unique biases, reach/bias recording, unknown-id rejection, legacy v2.2 compatibility, RSI sidecar findings, trigger guard; docs updated; `sync_skills.py`, `validate_pack.py`, unit tests, `security_audit.py`, `--guardrail`, `--sprint-gate`, and `run_fullstack_eval.py` 100/100 pass.

- [x] **`TASK-ARB-RSI-01` - Automate arbiter_state coupling, autocap harvesting, and `--tasks-out`**
  - **Target files:** `evals/memory_engine.py`, `evals/rsi_orchestrator.py`, `skills/cognitive-persona-arbiter/scripts/arbiter_audit.py`, `skills/cognitive-persona-arbiter/resources/rsi-profile.json`, `skills/cognitive-persona-arbiter/resources/agent-contract.json`, `.agents/skills/cognitive-persona-arbiter/*`, `evals/tests/test_arbiter_rsi_automation.py`, `evals/tests/test_arbiter_skill.py`, `README.md`, `docs/RSI_INTEROP.md`, `docs/TASKS.md`
  - **Acceptance criteria:** `memory_engine.py` reads compact `arbiter_state.json` (never `arbiter_history.jsonl`) and harvests bottlenecks/biases/reach_gaps/sycophancy_blocked into `--capture`; `rsi_orchestrator.py --pulse` displays arbiter state; `arbiter_audit.py --record --tasks-out` writes deterministic `TASK-ARB-XX` Markdown and `rsi-profile.json` declares `tasks_out: true`; synced, docs updated, unit tests, `validate_pack.py`, `security_audit.py`, and `run_fullstack_eval.py` 100/100 pass.
