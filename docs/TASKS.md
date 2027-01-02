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

## Active Sprint 08: MCP & Skill Supply-Chain Gate

## Active Sprint 09: Multi-Target Skill Distribution & Native Refresh

## Active Sprint 10: Native RSI Skills Promoted to Modular Registry

## Active Sprint 11: Documentation & README Refresh

## Active Sprint 12: Guardrail Post-Closure Scope Fallback

## Active Sprint 13: Public README Polish & Governance Sections

## Active Sprint 14: Controlled RSI Self-Capitalization Loop

## Active Sprint 15: RSI Capability Expansion

## Active Sprint 16: Cognitive Persona Arbiter Capability Expansion

## Active Sprint 17: Cognitive Persona Arbiter <-> RSI Automation

## Active Sprint 18: Skill & RSI Protocol Improvement Roadmap

- [x] **`TASK-IMP-01` [P1] - RSI Protocol (`8.5 -> 9.5`): Append-only evidence hash refresh & XS fast-track pulse tip**
  - **Target files:** `evals/memory_journal.py`, `evals/rsi_orchestrator.py`, `evals/tests/test_memory_evidence_refresh.py`, `docs/archive/tasks/sprint_archive_2027_01.md`, `docs/TASKS.md`
  - **Acceptance criteria:** `refresh-evidence` appends immutable `STATUS` events with new `sha256` (never rewrites history), `validate_journal_path` honors refreshed hashes only if matching current disk content, `--pulse` prints XS fast-track hint, unit tests & full eval 100/100 pass.

- [x] **`TASK-IMP-02` [P1] - `mcp-skill-supply-chain-gate` (`8.0 -> 9.2`): Activate GitHub Actions workflow & pre-sync option**
  - **Target files:** `.github/workflows/skill-mcp-scan.yml`, `scripts/sync_skills.py`, `skills/mcp-skill-supply-chain-gate/*`, `.agents/skills/mcp-skill-supply-chain-gate/*`, `skills/response-integrity-auditor/references/supply-chain-verifier.md`, `.agents/skills/response-integrity-auditor/references/supply-chain-verifier.md`, `evals/memory_journal.py`, `evals/tests/test_memory_evidence_refresh.py`, `docs/TASKS.md`
  - **Acceptance criteria:** workflow runs baseline SARIF + optional Cisco/NVIDIA jobs; `sync_skills.py` supports optional `--supply-chain-gate`; tests pass.

- [x] **`TASK-IMP-03` [P1] - `cognitive-heartbeat` (`6.5 -> 8.5`): Scheduled/CI deterministic report runner**
  - **Target files:** `skills/cognitive-heartbeat/*`, `.agents/skills/cognitive-heartbeat/*`, `evals/cognitive_heartbeat.py`, `docs/TASKS.md`
  - **Acceptance criteria:** `--format json` report summarizing open `AHC-1` threads, open journal entries, stale rules and remediation hints.

- [x] **`TASK-IMP-04` [P2] - `cognitive-persona-arbiter` (`8.5 -> 9.3`): PreToolUse hook template for automatic `--record`**
  - **Target files:** `skills/cognitive-persona-arbiter/*`, `.agents/skills/cognitive-persona-arbiter/*`, `docs/RSI_INTEROP.md`, `docs/TASKS.md`
  - **Acceptance criteria:** documented hook template triggering `--record` on risky calls without relying only on prompt discipline.

- [ ] **`TASK-IMP-05` [P2] - `response-integrity-auditor` (`8.0 -> 9.0`): Claim-evidence linter in `response_sidecar.py`**
  - **Target files:** `skills/response-integrity-auditor/*`, `.agents/skills/response-integrity-auditor/*`, `docs/TASKS.md`
  - **Acceptance criteria:** flags uncited `[VERIFIED]` assertions and irreversible actions lacking rollback steps; unit tests pass.

- [ ] **`TASK-IMP-06` [P2] - `ship-integrity-gate` (`9.0 -> 9.5`): Python/pack-repo awareness**
  - **Target files:** `skills/ship-integrity-gate/*`, `.agents/skills/ship-integrity-gate/*`, `docs/TASKS.md`
  - **Acceptance criteria:** detects `pyproject.toml`, skips irrelevant Next.js LCP hints cleanly, preserves zero-dependency mode.

- [ ] **`TASK-IMP-07` [P3] - `ai-safety-auditor` (`7.5 -> 8.8`): Synthetic red-team & guardrail test fixtures**
  - **Target files:** `skills/ai-safety-auditor/*`, `.agents/skills/ai-safety-auditor/*`, `docs/TASKS.md`
  - **Acceptance criteria:** reusable fixtures under `resources/test-fixtures/` for prompt injection, permission escape, and timeout fail-safe.

- [ ] **`TASK-IMP-08` [P3] - `repo-readiness` (`7.5 -> 8.5`): Continuous PR/delta check mode**
  - **Target files:** `skills/repo-readiness/*`, `.agents/skills/repo-readiness/*`, `docs/TASKS.md`
  - **Acceptance criteria:** flags missing `LICENSE`/`SECURITY.md`, stale badges, and broken local links on PRs.

