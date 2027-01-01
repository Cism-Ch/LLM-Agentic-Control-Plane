# [SSOT] TASKS.md - Central Registry & Task Tracker

> Single Source of Truth (SSOT) for orchestrating technical and functional tasks.
> Absolute rule for AI Agents: Consult before every task, update immediately on completion.
> Strict ceiling: 250 lines.

---

## Synthetic Kanban View

```
+-------------------------+  +-------------------------+  +-------------------------+
| [>] IN PROGRESS (SP 01) |  |   [?] FUTURE BACKLOG    |  |       [X] ARCHIVES      |
+-------------------------+  +-------------------------+  +-------------------------+
|                         |  |                         |  | [x] TASK-INIT-01        |
|                         |  |                         |  | [x] TASK-AUDIT-01..05   |
|                         |  |                         |  | [x] TASK-PACK-02        |
|                         |  |                         |  | [x] TASK-GITHUB-01..04  |
|                         |  |                         |  | [x] TASK-EVAL-01        |
|                         |  |                         |  | [x] TASK-GOV-01..04     |
|                         |  |                         |  | [x] TASK-SAFETY-01..04  |
|                         |  |                         |  | [x] TASK-GOV-05         |
|                         |  |                         |  | [x] TASK-GOV-06         |
|                         |  |                         |  | [x] TASK-HANDOFF-02     |
|                         |  |                         |  | [x] TASK-HANDOFF-03     |
|                         |  |                         |  | [x] TASK-PACK-03..04    |
|                         |  |                         |  | [x] TASK-PACK-05        |
|                         |  |                         |  | [x] TASK-PACK-06        |
|                         |  |                         |  | [x] TASK-PACK-07        |
|                         |  |                         |  | [x] TASK-MCP-01         |
|                         |  |                         |  | [x] TASK-PACK-08        |
|                         |  |                         |  | [x] TASK-DOC-01         |
+-------------------------+  +-------------------------+  +-------------------------+
```

---

## Active Sprint 01: Modular Pack & Website Audit Skill

---

## Active Sprint 02: Consultative AI Governance Audit Skill (`ai-gouvernance-auditor`)

---

## Active Sprint 03: Independent AI Safety Auditor & Governance Compatibility

---

## Active Sprint 04: Skill Name Correction

---

## Active Sprint 05: Agent Handoff Contract v1 (AHC-1) Adoption

---

## Active Sprint 06: Governance Skill Source-Repo AHC-1 Upgrade

---

## Active Sprint 07: RSI Interop Profiles, Sidecars & Memory Journal

- [x] `TASK-PACK-05` - Native RSI mirror upgrade, profile validation & release sync
  - **Target files:** `.agents/skills/ship-integrity-gate/`, `.agents/skills/cognitive-persona-arbiter/`, `.agents/skills/response-integrity-auditor/`, `.agents/skills/cognitive-heartbeat/`, `scripts/validate_pack.py`, `AGENTS.md`, `README.md`, `.agents/rules/modules/skill_pack.md`, `docs/memory/`
  - **Acceptance criteria:** the 4 native RSI skills are byte-synced from their source repos (no caches); each ships `resources/rsi-profile.json` and `SKILL.md` < 200 lines; `validate_pack.py` validates the 4 mirrors; all 3 eligible sidecars pass `handoff_bus.validate_manifest` and `memory_journal.validate_event`; `run_fullstack_eval.py` 100/100; `security_audit.py` and `--sprint-gate` pass.

- [x] **`TASK-PACK-06` - Pack RSI Interop Integration Guide & Cross-Links**
  - **Target files:** `docs/RSI_INTEROP.md`, `README.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`, `docs/memory/`
  - **Acceptance criteria:** document pack layout, profile locations, 8-skill capability table, concrete `--tasks-out`/`--handoff-out`/`--journal-out` commands, host merge workflow, validation gates and mirror policy; link from README, AGENTS.md and skill_pack.md; `validate_pack.py`, `memory_journal.py validate`, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 08: MCP & Skill Supply-Chain Gate

- [x] **`TASK-MCP-01` - Modular skill `mcp-skill-supply-chain-gate` (baseline + Cisco Skill Scanner + NVIDIA SkillSpector)**
  - **Target files:** `skills/mcp-skill-supply-chain-gate/*`, `.agents/skills/mcp-skill-supply-chain-gate/*`, `README.md`, `docs/RSI_INTEROP.md`, `docs/TASKS.md`
  - **Acceptance criteria:** standalone zero-dependency Python AST/YAML/MCP baseline scanner with optional `skill-scanner` and `skillspector` CLI orchestration, SARIF/JSON/text output, secret redaction, `resources/rsi-profile.json`, `--tasks-out`/`--handoff-out`/`--journal-out` sidecars, CI workflow template, unit tests passing, `sync_skills.py`, `validate_pack.py`, `security_audit.py` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 09: Multi-Target Skill Distribution & Native Refresh

