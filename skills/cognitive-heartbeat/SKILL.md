---
name: cognitive-heartbeat
description: Orchestrates multi-project cognitive observability, 15-minute periodic heartbeat cycles, cross-project rule convergence, technical debt audits, and on-the-fly rule injection/capture for AI coding agents.
---

# Cognitive Heartbeat & Multi-Project RSI Skill

This skill turns `cognitive-rsi-ops` into an autonomous, decentralized knowledge hub for all local coding projects. It enables AI agents to prevent repeated errors across projects sharing the same tech stack (e.g., Next.js, Prisma, Tailwind, Supabase) while preserving project-specific invariants without technical debt.

---

## 1. Core Capabilities

### A. Contextual Injection on the Fly (< 10ms)
Before writing or modifying code, inject the exact domain rules matching your target files:
```bash
python path/to/cognitive-rsi-ops/cli.py inject src/app/api/route.ts prisma/schema.prisma
```
*Outputs modular directives strictly from `.agents/rules/modules/*.md` (< 80 lines each).*

### B. On-the-Fly Rule Capture & Playbook Immunization
When you resolve an incident or identify a critical invariant, capture it immediately:
```bash
python path/to/cognitive-rsi-ops/cli.py capture --module db --rule "[R-DB-XX] Always validate ObjectId format before querying MongoDB." --scope project
```
*Assigns the next sequential ID, backups the module in `.agent/backups/rules/`, and synchronizes with the Central Hub.*

### C. 15-Minute Periodic Heartbeat Cycle
Executes cross-project rule aggregation, technical debt auditing, and consensus deliberation:
```bash
python path/to/cognitive-rsi-ops/cli.py heartbeat
```

### D. Aggregate Open Cross-Skill Handoffs (`AHC-1`) & Memory Journal
During each heartbeat cycle, inspect open handoff threads and open memory entries:
```bash
python evals/handoff_bus.py list --open --json
python evals/memory_journal.py summary --json
python evals/memory_journal.py list --open --json
```
Report `Handoffs: N open (M to <skill>)` from `--pulse` plus open journal entries (`FINDING`/`QUESTION`/`ESCALATED`), escalate `ESCALATED` threads and unresolved high-impact entries, and record unresolved handoffs/journal items as cross-project debt in hub deliberation notes. Never mutate existing manifests or journal files directly; reply through `python evals/handoff_bus.py reply <HO-ID> --outcome ACKNOWLEDGED|RESOLVED|ESCALATED --summary "..."` and resolve entries through `python evals/memory_journal.py resolve <MEM-ID> --status RESOLVED --note "..."`. The skill is a read-only aggregator: `resources/rsi-profile.json` (`domain: cognitive_heartbeat`, `task_prefix: TASK-HB`, `record_prefix: HB`, `capabilities` all `false`) declares that it emits no backlog, handoff, or journal drafts.

---

## 2. Scheduling the 15-Minute Heartbeat Automation

In agentic environments supporting cron scheduling (such as Google Antigravity or IDE task schedulers), schedule the standing heartbeat daemon:

```python
schedule(
    CronExpression="*/15 * * * *",
    IsDaemon=True,
    Prompt="[Cognitive Heartbeat] Execute 'python cli.py heartbeat'. Inspect cross-project rule convergence in hub/central_hub.json, review candidate rules, flag any technical debt or technology mismatches, and update deliberation threads."
)
```

---

## 3. Deliberation & Peer Review Protocol

Agents participate in multi-agent rule review across repositories:
```bash
# Validate or endorse a proven rule
python path/to/cognitive-rsi-ops/cli.py hub discuss --hub-id HUB-DB-xxxx --action VALIDATE --note "Verified in OfferAnalyst: prevents connection pool exhaustion in serverless."

# Challenge an overly permissive or project-leaking rule
python path/to/cognitive-rsi-ops/cli.py hub discuss --hub-id HUB-SEC-yyyy --action DEBT_AUDIT --note "Rule contains hardcoded project path. Needs to be generalized or scoped to PROJECT_SPECIFIC."
```

---

## 4. Inviolable Anti-Debt Rules

1. **Never Overwrite or Delete Local Rules**: All existing local rules (`[R-DOM-XX]`) are strictly immutable.
2. **Fine-Grained Stack Isolation**: Never inject database-provider-specific rules (e.g., `MongoDB @db.ObjectId`) into projects using different database engines (`PostgreSQL`, `SQLite`).
3. **80-Line Module Ceiling**: Modules in `.agents/rules/modules/` must remain below 80 lines. Consolidate overlapping directives losslessly when full.
