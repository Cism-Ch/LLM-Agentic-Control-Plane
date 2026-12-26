<!-- RSI-PROTOCOL:START -->
# AGENTS.md - AI Agent Reference & RSI Protocol

This document governs engineering guidelines, codebase governance, and the Recursive Self-Improvement (RSI) protocol.

---

### Inviolable Rules Summary

1. **Engineering & Security Invariants (SSOT: `.agents/rules/system_core.md` + `modules/`):**
   - Zero type/lint errors, strict runtime validation, UI canonical layout/design-system fidelity with 0 orphaned components (`ui_frontend.md`), and secure-by-default public routes/actions/uploads (`api_backend.md`, `security_auth.md`).
2. **Task Tracking (Inviolable SSOT - `docs/TASKS.md`, `< 250` lines):**
   - **No Unregistered Coding:** Attach every change to a task (`TASK-DOMAIN-XX`) with `Target files` and criteria. Mark `[-]` at start, `[!]` (`BLOCKED`) on unresolvable impasse, `[x]` after `python evals/run_fullstack_eval.py` (`100/100 PASS`). Never weaken tests or validators to bypass a failure without explicit user approval.
   - **Fast-Track `[Scope: XS]`:** For `<= 2` files with `Blast Radius: LOW` outside DB/Auth/API/security, skip `--map`, `--impact`, `rsi-specialist`, and Phase 3 (unless a `Learning Trigger` fires).
3. **RSI Protocol (Recursive Self-Improvement):**
   - **Modular Procedural Memory:** Load targeted `< 80L` modules via `python evals/memory_engine.py --inject [files]` (auto-discovers custom `*.md` modules via `<!-- triggers: ... -->`).
   - **Closed Learning Loop:** On `FAIL -> PASS` recovery (`rsi_learning_trigger`), security audits, or specialist `CAPITALIZATION_CANDIDATE` findings, run `python evals/memory_engine.py --propose` and `--persona meta` if a recurring/structural lesson applies.
   - **On-Demand Specialist Reviews (`rsi-specialist`):** For `M`/`L`/`XL` tasks or sensitive layers, summon an isolated read-only persona via `python evals/memory_engine.py --persona <architect|db|security|ui|qa>`.
   - **Workflow & Operations:** Follow `/rsi-feature` (`.agents/workflows/rsi-feature.md`) and `docs/AGENT_OPERATIONS.md`.
   - **Cross-Skill Handoffs (`AHC-1`):** Exchange cross-skill/agent handoffs as immutable JSON manifests under `docs/handoffs/HO-YYYYMMDD-NNNN.json` via `python evals/handoff_bus.py` (`emit`, `reply`, `inbox`, `thread`, `list`, `validate`); replies link by `thread_id`/`reply_to` (no in-place edits), artifacts must be workspace-confined with `sha256`, `task_id` must exist in `docs/TASKS.md`, and secret-like content is rejected.
   - **Project Memory Journal (`docs/memory/`):** Record durable decisions (with rationale and rejected alternatives), findings, lessons, and open questions via `python evals/memory_journal.py` (`decide`, `add`, `append`, `resolve`, `list`, `show`, `summary`, `render`, `validate`). `docs/memory/journal.jsonl` is append-only; status changes are new `STATUS` events linked by `supersedes`; `docs/memory/MEMORY.md` is generated, never hand-edited; never store secrets. Detailed run telemetry appends locally to gitignored `.agents/telemetry/telemetry_history.jsonl`.
   - **Post-Commit Target Sync:** On the source protocol repo, always ask the user before running `--sync-all` / `--sync-to <dir>` and ask for any other unsynchronized project disk paths. If `--sync-to` backs up a pre-existing `AGENTS.md`, evaluate its rules against `system_core.md` / `modules/` and ask the user how to merge uncovered or conflicting rules.
4. **Anti-Saturation Test Cadence & Memory Duality:**
   - Micro-edits without global suite -> Milestone `--quick` -> Task closure full eval -> Sprint closure `--sprint-gate`. IDE Artifacts for episodic memory; `.agents/rules/modules/` for durable procedural rules.