- [x] **`TASK-PACK-07` - Pack multi-target sync (`--sync-to`, `--init-target`, `--sync-targets`, `--sync-all`, `--refresh-native`)**
  - **Target files:** `scripts/sync_skills.py`, `evals/tests/test_pack_sync.py`, `README.md`, `docs/RSI_INTEROP.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`
  - **Acceptance criteria:** all pack skills (5 modular + 4 native mirrors) distribute to local or remote git targets under `.agents/skills/` excluding caches, remote targets are shallow-cloned/committed/pushed only on changes, new targets via `--init-target`, registry `.agents/telemetry/skill_sync_targets.json` gitignored, `--refresh-native` refreshes native mirrors with `--native-source` overrides, safety guards (symlinks, inside/self pack, root/home, system/credential dirs, credential URLs) covered by unit tests; `sync_skills.py`, `validate_pack.py`, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 10: Native RSI Skills Promoted to Modular Registry

- [x] **`TASK-PACK-08` - Promote the 4 native RSI skills into the `skills/` modular registry**
  - **Target files:** `skills/ship-integrity-gate/*`, `skills/cognitive-persona-arbiter/*`, `skills/response-integrity-auditor/*`, `skills/cognitive-heartbeat/*`, `.agents/skills/{ship-integrity-gate,cognitive-persona-arbiter,response-integrity-auditor,cognitive-heartbeat}/*`, `scripts/sync_skills.py`, `scripts/validate_pack.py`, `evals/tests/test_pack_sync.py`, `README.md`, `docs/RSI_INTEROP.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`, `docs/memory/*`
  - **Acceptance criteria:** the 4 native skills are authored in `skills/<name>/` (caches excluded) and mirrored byte-for-byte in `.agents/skills/<name>/`; default `sync_skills.py` syncs all 9 modular skills; `--refresh-native` updates `skills/<name>/` then its mirror; `--sync-to`/`--sync-all` distribute all 9 from the modular registry; `validate_pack.py` validates 9 skills + mirror parity; unit tests, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 11: Documentation & README Refresh

- [x] **`TASK-DOC-01` - Refresh README and documentation for the unified 9-skill registry**
  - **Target files:** `README.md`, `docs/RSI_INTEROP.md`, `docs/LACP_ARCHITECTURE.md`, `AGENTS.md`, `docs/TASKS.md`, `docs/memory/*`
  - **Acceptance criteria:** README, RSI interop guide and architecture doc consistently describe all 9 modular skills (5 pack-authored + 4 native-sourced, including `mcp-skill-supply-chain-gate`), mirror parity, multi-target distribution, native refresh, validation gates and version 0.5.0; no broken local links or stale docs references; `validate_pack.py`, `memory_journal.py validate`, `security_audit.py`, `--guardrail`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 12: Guardrail Post-Closure Scope Fallback

- [x] **`TASK-EVAL-02` - Fix guardrail fallback to select the latest closed task**
  - **Target files:** `evals/rsi_orchestrator.py`, `evals/tests/test_evals.py`, `docs/TASKS.md`, `docs/memory/*`
  - **Acceptance criteria:** when no `[-]` task exists, `parse_active_tasks(include_just_closed=True)` returns the most recently listed `[x]` sprint task instead of the first; unit test covers multiple closed tasks; `eval_unit_tests`, `security_audit.py`, `--sprint-gate` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 13: Public README Polish & Governance Sections

- [x] **`TASK-DOC-02` - Upgrade README.md for presentation, regulatory disclaimers, and security posture**
  - **Target files:** `README.md`, `docs/TASKS.md`
  - **Acceptance criteria:** badges, table of contents, Mermaid diagram, Quick Start, Tech Stack, clean 9-skill catalog, AHC-1/RSI interop, multi-target sync, quality gates, regulatory & advisory disclaimer, security/privacy/disclosure policy, contributing guide, accurate license notice; pure ASCII; `validate_pack.py`, `security_audit.py` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 14: Controlled RSI Self-Capitalization Loop

