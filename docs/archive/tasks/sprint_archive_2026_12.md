# Archived Sprint Tasks (2026-12)

- [x] **`TASK-GITHUB-01` - GitHub Repo Ready Rubric & Report Template**
  - **Priority:** HIGH
  - **Target files:** `skills/repo-readiness/resources/rubric.json`, `skills/repo-readiness/resources/launch-report-template.md`
  - **Acceptance criteria:**
    - [x] `TASK-GITHUB-01.01`: Encode 12 Launch items (2 optional), 5 non-blocking Extra Credit, and 4 blocking Repo Health pillars.

- [x] **`TASK-GITHUB-02` - `repo-readiness` `SKILL.md` & Reference Modules**
  - **Priority:** HIGH
  - **Target files:** `skills/repo-readiness/SKILL.md`, `skills/repo-readiness/references/launch-checklist.md`, `skills/repo-readiness/references/extra-credit-and-health.md`
  - **Acceptance criteria:**
    - [x] `TASK-GITHUB-02.01`: Concise `SKILL.md` (< 200L) + complete references.

- [x] **`TASK-GITHUB-03` - Deterministic Scanner, Scorer & Report Builder**
  - **Priority:** HIGH
  - **Target files:** `skills/repo-readiness/scripts/repo_scanner.py`, `skills/repo-readiness/scripts/readiness_score.py`, `skills/repo-readiness/scripts/report_builder.py`
  - **Acceptance criteria:**
    - [x] `TASK-GITHUB-03.01`: Pure-ASCII scripts handling optional checks, blocking health pillars, and RSI backlog.

- [x] **`TASK-GITHUB-04` - Unit Tests, Pack Sync & Guardrail Validation**
  - **Priority:** HIGH
  - **Target files:** `skills/repo-readiness/evals/test_github_repo_ready.py`, `README.md`, `pyproject.toml`, `.agents/skills/repo-readiness/`
  - **Acceptance criteria:**
    - [x] `TASK-GITHUB-04.01`: Pass unit tests, `validate_pack.py`, and `rsi_orchestrator.py --guardrail`.

- [x] **`TASK-AUDIT-05` - Targeted Remediations, RSI Sprint Export & Audit History Delta**
  - **Priority:** HIGH
  - **Target files:** `skills/modern-web-audit-gate/resources/rubric.json`, `skills/modern-web-audit-gate/scripts/audit_history.py`, `skills/modern-web-audit-gate/scripts/audit_score.py`, `skills/modern-web-audit-gate/scripts/report_builder.py`, `skills/modern-web-audit-gate/SKILL.md`, `skills/modern-web-audit-gate/evals/test_website_audit.py`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-05.01`: Add per-check `priority` and `remediation` for all 60 checks in `rubric.json`.
    - [x] `TASK-AUDIT-05.02`: Implement `audit_history.py` (target-keyed log, delta, `ACCEPTED_RISK`).
    - [x] `TASK-AUDIT-05.03`: Generate targeted remediation plan & Sprint-grouped `TASK-WEB-XX` backlog in `report_builder.py`.

- [x] **`TASK-PACK-02` - Pack Tooling, Static Scanner, Report Builder & RSI Rule Module**
  - **Priority:** HIGH
  - **Target files:** `skills/modern-web-audit-gate/scripts/static_audit.py`, `skills/modern-web-audit-gate/scripts/report_builder.py`, `scripts/validate_pack.py`, `skills/modern-web-audit-gate/evals/test_website_audit.py`, `skills/modern-web-audit-gate/SKILL.md`, `README.md`, `.agents/rules/modules/skill_pack.md`
  - **Acceptance criteria:**
    - [x] `TASK-PACK-02.01`: `static_audit.py` & `report_builder.py` implemented with unit tests passing.
    - [x] `TASK-PACK-02.02`: `validate_pack.py` validates all `skills/*/` and `.agents/skills/*/` parity.
    - [x] `TASK-PACK-02.03`: `.agents/rules/modules/skill_pack.md` (< 80 lines) passes `memory_engine.py --audit`.

- [x] **`TASK-AUDIT-01` - Website Audit Rubric, Scoring Guide & Report Template**
  - **Priority:** HIGH
  - **Target files:** `skills/modern-web-audit-gate/resources/rubric.json`, `skills/modern-web-audit-gate/resources/audit-report-template.md`, `skills/modern-web-audit-gate/references/scoring-and-action-plan.md`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-01.01`: Encode all 10 areas, 60 checklist items, 10 key metrics, and 5 scoring tiers in `rubric.json`.
    - [x] `TASK-AUDIT-01.02`: Document scoring rules, Quick Wins, and 4-step Action Plan.

