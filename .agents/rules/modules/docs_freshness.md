<!-- triggers: docs, spec, specs, PRD, TRD, APP_FLOW, BACKEND_SCHEMA, API_CONTRACT, DESIGN_SYSTEM, ARCHITECTURE, IMPLEMENTATION_PLAN, README, prisma, migration, schema, route, api, actions, component, skill, sync_skills -->
# Documentary Watch & Progressive Disclosure Rules

> Keep working documents accurate, compact, and synchronized with code — zero reward hacking.

- **[R-DOC-01] Progressive Disclosure Routing:** Load only the spec matching modified code instead of reading all of `docs/specs/`:
  - `prisma/**`, `supabase/migrations/**`, DB -> `docs/specs/BACKEND_SCHEMA.md`
  - `src/app/api/**`, Server Actions, webhooks -> `docs/specs/API_CONTRACT.md`
  - `src/app/**`, `components/**`, `styles/**` -> `docs/specs/APP_FLOW.md`, `docs/specs/DESIGN_SYSTEM.md`
  - `.env*`, auth, security, perf -> `.env.example`, `docs/specs/TRD.md`
  - `skills/**`, `scripts/sync_skills.py` -> `README.md`, `docs/RSI_INTEROP.md`
  - Structural/phase shifts -> `docs/specs/ARCHITECTURE.md`, `docs/specs/IMPLEMENTATION_PLAN.md`
- **[R-DOC-02] Zero Reward Hacking:** Never edit documentation to claim unimplemented behavior, never weaken acceptance criteria in `docs/TASKS.md` to pass a gate, and never rewrite append-only history (`docs/memory/journal.jsonl`, `docs/handoffs/`).
- **[R-DOC-03] Explicit No-Impact Override:** When a mapped source change genuinely has no documentation impact (e.g. internal refactor), record `no-doc-impact: <reason>` explicitly instead of skipping silently.
- **[R-DOC-04] Drift Gate Before Closure:** Run `python skills/doc-drift-gate/scripts/doc_drift_gate.py --cwd .` (add `--files ...` or `--base origin/main` on PRs) to catch broken local links, orphaned `docs/specs/` files, doc bloat, and code-to-doc drift.
- **[R-DOC-05] Evidence Hash Hygiene:** After legitimate updates to files referenced in `docs/memory/journal.jsonl`, run `python evals/memory_journal.py refresh-evidence --path <file> --reason "<why>"` instead of leaving stale hashes or editing history.
