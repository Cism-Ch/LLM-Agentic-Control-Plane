# Progressive Disclosure Blueprint (`docs/specs/`)

Use `docs/specs/` for application specification files so runtime RSI files (`docs/TASKS.md`, `docs/memory/`, `docs/handoffs/`, `docs/archive/`) stay clean at the root of `docs/`.

## Recommended Files

| File | Responsibility | Load When Touching |
| :--- | :--- | :--- |
| `docs/specs/README.md` | 15-line routing index linking every spec | Start of session |
| `docs/specs/PRD.md` | Problem, target users, MVP scope, explicit non-goals | Feature scoping |
| `docs/specs/TRD.md` | Measurable constraints (SLA, latency, security, env, compliance) | Auth, `.env*`, perf, security |
| `docs/specs/APP_FLOW.md` | User journeys, screens, redirects, loading/empty/error states | Pages, navigation, UX |
| `docs/specs/ARCHITECTURE.md` | Stack, directory layout, RSC/client boundaries, external services | Structural edits |
| `docs/specs/BACKEND_SCHEMA.md` | Single DB schema + indexes + RLS + background jobs/webhooks | `prisma/`, SQL migrations |
| `docs/specs/API_CONTRACT.md` | Endpoints, Server Actions `{ data, error }`, Zod schemas, errors | API routes, actions, webhooks |
| `docs/specs/DESIGN_SYSTEM.md` | Tokens, reusable components, responsive rules, accessibility | UI components, Tailwind |
| `docs/specs/TESTING.md` | Test pyramid, synthetic fixtures, Definition of Done | Tests, CI gates |
| `docs/specs/IMPLEMENTATION_PLAN.md` | Macro phases, dependencies, milestones, rollback (no task duplication) | Sprint planning |

*(Optional for AI apps: `AI_SAFETY_BRIEF.md` and `MCP_INVENTORY.md`.)*

## Keep `docs/specs/README.md` Current

`doc_drift_gate.py` checks that every `docs/specs/*.md` file (except `README.md`) is linked inside `docs/specs/README.md` and flags files exceeding `max_spec_lines` (default `300`).
