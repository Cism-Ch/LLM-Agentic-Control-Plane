---
name: doc-drift-gate
description: >-
  Deterministic documentary watch gate for AI agent workspaces. Detects
  code-to-doc drift against a declarative doc-map.json, broken local Markdown
  links, orphaned docs/specs/ files missing from docs/specs/README.md, and
  documentation bloat (SKILL.md, TASKS.md, docs/specs/*.md line budgets).
  Supports progressive disclosure blueprints and optional RSI sidecars.
---

# Doc Drift Gate

Keep working documents synchronized with code without loading every spec into context and without relying solely on prompt discipline.

## 1. What It Checks

1. **Code-to-Doc Drift (`DOC-DRIFT-*`):** compares changed files (from `--files`, `--diff-only`, or `--base <ref>`) against [resources/doc-map.json](./resources/doc-map.json) and flags missing doc updates when the mapped doc exists in the repo. Suppress explicitly only when genuinely unaffected via `--no-doc-impact "<reason>"`.
2. **Broken Local Markdown Links (`DOC-LINK-01`):** scans `README.md`, `AGENTS.md`, `docs/**/*.md` (excluding `docs/archive/`), and `skills/*/SKILL.md` for local file links whose target does not exist on disk.
3. **Orphaned Specs (`DOC-ORPHAN-01`):** when `docs/specs/` exists, verifies every `docs/specs/*.md` file (except `README.md`) is referenced from `docs/specs/README.md`.
4. **Doc Bloat (`DOC-BLOAT-*`):** enforces concise agent-readable line ceilings (`SKILL.md <= 200`, `docs/TASKS.md <= 250`, `docs/specs/*.md <= 300`, configurable in `doc-map.json`).

## 2. Usage

```bash
# Full link, orphan, and bloat scan on the current repository
python skills/doc-drift-gate/scripts/doc_drift_gate.py --cwd .

# Check code-to-doc drift for a PR or explicit file list
python skills/doc-drift-gate/scripts/doc_drift_gate.py --cwd . --base origin/main
python skills/doc-drift-gate/scripts/doc_drift_gate.py --cwd . --files skills/doc-drift-gate/SKILL.md README.md docs/RSI_INTEROP.md

# Strict mode with JSON + RSI sidecars
python skills/doc-drift-gate/scripts/doc_drift_gate.py --cwd . --strict --format json \
  --out doc-drift.json --tasks-out doc-backlog.md \
  --handoff-out rsi-handoff.json --journal-out journal-drafts.jsonl
```

### Key CLI Flags

| Flag | Purpose |
| :--- | :--- |
| `--cwd <path>` | Target repository root (default: `.`). |
| `--map <path>` | Custom `doc-map.json` path (default: bundled `resources/doc-map.json`). |
| `--base <ref>` / `--diff-only` | Inspect changed files via `git diff`. |
| `--files <path...>` | Explicit list of changed workspace-relative files. |
| `--no-doc-impact <reason>` | Explicit justification when mapped code changes have zero doc impact. |
| `--strict` | Return exit code `1` on warnings as well as errors. |
| `--format {text,json}` | Output format (default: `text`). |
| `--tasks-out` / `--handoff-out` / `--journal-out` | Optional standalone RSI outputs. |

## 3. Progressive Disclosure Blueprint

For new application repositories using `docs/specs/`, see the compact index and file responsibilities in [references/specs-templates.md](./references/specs-templates.md).

## 4. Zero Reward Hacking Rule

- Never update docs to claim unimplemented behavior.
- Never rewrite append-only history (`docs/memory/journal.jsonl`, `docs/handoffs/`).
- After legitimate edits to files cited in `docs/memory/journal.jsonl`, run `python evals/memory_journal.py refresh-evidence --path <file> --reason "<why>"`.

## 5. Verification

```bash
python skills/doc-drift-gate/evals/test_doc_drift_gate.py -v
```

## 6. RSI Interop (Optional)

- **Profile:** [resources/rsi-profile.json](./resources/rsi-profile.json) (`domain: doc_drift`, `task_prefix: TASK-DOC`, `record_prefix: DOC`, `handoff_target: lead`).
- **Never edits SSOT directly:** merge sidecars via host protocol commands.
