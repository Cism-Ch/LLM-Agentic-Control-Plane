---
name: repo-readiness
description: >-
  Pre-push and GitHub launch readiness audit framework: evaluates a 12-item
  Launch Checklist (including Tech Stack, Badges, and optional Screenshots/Demo
  Video), 5 non-blocking Extra Credit items, and 4 blocking Repo Health Pillars
  (Documentation, Security, Maintainability, Performance). Use when the user asks
  if a repository is ready to push or publish on GitHub, wants a pre-release
  repo polish check, or asks for a GitHub readiness score.
---

# GitHub Repo Ready

Structured pre-push and launch readiness audit for GitHub repositories.

---

## 1. Execution Modes

1. **Pre-Push Express** *(fast safety & essentials check)*
   - Verify `.env` / `.gitignore` (`08`), dependency manifest (`04`), commit messages (`09`), build/tests (`10`), and **Security** + **Performance** blocking pillars.
2. **Full Launch Readiness Audit** *(complete `0–100%` score + 4 health pillars)*
   - Run [repo_scanner.py](./scripts/repo_scanner.py) on the target repository.
   - Compute readiness `%`, blocking pillar gates, and prioritized issues via [readiness_score.py](./scripts/readiness_score.py).
   - Render the report + RSI Sprint backlog via [report_builder.py](./scripts/report_builder.py) (modeled on [launch-report-template.md](./resources/launch-report-template.md)).
   - **AHC-1 Backlog Handoff (`docs/handoffs/`):** When `evals/handoff_bus.py` exists, write the `TASK-GH-XX` backlog inside the workspace (`--tasks-out <workspace-relative-path>`) and emit an immutable manifest with `python evals/handoff_bus.py emit --file <draft.json>`: `type: "backlog"`, `from: {"kind": "skill", "id": "repo-readiness"}`, `to: {"kind": "agent", "id": "lead"}`, `domain: "repo_readiness"`, `outcome: "BLOCKED"` if the verdict is `BLOCKED` else `"BACKLOG_READY"`, `gate: "BLOCK"` if verdict `BLOCKED` else `"WARN"` if open issues exist else `"ALLOW"`, `actions`: the generated `TASK-GH-XX` items, `artifacts`: the backlog file. Omit `task_id` unless the backlog task already exists in `docs/TASKS.md`; fall back to delivering the text backlog when the bus is unavailable.

---

## 2. Progressive Disclosure References

- **12-Item Launch Checklist:** [launch-checklist.md](./references/launch-checklist.md)
  - Items `02` (*Screenshots Added*) and `07` (*Demo Video*) are **optional** (`NOT_APPLICABLE` excludes them from the denominator).
  - Includes **Tech Stack Documented** (`11`) and **Badges Configured** (`12`).
- **Extra Credit & Blocking Health Pillars:** [extra-credit-and-health.md](./references/extra-credit-and-health.md)
  - **5 Extra Credit items** are **non-blocking** bonus checks.
  - **4 Repo Health Pillars** (*Documentation*, *Security*, *Maintainability*, *Performance*) are **blocking**: if any pillar fails its minimum threshold, the final verdict is **`BLOCKED`**.

---

## 3. Evidence & Verification Rules

- Always inspect actual files (`README.md`, `LICENSE`, `.gitignore`, dependency manifests) and `git log` / `git ls-files` before scoring.
- Never claim `Deployment Working` (`PASS`) without verifying build/test output or a live URL; otherwise mark `NOT_CHECKED`.
- Mark `Screenshots Added` or `Demo Video` as `NOT_APPLICABLE` when the repository is a backend API, CLI tool, or library that does not require visual media.

---

## 4. RSI Integration (Lightweight, Optional)

- **Profile:** Machine-readable contract in [rsi-profile.json](./resources/rsi-profile.json) (`domain: repo_readiness`, `task_prefix: TASK-GH`, `record_prefix: GH`, `capabilities`).
- **Backlog (`--tasks-out`):** Writes the standalone `TASK-GH-XX` backlog; never edit `docs/TASKS.md` directly. Merge after `python evals/rsi_orchestrator.py --rollover`.
- **Handoff sidecar (`--handoff-out`):** Writes an emit-ready AHC-1 draft (`handoff`, `task_ids`, `artifacts` with `sha256`) plus `learning_candidates` and `journal_events`; pass `handoff` to `python evals/handoff_bus.py emit --file <draft.json>`.
- **Journal drafts (`--journal-out`):** Writes JSONL drafts for `python evals/memory_journal.py append --file <drafts.jsonl>` (append-only; generated views are never hand-edited).
- **Fallback:** When the host protocol is absent, deliver the Markdown report and text backlog only.