- [ ] **`TASK-IMP-09` [P3] - `ai-gouvernance-auditor` (`7.0 -> 8.3`): Ingest safety & supply-chain sidecars**
  - **Target files:** `skills/ai-gouvernance-auditor/*`, `.agents/skills/ai-gouvernance-auditor/*`, `docs/TASKS.md`
  - **Acceptance criteria:** `governance_backlog.py` consumes `ai-safety-auditor` and `mcp-skill-supply-chain-gate` sidecars into `TASK-GOV-XX`.

- [ ] **`TASK-IMP-10` [P3] - `modern-web-audit-gate` (`7.0 -> 8.2`): Auto-skip non-frontend repositories**
  - **Target files:** `skills/modern-web-audit-gate/*`, `.agents/skills/modern-web-audit-gate/*`, `docs/TASKS.md`
  - **Acceptance criteria:** cleanly skips with informative message when no frontend artifacts exist; supports hybrid monorepo scope flags.

- [x] **`TASK-DOC-03` [P1] - Documentary watch (`docs_freshness.md` + Skill #10 `doc-drift-gate`)**
  - **Target files:** `.agents/rules/modules/docs_freshness.md`, `AGENTS.md`, `skills/doc-drift-gate/*`, `.agents/skills/doc-drift-gate/*`, `pyproject.toml`, `README.md`, `docs/RSI_INTEROP.md`, `docs/TASKS.md`
  - **Acceptance criteria:** progressive-disclosure + zero-reward-hacking rule module linked in `AGENTS.md`; zero-dependency `doc_drift_gate.py` checks diff-to-doc drift, broken local Markdown links, orphaned `docs/specs/` files, and doc bloat with RSI sidecars (`--tasks-out`/`--handoff-out`/`--journal-out`); unit tests pass; synced; `validate_pack.py` (10 skills), `memory_engine.py --audit`, `security_audit.py`, and `run_fullstack_eval.py` 100/100 pass.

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
| 2027-01-01 | `TASK-IMP-01` | Append-only evidence hash refresh (`memory_journal.py refresh-evidence`), refreshed-hash validation, XS fast-track pulse tip, tests and task archive rollover | `evals/memory_journal.py`, `evals/rsi_orchestrator.py`, `evals/tests/test_memory_evidence_refresh.py`, `docs/archive/tasks/sprint_archive_2027_01.md`, `docs/TASKS.md` |
| 2027-01-01 | `TASK-IMP-02` | Activated `.github/workflows/skill-mcp-scan.yml` (baseline SARIF + opt-in Cisco/NVIDIA jobs), added `sync_skills.py --supply-chain-gate` pre-sync baseline gate, fixed repeated append-only evidence refreshes, rewrote self-flagging docs, aligned CI reference and added tests | `.github/workflows/skill-mcp-scan.yml`, `scripts/sync_skills.py`, `skills/mcp-skill-supply-chain-gate/*`, `.agents/skills/mcp-skill-supply-chain-gate/*`, `skills/response-integrity-auditor/references/supply-chain-verifier.md`, `.agents/skills/response-integrity-auditor/references/supply-chain-verifier.md`, `evals/memory_journal.py`, `evals/tests/test_memory_evidence_refresh.py`, `docs/TASKS.md` |
| 2027-01-01 | `TASK-IMP-03` | Extended `cognitive_heartbeat.py` into a deterministic scheduled/CI report runner: JSON report now summarizes open AHC-1 threads, open journal entries, stale rules, remediation hints and stable summary counts with configurable paths; documented CI/scheduling workflow in `cognitive-heartbeat` skill and added tests | `evals/cognitive_heartbeat.py`, `skills/cognitive-heartbeat/SKILL.md`, `skills/cognitive-heartbeat/evals/test_heartbeat_report.py`, `.agents/skills/cognitive-heartbeat/*`, `docs/TASKS.md` |
| 2027-01-02 | `TASK-DOC-03` | Added the `docs_freshness.md` progressive-disclosure and zero-reward-hacking rule module linked from `AGENTS.md`; added zero-dependency Skill #10 `doc-drift-gate` (code-to-doc drift via `doc-map.json`, broken Markdown links, orphaned specs, doc bloat, RSI sidecars) with tests, README/RSI interop/pyproject updates and 10-skill sync | `.agents/rules/modules/docs_freshness.md`, `AGENTS.md`, `skills/doc-drift-gate/*`, `.agents/skills/doc-drift-gate/*`, `pyproject.toml`, `README.md`, `docs/RSI_INTEROP.md`, `docs/TASKS.md` |
| 2027-01-02 | `TASK-IMP-04` | Added fail-open `PreToolUse` hook (`hooks/pre_tool_use.py` + template) auto-recording risky shell/file-mutation calls via `arbiter_audit.py --record` with redacted assumptions, env controls, contract validation, docs and 13 tests | `skills/cognitive-persona-arbiter/*`, `.agents/skills/cognitive-persona-arbiter/*`, `docs/RSI_INTEROP.md`, `docs/TASKS.md` |