- [x] **`TASK-AUDIT-02` - Website Audit `SKILL.md` & 10 Domain References**
  - **Priority:** HIGH
  - **Target files:** `skills/modern-web-audit-gate/SKILL.md`, `skills/modern-web-audit-gate/references/01-technical-seo.md` .. `10-analytics-tracking.md`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-02.01`: Concise `SKILL.md` with progressive disclosure and 3 execution modes.
    - [x] `TASK-AUDIT-02.02`: All 10 domain reference files covering 6 checks each + key metric.

- [x] **`TASK-AUDIT-03` - Deterministic Scripts & Modular Sync Tooling**
  - **Priority:** MEDIUM
  - **Target files:** `skills/modern-web-audit-gate/scripts/audit_score.py`, `skills/modern-web-audit-gate/scripts/validate_skill.py`, `scripts/sync_skills.py`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-03.01`: Pure-ASCII Python scripts with unit tests / validation passing.

- [x] **`TASK-AUDIT-04` - Local Installation, Evals & Integrity Audit**
  - **Priority:** HIGH
  - **Target files:** `.agents/skills/modern-web-audit-gate/`, `skills/modern-web-audit-gate/evals/`
  - **Acceptance criteria:**
    - [x] `TASK-AUDIT-04.01`: Sync to `.agents/skills/modern-web-audit-gate/` and pass unit tests + structural validation.

- [x] **`TASK-GOV-01` - Multi-Jurisdiction Governance References & Report Template**
  - **Priority:** HIGH
  - **Target files:** `skills/ai-gouvernance-auditor/references/*`, `skills/ai-gouvernance-auditor/resources/*`
  - **Acceptance criteria:**
    - [x] `TASK-GOV-01.01`: EU/US/UK regulation reference, standards & frameworks, roles & oversight, controls checklist, strategy roadmap (all dated, advisory, ASCII-clean).
    - [x] `TASK-GOV-01.02`: `governance-audit-template.md` + `governance-controls.json` catalog.

- [x] **`TASK-GOV-02` - `ai-gouvernance-auditor` `SKILL.md` & Progressive Disclosure**
  - **Priority:** HIGH
  - **Target files:** `skills/ai-gouvernance-auditor/SKILL.md`
  - **Acceptance criteria:**
    - [x] `TASK-GOV-02.01`: Concise `SKILL.md` (< 200L) with frontmatter `name: ai-gouvernance-auditor`, 3 modes, consultative rules (no score/certification), valid relative links.

- [x] **`TASK-GOV-03` - Deterministic Evidence Scanner & Unit Tests**
  - **Priority:** HIGH
  - **Target files:** `skills/ai-gouvernance-auditor/scripts/governance_scan.py`, `skills/ai-gouvernance-auditor/evals/test_ai_governance_auditor.py`
  - **Acceptance criteria:**
    - [x] `TASK-GOV-03.01`: Pure-ASCII, zero-dependency fact-collector outputting JSON evidence (no scoring, no verdict).
    - [x] `TASK-GOV-03.02`: Unit tests cover evidence detection, empty repo, AI signals, and JSON CLI output.

- [x] **`TASK-GOV-04` - Pack Integration, Sync & Guardrail Validation**
  - **Priority:** HIGH
  - **Target files:** `README.md`, `AGENTS.md`, `pyproject.toml`, `.agents/skills/ai-gouvernance-auditor/`, `docs/TASKS.md`
  - **Acceptance criteria:**
    - [x] `TASK-GOV-04.01`: Sync to `.agents/skills/`, pass unit tests, `validate_pack.py`, `run_fullstack_eval.py`, `security_audit.py`, and `--sprint-gate`.

- [x] **`TASK-SAFETY-01` - AI Safety Rubric, References & Report Template**
  - **Priority:** HIGH
  - **Target files:** `skills/ai-safety-auditor/references/*`, `skills/ai-safety-auditor/resources/*`
  - **Acceptance criteria:**
    - [x] `TASK-SAFETY-01.01`: 8 safety domains / 38 checks in `safety-rubric.json`, 4 reference modules, and `safety-audit-template.md` (advisory evaluation, dated, ASCII-safe).