5. **Mandatory Pre-Commit Security & Performance Audit:**
   - Before any `git commit`, verify `evals/security_audit.py` (0 secrets, anti-patterns, or supply-chain alerts), run `python evals/rsi_orchestrator.py --sprint-gate` (prod CVEs, oversized `public/` assets, N+1 DB loops, LCP review on modified UI pages), and confirm zero unvalidated inputs, missing rate-limits, or insecure shortcuts in the diff.
<!-- RSI-PROTOCOL:END -->

## Project-Specific Rules

<!-- Preserved automatically across --sync-to / --sync-all updates. Add project-specific invariants or overrides below. -->
- **Modular Skill Pack (`modern-web-audit-gate`, `repo-readiness`, `ai-gouvernance-auditor`, `ai-safety-auditor` & futurs skills) :** Concevoir chaque skill sous `skills/<name>/` (`SKILL.md` < 200L, scripts Python pure ASCII), puis exécuter `python scripts/sync_skills.py` et `python scripts/validate_pack.py` avant clôture.
- **Native RSI Skill Mirrors :** Les 4 skills natifs (`ship-integrity-gate`, `cognitive-persona-arbiter`, `response-integrity-auditor`, `cognitive-heartbeat`) sont édités dans leurs dépôts sources respectifs puis recopiés exactement (hors `__pycache__`/caches) dans `.agents/skills/`. Chacun embarque `resources/rsi-profile.json` et `SKILL.md` < 200 lignes ; `python scripts/validate_pack.py` valide les 4 miroirs (profils, frontmatter, liens, scripts ASCII, budget de lignes).
- **`cognitive-persona-arbiter` :** Appliquer le routage déterministe (`deterministic > analytical > conversational`) et la vérification des prémisses (anti-complaisance) sur chaque tour technique.
- **`response-integrity-auditor` :** Lancer un audit contradictoire (`[VERIFIED]` vs `[HYPOTHESIS]`) avant toute action irréversible (push, release, suppression) ou livraison structurelle.
- **`ship-integrity-gate` :** Exécuter la gate pré-commit/pré-release (secrets, CVE, assets, N+1, LCP, RLS) avant tout commit ou clôture de sprint.
- **`cognitive-heartbeat` :** Utiliser pour la convergence de règles inter-projets et l'audit périodique de dette/taille des modules.
- **Cross-Skill Handoffs (`AHC-1`) :** Échanger les handoffs entre skills/agents via des manifestes JSON immuables sous `docs/handoffs/HO-YYYYMMDD-NNNN.json` avec `python evals/handoff_bus.py` (`emit`, `reply`, `inbox --to <skill>`, `thread`, `list`, `validate`). `ai-safety-auditor` émet vers `ai-gouvernance-auditor` (`inbox`/`reply`), `modern-web-audit-gate` et `repo-readiness` émettent leurs backlogs `TASK-WEB-XX`/`TASK-GH-XX`, `ship-integrity-gate` et `response-integrity-auditor` routent `ALLOW|BLOCK|ESCALATE`, et `cognitive-heartbeat` agrège les threads ouverts. Jamais de réécriture en place; artifacts confinés au workspace avec `sha256` et `task_id` existant dans `docs/TASKS.md`.
- **Pack RSI Interop (`[R-PACK-05]`) :** Chaque skill fournit `resources/rsi-profile.json` et des sorties optionnelles `--tasks-out` / `--handoff-out` (sidecar `rsi-handoff.json`) / `--journal-out` (brouillons JSONL pour `evals/memory_journal.py append`). Les skills n'écrivent jamais `docs/TASKS.md` ni `docs/memory/` directement; fusion après `--rollover` / `handoff_bus.py emit` / `memory_journal.py append`. Guide d'intégration du pack : `docs/RSI_INTEROP.md` (contrat canonique : `Agentic-RSI-Protocol/docs/RSI_INTEROP.md`).