- [x] **`TASK-RSI-01` - Controlled autocapitalization (`--capture`, `--promote`, `--apply`, `--consolidate`) & auto-trigger module**
  - **Target files:** `evals/memory_engine.py`, `evals/tests/test_memory_autocap.py`, `.agents/rules/modules/rsi_autocap.md`, `AGENTS.md`, `docs/TASKS.md`
  - **Acceptance criteria:** pure-ASCII lifecycle engine (`CANDIDATE -> APPROVED -> PROBATION -> PROVEN | RETIRED | SUPERSEDED | BLOCKED`), anti-weakening guard, local-reversible vs global-approval policy, 3-attempt circuit breaker, atomic apply & rollback respecting `<80L` module ceiling, `.agents/rules/modules/rsi_autocap.md` linked from `AGENTS.md`, unit tests passing, `memory_engine.py --audit`, `security_audit.py` and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 15: RSI Capability Expansion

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

## Active Sprint 16: Cognitive Persona Arbiter Capability Expansion

- [x] **`TASK-ARB-01` - Agent contract, Reach audit, 50-bias watchlist & RSI link**
  - **Target files:** `skills/cognitive-persona-arbiter/*`, `.agents/skills/cognitive-persona-arbiter/*`, `scripts/validate_pack.py`, `docs/TASKS.md`
  - **Acceptance criteria:** compact `resources/agent-contract.json` + `references/agent-contract.md` linked from `rsi-profile.json`; opt-in 9-factor Reach audit (`references/reach_audit.md`); 50-bias catalog JSON/markdown; `arbiter_audit.py` supports `--contract`, `--validate-contract`, `--biases`, `--reach-gaps`, new bottlenecks, optional telemetry fields with v2.2 compatibility, and RSI sidecar findings; `validate_pack.py` checks optional profile contract; sync + validate_pack pass.

- [x] **`TASK-ARB-02` - Unit tests, documentation & validation gates**
  - **Target files:** `skills/cognitive-persona-arbiter/*`, `.agents/skills/cognitive-persona-arbiter/*`, `scripts/validate_pack.py`, `evals/tests/test_arbiter_skill.py`, `README.md`, `docs/RSI_INTEROP.md`, `docs/LACP_ARCHITECTURE.md`, `docs/memory/*`, `docs/TASKS.md`
  - **Acceptance criteria:** tests cover contract validation, 50 unique biases, reach/bias recording, unknown-id rejection, legacy v2.2 compatibility, RSI sidecar findings, trigger guard; docs updated; `sync_skills.py`, `validate_pack.py`, unit tests, `security_audit.py`, `--guardrail`, `--sprint-gate`, and `run_fullstack_eval.py` 100/100 pass.

## Active Sprint 17: Cognitive Persona Arbiter <-> RSI Automation

- [x] **`TASK-ARB-RSI-01` - Automate arbiter_state coupling, autocap harvesting, and `--tasks-out`**
  - **Target files:** `evals/memory_engine.py`, `evals/rsi_orchestrator.py`, `skills/cognitive-persona-arbiter/scripts/arbiter_audit.py`, `skills/cognitive-persona-arbiter/resources/rsi-profile.json`, `skills/cognitive-persona-arbiter/resources/agent-contract.json`, `.agents/skills/cognitive-persona-arbiter/*`, `evals/tests/test_arbiter_rsi_automation.py`, `evals/tests/test_arbiter_skill.py`, `README.md`, `docs/RSI_INTEROP.md`, `docs/TASKS.md`
  - **Acceptance criteria:** `memory_engine.py` reads compact `arbiter_state.json` (never `arbiter_history.jsonl`) and harvests bottlenecks/biases/reach_gaps/sycophancy_blocked into `--capture`; `rsi_orchestrator.py --pulse` displays arbiter state; `arbiter_audit.py --record --tasks-out` writes deterministic `TASK-ARB-XX` Markdown and `rsi-profile.json` declares `tasks_out: true`; synced, docs updated, unit tests, `validate_pack.py`, `security_audit.py`, and `run_fullstack_eval.py` 100/100 pass.

## Completed Tasks History

