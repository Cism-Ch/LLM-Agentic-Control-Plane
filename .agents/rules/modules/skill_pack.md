<!-- triggers: skill, SKILL.md, rubric, sync_skills, validate_pack -->
# Skill Pack Modularity Rules

> Domain invariants for every skill authored under `skills/<skill-name>/`.

- **[R-PACK-01] Modular Isolation:** Author each new skill in its own directory `skills/<skill-name>/` (`SKILL.md`, `references/`, `resources/`, `scripts/`, `evals/`). Never author pack skills directly inside `.agents/skills/`.
- **[R-PACK-02] Progressive Disclosure:** Keep `SKILL.md` concise (< 200 lines) with YAML frontmatter (`name`, `description`) and load bulky domain checklists on demand from `references/`.
- **[R-PACK-03] Pure ASCII Tooling:** All Python scripts under `skills/*/scripts/` and `scripts/` must be pure ASCII, zero-dependency, and covered by `evals/` unit tests.
- **[R-PACK-04] Sync & Parity Gate:** After editing any skill under `skills/`, run `python scripts/sync_skills.py` and `python scripts/validate_pack.py` before closing the task.