- [x] **`TASK-SAFETY-02` - `ai-safety-auditor` `SKILL.md` & Evaluation Workflow**
  - **Priority:** HIGH
  - **Target files:** `skills/ai-safety-auditor/SKILL.md`
  - **Acceptance criteria:**
    - [x] `TASK-SAFETY-02.01`: Concise `SKILL.md` (< 200L) with 3 modes, evidence hierarchy, status/severity vocabulary, advisory outcomes, and handoff to `ai-gouvernance-auditor`.

- [x] **`TASK-SAFETY-03` - Safety Evidence Scanner, Deterministic Evaluator & Unit Tests**
  - **Priority:** HIGH
  - **Target files:** `skills/ai-safety-auditor/scripts/*`, `skills/ai-safety-auditor/evals/test_ai_safety_auditor.py`
  - **Acceptance criteria:**
    - [x] `TASK-SAFETY-03.01`: Pure-ASCII `safety_scan.py` (neutral evidence hints) and `safety_evaluate.py` (validated findings -> advisory outcome, no numeric score).
    - [x] `TASK-SAFETY-03.02`: Unit tests cover scanner evidence, evaluator outcomes, validation errors, and CLI.

- [x] **`TASK-GOV-05` - `ai-gouvernance-auditor` AI Safety Domain & Reference Compatibility**
  - **Priority:** HIGH
  - **Target files:** `skills/ai-gouvernance-auditor/resources/governance-controls.json`, `skills/ai-gouvernance-auditor/references/04-controls-checklist.md`, `skills/ai-gouvernance-auditor/resources/governance-audit-template.md`, `skills/ai-gouvernance-auditor/SKILL.md`, `skills/ai-gouvernance-auditor/evals/test_ai_governance_auditor.py`, `.agents/skills/ai-gouvernance-auditor/`
  - **Acceptance criteria:**
    - [x] `TASK-GOV-05.01`: Add `ai_safety` as 12th governance control domain and cross-reference `ai-safety-auditor` in the checklist/template/SKILL.md.
    - [x] `TASK-GOV-05.02`: Update governance tests and keep `validate_pack.py` green.

- [x] **`TASK-SAFETY-04` - Pack Integration, Sync & Guardrail Validation**
  - **Priority:** HIGH
  - **Target files:** `README.md`, `AGENTS.md`, `pyproject.toml`, `.agents/skills/ai-safety-auditor/`, `docs/TASKS.md`
  - **Acceptance criteria:**
    - [x] `TASK-SAFETY-04.01`: Sync to `.agents/skills/`, pass all unit tests, `validate_pack.py`, `run_fullstack_eval.py`, `security_audit.py`, and `--sprint-gate`.

- [x] **`TASK-GOV-06` - Correct Governance Skill Name to `ai-gouvernance-auditor`**
  - **Priority:** MEDIUM
  - **Target files:** `skills/ai-gouvernance-auditor/*`, `.agents/skills/ai-gouvernance-auditor/*`, `skills/ai-safety-auditor/*`, `.agents/skills/ai-safety-auditor/*`, `README.md`, `AGENTS.md`, `pyproject.toml`, `docs/TASKS.md`
  - **Acceptance criteria:**
    - [x] `TASK-GOV-06.01`: Rename skill directory, test module, frontmatter `name`, catalog `skill_name`, scanner defaults, docs/tests, and `ai-safety-auditor` cross-references to `ai-gouvernance-auditor`; re-sync and keep all gates green.