| Date | Task ID | Title & Description | Created / Modified Files |
| :--- | :--- | :--- | :--- |
| 2026-12-22 | `TASK-INIT-01` | Modular pack initialization, RSI Protocol v0.4.0 & root governance skills (`response-integrity-auditor`, `cognitive-persona-arbiter`, `ship-integrity-gate`, `cognitive-heartbeat`) | `README.md`, `AGENTS.md`, `.agents/skills/*`, `docs/TASKS.md`, `.gitignore` |
| 2026-12-22 | `TASK-AUDIT-01` | Rubric (10 areas, 60 checks, 5 tiers), scoring guide & report template | `skills/modern-web-audit-gate/resources/*`, `skills/modern-web-audit-gate/references/scoring-and-action-plan.md` |
| 2026-12-22 | `TASK-AUDIT-02` | `modern-web-audit-gate` `SKILL.md` & 10 domain reference modules | `skills/modern-web-audit-gate/SKILL.md`, `skills/modern-web-audit-gate/references/01-*.md`..`10-*.md` |
| 2026-12-22 | `TASK-AUDIT-03` | Deterministic scorer, skill validator, modular sync script & unit tests | `skills/modern-web-audit-gate/scripts/*`, `scripts/sync_skills.py`, `skills/modern-web-audit-gate/evals/*` |
| 2026-12-22 | `TASK-AUDIT-04` | Local sync to `.agents/skills/modern-web-audit-gate/` & verification | `.agents/skills/modern-web-audit-gate/*` |
| 2026-12-22 | `TASK-PACK-02` | Git init, `static_audit.py`, `report_builder.py`, `validate_pack.py` & `skill_pack.md` | `skills/modern-web-audit-gate/scripts/*`, `scripts/validate_pack.py`, `.agents/rules/modules/skill_pack.md` |
| 2026-12-22 | `TASK-AUDIT-05` | Per-check remediations, `audit_history.py` delta log & RSI Sprint backlog export | `skills/modern-web-audit-gate/resources/rubric.json`, `skills/modern-web-audit-gate/scripts/*`, `skills/modern-web-audit-gate/SKILL.md` |
| 2026-12-22 | `TASK-GITHUB-01..04` | Skill #2 `repo-readiness` (12 Launch items, 5 non-blocking Extra Credit, 4 blocking Health Pillars, scanner, scorer, report & tests) | `skills/repo-readiness/*`, `.agents/skills/repo-readiness/*`, `README.md`, `pyproject.toml` |
| 2026-12-22 | `TASK-EVAL-01` | Fix false positives in `evals/security_audit.py` (docstrings, skill `test_*.py`, `SUP-*` doc rows) & capitalize `[R-PAT-07]` | `evals/security_audit.py`, `.agents/rules/modules/pattern_recognition.md` |
| 2026-12-22 | `TASK-GOV-01..04` | Skill #3 `ai-gouvernance-auditor` (EU/US/UK advisory references, 11 control domains, JSON catalog, report template, evidence scanner, tests) | `skills/ai-gouvernance-auditor/*`, `.agents/skills/ai-gouvernance-auditor/*`, `README.md`, `AGENTS.md`, `pyproject.toml` |
| 2026-12-22 | `TASK-SAFETY-01..04`, `TASK-GOV-05` | Skill #4 `ai-safety-auditor` (8 safety domains / 38 checks from AI Safety Checklist, 4 references, rubric, report template, evidence scanner, deterministic evaluator, tests) + `ai_safety` 12th governance domain compatibility | `skills/ai-safety-auditor/*`, `skills/ai-gouvernance-auditor/*`, `.agents/skills/*`, `README.md`, `AGENTS.md`, `pyproject.toml` |
| 2026-12-22 | `TASK-GOV-06` | Corrected governance skill name to `ai-gouvernance-auditor` across skill dir, frontmatter, catalog, tests, sync, docs, and `ai-safety-auditor` cross-references | `skills/ai-gouvernance-auditor/*`, `.agents/skills/ai-gouvernance-auditor/*`, `skills/ai-safety-auditor/*`, `.agents/skills/ai-safety-auditor/*`, `README.md`, `AGENTS.md`, `pyproject.toml`, `docs/TASKS.md` |
| 2026-12-25 | `TASK-HANDOFF-02` | Adopted AHC-1 immutable handoff bus across modular and governance skills (`emit`/`inbox`/`reply`, `TASK-WEB-XX`/`TASK-GH-XX` backlog handoffs, `ALLOW|BLOCK|ESCALATE` gates, open-thread aggregation) + synced RSI engine | `AGENTS.md`, `README.md`, `skills/*/SKILL.md`, `skills/*/references/*`, `skills/*/evals/*`, `.agents/skills/*`, `docs/TASKS.md`, `evals/*` |
| 2026-12-25 | `TASK-HANDOFF-03` | Upgraded the 4 governance skill source repos with AHC-1 handoffs (gate emit/reply, no silent downgrade, open-thread aggregation) and mirrored them into pack `.agents/skills/` | `.agents/skills/cognitive-heartbeat/*`, `.agents/skills/cognitive-persona-arbiter/*`, `.agents/skills/response-integrity-auditor/*`, `.agents/skills/ship-integrity-gate/*`, `docs/TASKS.md` |
| 2026-12-26 | `TASK-PACK-05` | Mirrored RSI profiles, sidecars and journal drafts in the 4 native RSI skill repos; extended `validate_pack.py` to validate mirrors, profiles and `<200` line ceiling; synced into pack `.agents/skills/` | `.agents/skills/{ship-integrity-gate,cognitive-persona-arbiter,response-integrity-auditor,cognitive-heartbeat}/*`, `scripts/validate_pack.py`, `AGENTS.md`, `README.md`, `.agents/rules/modules/skill_pack.md`, `docs/memory/*`, `docs/TASKS.md` |
| 2026-12-26 | `TASK-PACK-06` | Pack RSI Interop integration guide (layout, profile locations, 8-skill capability table, concrete CLI commands, host merge workflow, validation gates, mirror policy) linked from README, AGENTS.md and `skill_pack.md` (`[R-PACK-05]`) | `docs/RSI_INTEROP.md`, `README.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/memory/*`, `docs/TASKS.md` |
| 2026-12-26 | `TASK-MCP-01` | Skill #5 `mcp-skill-supply-chain-gate` (offline Python AST/text/MCP baseline + optional Cisco Skill Scanner & NVIDIA SkillSpector CLI orchestration, SARIF 2.1.0, secret redaction, RSI sidecars, CI workflow template, tests) | `skills/mcp-skill-supply-chain-gate/*`, `.agents/skills/mcp-skill-supply-chain-gate/*`, `pyproject.toml`, `README.md`, `docs/RSI_INTEROP.md`, `docs/TASKS.md` |
| 2026-12-26 | `TASK-PACK-07` | Multi-target pack skill distribution (`--sync-to`, `--init-target`, `--sync-targets`, `--sync-all` with local/remote git targets and gitignored registry) + native mirror refresh (`--refresh-native`, `--native-source`), cache exclusion, safety guards, docs and unit tests | `scripts/sync_skills.py`, `evals/tests/test_pack_sync.py`, `README.md`, `docs/RSI_INTEROP.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`, `docs/memory/*` |
| 2026-12-26 | `TASK-PACK-08` | Promoted the 4 native RSI skills (`ship-integrity-gate`, `cognitive-persona-arbiter`, `response-integrity-auditor`, `cognitive-heartbeat`) into the `skills/` modular registry; unified sync/refresh/validation to all 9 skills with mirror parity | `skills/{ship-integrity-gate,cognitive-persona-arbiter,response-integrity-auditor,cognitive-heartbeat}/*`, `scripts/sync_skills.py`, `scripts/validate_pack.py`, `evals/tests/test_pack_sync.py`, `README.md`, `docs/RSI_INTEROP.md`, `AGENTS.md`, `.agents/rules/modules/skill_pack.md`, `docs/TASKS.md`, `docs/memory/*` |
| 2026-12-26 | `TASK-DOC-01` | Refreshed README, RSI interop guide, architecture doc and AGENTS.md for the unified 9-skill registry, pack v0.5.0, MCP supply-chain gate, validation gates and multi-target distribution; fixed stale doc references and links | `README.md`, `docs/RSI_INTEROP.md`, `docs/LACP_ARCHITECTURE.md`, `AGENTS.md`, `docs/TASKS.md`, `docs/memory/*` |
| 2026-12-26 | `TASK-EVAL-02` | Fixed guardrail post-closure scope fallback to select the most recently listed `[x]` sprint task instead of the first; added unit test for multiple closed tasks | `evals/rsi_orchestrator.py`, `evals/tests/test_evals.py`, `docs/TASKS.md`, `docs/memory/*` |
| 2027-01-01 | `TASK-ARB-01`, `TASK-ARB-02` | Expanded `cognitive-persona-arbiter` v2.3.0 with compact agent contract linked to RSI profile, opt-in 9-factor Reach audit, 50-bias watchlist, bias/reach telemetry fields and CLI flags, RSI sidecar findings, validation in `validate_pack.py`, tests and docs | `skills/cognitive-persona-arbiter/*`, `.agents/skills/cognitive-persona-arbiter/*`, `scripts/validate_pack.py`, `evals/tests/test_arbiter_skill.py`, `README.md`, `docs/RSI_INTEROP.md`, `docs/LACP_ARCHITECTURE.md`, `docs/memory/*`, `docs/TASKS.md` |

