<!-- triggers: skill, SKILL.md, rubric, sync_skills, validate_pack, rsi-profile, handoff-out, journal-out, mirror -->
# Skill Pack Modularity Rules

> Domain invariants for every skill authored under `skills/<skill-name>/`.

- **[R-PACK-01] Modular Isolation:** Author each new skill in its own directory `skills/<skill-name>/` (`SKILL.md`, `references/`, `resources/`, `scripts/`, `evals/`). Never author pack skills directly inside `.agents/skills/`.
- **[R-PACK-02] Progressive Disclosure:** Keep `SKILL.md` concise (< 200 lines) with YAML frontmatter (`name`, `description`) and load bulky domain checklists on demand from `references/`.
- **[R-PACK-03] Pure ASCII Tooling:** All Python scripts under `skills/*/scripts/` and `scripts/` must be pure ASCII, zero-dependency, and covered by `evals/` unit tests.
- **[R-PACK-04] Sync & Parity Gate:** After editing any skill under `skills/`, run `python scripts/sync_skills.py` and `python scripts/validate_pack.py` before closing the task.
- **[R-PACK-05] RSI Interop Contract:** Every skill ships `resources/rsi-profile.json` (`schema_version`, `skill`, `domain`, `task_prefix`, `record_prefix`, `capabilities`) validated by `validate_pack.py` and supports optional `--tasks-out` (backlog snippet), `--handoff-out` (JSON sidecar: `handoff` emit-ready AHC-1 draft, `task_ids`, `artifacts` with `sha256`, `learning_candidates`, `journal_events`), and `--journal-out` (JSONL memory journal drafts). Skills never edit `docs/TASKS.md` or `docs/memory/` directly; outputs are merged by the host protocol after `--rollover` / `handoff_bus.py emit` / `memory_journal.py append`.
- **[R-PACK-06] Native RSI Mirrors:** The 4 native RSI skills (`ship-integrity-gate`, `cognitive-persona-arbiter`, `response-integrity-auditor`, `cognitive-heartbeat`) live in their source repos and are mirrored under `.agents/skills/<name>/` (excluding caches). `validate_pack.py` enforces `resources/rsi-profile.json`, `SKILL.md` < 200 lines, pure ASCII Python scripts, and valid relative links on each mirror. Never edit a mirror directly without syncing the change back to its source repo; heartbeat declares `capabilities` all `false` (read-only aggregator).