- [x] **`TASK-HANDOFF-02` - Adopt AHC-1 Handoff Bus Across Modular and Governance Skills**
  - **Priority:** HIGH
  - **Target files:** `AGENTS.md`, `README.md`, `docs/TASKS.md`, `skills/modern-web-audit-gate/SKILL.md`, `skills/modern-web-audit-gate/evals/test_website_audit.py`, `skills/repo-readiness/SKILL.md`, `skills/repo-readiness/evals/test_github_repo_ready.py`, `skills/ai-gouvernance-auditor/SKILL.md`, `skills/ai-gouvernance-auditor/references/04-controls-checklist.md`, `skills/ai-gouvernance-auditor/evals/test_ai_governance_auditor.py`, `skills/ai-safety-auditor/SKILL.md`, `skills/ai-safety-auditor/references/04-reporting-and-handoff.md`, `skills/ai-safety-auditor/evals/test_ai_safety_auditor.py`, `.agents/skills/*`
  - **Acceptance criteria:**
    - [x] `TASK-HANDOFF-02.01`: Document AHC-1 emission/consumption in pack skills (`ai-safety-auditor` -> `ai-gouvernance-auditor`, `inbox`/`reply`, `TASK-WEB-XX`/`TASK-GH-XX` backlogs, gate `ALLOW|BLOCK|ESCALATE`, open-thread aggregation) and project rules in `AGENTS.md`.
    - [x] `TASK-HANDOFF-02.02`: Add pack skill tests for handoff docs, sync to `.agents/skills/`, and pass all skill tests, `scripts/validate_pack.py`, `run_fullstack_eval.py --quick` (`100/100 PASS`), `security_audit.py`, and `--sprint-gate`.

- [x] **`TASK-HANDOFF-03` - Sync AHC-1 Handoff Contracts from Governance Skill Source Repos**
  - **Priority:** HIGH
  - **Target files:** `.agents/skills/cognitive-heartbeat/SKILL.md`, `.agents/skills/cognitive-persona-arbiter/SKILL.md`, `.agents/skills/cognitive-persona-arbiter/README.md`, `.agents/skills/response-integrity-auditor/SKILL.md`, `.agents/skills/ship-integrity-gate/SKILL.md`, `.agents/skills/ship-integrity-gate/scripts/test_ship_integrity_gate.py`, `docs/TASKS.md`
  - **Acceptance criteria:**
    - [x] `TASK-HANDOFF-03.01`: Bring AHC-1 gate handoff (`emit`/`reply`, `ALLOW|WARN|BLOCK|ESCALATE`, no silent downgrade) to `cognitive-persona-arbiter`, `response-integrity-auditor`, and `ship-integrity-gate` source repos, and open-handoff aggregation to `cognitive-heartbeat`; add regression tests where harnesses exist.
    - [x] `TASK-HANDOFF-03.02`: Mirror updated governance skills into pack `.agents/skills/`, verify source tests and pack validation/security gates pass.

- [x] **`TASK-PACK-03` - RSI Skill Profiles, Validator Extension & Interop Documentation**
  - **Priority:** HIGH
  - **Target files:** `skills/modern-web-audit-gate/resources/rsi-profile.json`, `skills/repo-readiness/resources/rsi-profile.json`, `skills/ai-gouvernance-auditor/resources/rsi-profile.json`, `skills/ai-safety-auditor/resources/rsi-profile.json`, `scripts/validate_pack.py`, `.agents/rules/modules/skill_pack.md`, `AGENTS.md`, `README.md`
  - **Acceptance criteria:**
    - [x] `TASK-PACK-03.01`: Add `resources/rsi-profile.json` to all 4 skills and validate profile presence/schema/sync parity plus `SKILL.md` < 200 lines in `validate_pack.py`.

- [x] **`TASK-PACK-04` - Lightweight RSI Outputs (`--tasks-out`, `--handoff-out`, `--journal-out`) Across the 4 Skills**
  - **Priority:** HIGH
  - **Target files:** `skills/modern-web-audit-gate/scripts/report_builder.py`, `skills/repo-readiness/scripts/report_builder.py`, `skills/ai-safety-auditor/scripts/safety_evaluate.py`, `skills/ai-gouvernance-auditor/scripts/governance_backlog.py`, `skills/*/SKILL.md`, `skills/*/evals/test_*.py`, `.agents/skills/`, `evals/memory_journal.py`, `evals/telemetry_hook.py`, `evals/rsi_orchestrator.py`, `evals/version_manager.py`, `evals/security_audit.py`, `evals/tests/test_evals.py`, `.agents/workflows/rsi-feature.md`, `docs/TASKS.md`, `docs/memory/`
  - **Acceptance criteria:**
    - [x] `TASK-PACK-04.01`: web/repo `report_builder.py` write RSI handoff sidecars and journal drafts; `safety_evaluate.py` emits `TASK-SAFETY-XX`, gate mapping, and sidecar to `ai-gouvernance-auditor`; new `governance_backlog.py` validates observations and emits non-blocking `TASK-GOV-XX`.
    - [x] `TASK-PACK-04.02`: Add unit tests, sync `.agents/skills/`, pass `validate_pack.py`, protocol tests, and `--guardrail`.
