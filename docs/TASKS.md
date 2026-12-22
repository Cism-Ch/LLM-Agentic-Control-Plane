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
| (All Sprint 01 Done)    |  |                         |  | [x] TASK-INIT-01        |
|                         |  |                         |  | [x] TASK-AUDIT-01..05   |
|                         |  |                         |  | [x] TASK-PACK-02        |
+-------------------------+  +-------------------------+  +-------------------------+
```

---

## Active Sprint 01: Modular Pack & Website Audit Skill

- [x] **`TASK-AUDIT-05` - Targeted Remediations, RSI Sprint Export & Audit History Delta**
  - **Priority:** HIGH
  - **Target files:** `skills/website-audit/resources/rubric.json`, `skills/website-audit/scripts/audit_history.py`, `skills/website-audit/scripts/audit_score.py`, `skills/website-audit/scripts/report_builder.py`, `skills/website-audit/SKILL.md`, `skills/website-audit/evals/test_website_audit.py`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-05.01`: Add per-check `priority` and `remediation` for all 60 checks in `rubric.json`.
    - [x] `TASK-AUDIT-05.02`: Implement `audit_history.py` (target-keyed log, delta, `ACCEPTED_RISK`).
    - [x] `TASK-AUDIT-05.03`: Generate targeted remediation plan & Sprint-grouped `TASK-WEB-XX` backlog in `report_builder.py`.

- [x] **`TASK-PACK-02` - Pack Tooling, Static Scanner, Report Builder & RSI Rule Module**
  - **Priority:** HIGH
  - **Target files:** `skills/website-audit/scripts/static_audit.py`, `skills/website-audit/scripts/report_builder.py`, `scripts/validate_pack.py`, `skills/website-audit/evals/test_website_audit.py`, `skills/website-audit/SKILL.md`, `README.md`, `.agents/rules/modules/skill_pack.md`
  - **Acceptance criteria:**
    - [x] `TASK-PACK-02.01`: `static_audit.py` & `report_builder.py` implemented with unit tests passing.
    - [x] `TASK-PACK-02.02`: `validate_pack.py` validates all `skills/*/` and `.agents/skills/*/` parity.
    - [x] `TASK-PACK-02.03`: `.agents/rules/modules/skill_pack.md` (< 80 lines) passes `memory_engine.py --audit`.

- [x] **`TASK-AUDIT-01` - Website Audit Rubric, Scoring Guide & Report Template**
  - **Priority:** HIGH
  - **Target files:** `skills/website-audit/resources/rubric.json`, `skills/website-audit/resources/audit-report-template.md`, `skills/website-audit/references/scoring-and-action-plan.md`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-01.01`: Encode all 10 areas, 60 checklist items, 10 key metrics, and 5 scoring tiers in `rubric.json`.
    - [x] `TASK-AUDIT-01.02`: Document scoring rules, Quick Wins, and 4-step Action Plan.

- [x] **`TASK-AUDIT-02` - Website Audit `SKILL.md` & 10 Domain References**
  - **Priority:** HIGH
  - **Target files:** `skills/website-audit/SKILL.md`, `skills/website-audit/references/01-technical-seo.md` .. `10-analytics-tracking.md`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-02.01`: Concise `SKILL.md` with progressive disclosure and 3 execution modes.
    - [x] `TASK-AUDIT-02.02`: All 10 domain reference files covering 6 checks each + key metric.

- [x] **`TASK-AUDIT-03` - Deterministic Scripts & Modular Sync Tooling**
  - **Priority:** MEDIUM
  - **Target files:** `skills/website-audit/scripts/audit_score.py`, `skills/website-audit/scripts/validate_skill.py`, `scripts/sync_skills.py`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-03.01`: Pure-ASCII Python scripts with unit tests / validation passing.

- [x] **`TASK-AUDIT-04` - Local Installation, Evals & Integrity Audit**
  - **Priority:** HIGH
  - **Target files:** `.agents/skills/website-audit/`, `skills/website-audit/evals/`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-04.01`: Sync to `.agents/skills/website-audit/` and pass unit tests + structural validation.

---

## Completed Tasks History

| Date | Task ID | Title & Description | Created / Modified Files |
| :--- | :--- | :--- | :--- |
| 2026-12-22 | `TASK-INIT-01` | Modular pack initialization, RSI Protocol v0.4.0 & root governance skills (`response-integrity-auditor`, `cognitive-persona-arbiter`, `ship-integrity-gate`, `cognitive-heartbeat`) | `README.md`, `AGENTS.md`, `.agents/skills/*`, `docs/TASKS.md`, `.gitignore` |
| 2026-12-22 | `TASK-AUDIT-01` | Rubric (10 areas, 60 checks, 5 tiers), scoring guide & report template | `skills/website-audit/resources/*`, `skills/website-audit/references/scoring-and-action-plan.md` |
| 2026-12-22 | `TASK-AUDIT-02` | `website-audit` `SKILL.md` & 10 domain reference modules | `skills/website-audit/SKILL.md`, `skills/website-audit/references/01-*.md`..`10-*.md` |
| 2026-12-22 | `TASK-AUDIT-03` | Deterministic scorer, skill validator, modular sync script & unit tests | `skills/website-audit/scripts/*`, `scripts/sync_skills.py`, `skills/website-audit/evals/*` |
| 2026-12-22 | `TASK-AUDIT-04` | Local sync to `.agents/skills/website-audit/` & verification | `.agents/skills/website-audit/*` |
| 2026-12-22 | `TASK-PACK-02` | Git init, `static_audit.py`, `report_builder.py`, `validate_pack.py` & `skill_pack.md` | `skills/website-audit/scripts/*`, `scripts/validate_pack.py`, `.agents/rules/modules/skill_pack.md` |
| 2026-12-22 | `TASK-AUDIT-05` | Per-check remediations, `audit_history.py` delta log & RSI Sprint backlog export | `skills/website-audit/resources/rubric.json`, `skills/website-audit/scripts/*`, `skills/website-audit/SKILL.md` |
