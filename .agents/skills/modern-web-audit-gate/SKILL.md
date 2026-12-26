---
name: modern-web-audit-gate
description: >-
  Comprehensive 10-area website audit framework (Technical SEO, Performance,
  Mobile Usability, On-Page SEO, User Experience, Conversion Optimization,
  Content Quality, Security, Accessibility, and Analytics & Tracking) with a
  0-100 Overall Health Score, Quick Wins triage, and 4-step Audit Action Plan.
  Use when the user asks to audit a website, web app, landing page, or local
  frontend codebase for SEO, speed, UX, conversion, security, or accessibility.
---

# Website Audit

Structured website audit workflow based on **10 Core Areas (60 checks)**, a deterministic **0–100 Health Score**, **5 Quick Wins**, and a **4-Step Action Plan**.

---

## 1. Execution Modes

Choose the mode matching the user's request:

1. **Quick Wins Express** *(fast triage)*
   - Inspect only the 5 Quick Wins: Page speed, Broken links & 404s, Image optimization, Titles & meta descriptions, Mobile usability.
   - Read [scoring-and-action-plan.md](./references/scoring-and-action-plan.md).
2. **Targeted Area Audit** *(1 to N specific areas)*
   - Load **only** the requested area modules from the table below.
3. **Full 10-Area Website Audit** *(complete `/100` Health Score)*
   - Evaluate all 10 areas sequentially or in batches, compute the score via [audit_score.py](./scripts/audit_score.py), and format using [audit-report-template.md](./resources/audit-report-template.md).

---

## 2. Progressive Disclosure Routing (10 Core Areas)

Load **only** the reference modules needed for the active audit scope:

| # | Area | Key Metric | Reference Module |
| :-: | :--- | :--- | :--- |
| 1 | Technical SEO | Crawl Errors | [01-technical-seo.md](./references/01-technical-seo.md) |
| 2 | Performance | PageSpeed Score | [02-performance.md](./references/02-performance.md) |
| 3 | Mobile Usability | Mobile Usability (100) | [03-mobile-usability.md](./references/03-mobile-usability.md) |
| 4 | On-Page SEO | Optimized Pages (%) | [04-on-page-seo.md](./references/04-on-page-seo.md) |
| 5 | User Experience | Bounce Rate | [05-user-experience.md](./references/05-user-experience.md) |
| 6 | Conversion Optimization | Conversion Rate (%) | [06-conversion-optimization.md](./references/06-conversion-optimization.md) |
| 7 | Content Quality | Content Score (A+) | [07-content-quality.md](./references/07-content-quality.md) |
| 8 | Security | Security Score (100) | [08-security.md](./references/08-security.md) |
| 9 | Accessibility | Accessibility Score (A) | [09-accessibility.md](./references/09-accessibility.md) |
| 10 | Analytics & Tracking | Tracked Goals (%) | [10-analytics-tracking.md](./references/10-analytics-tracking.md) |

---

## 3. Evidence & Verification Rules

- **No Fabricated Scores:** Every check must be `PASS`, `WARN`, `FAIL`, `NOT_CHECKED`, or `ACCEPTED_RISK` based on **direct observation** (codebase files, HTTP/CLI checks, or live browser / Chrome DevTools inspection).
- **Live vs Static:**
  - If a live URL or local dev server is available, use the browser/DevTools tools to verify runtime rendering, Core Web Vitals, headers, mobile viewport, and accessibility.
  - If only source files are available, mark runtime-only checks (e.g., live SSL cert, server response time, GA dashboard accuracy) as `NOT_CHECKED` and report **Coverage**.
- **Score, History & RSI Sprint Automation:**
  - Run [static_audit.py](./scripts/static_audit.py) on local codebases to pre-populate static findings.
  - Compute `/100` and prioritized issues via [audit_score.py](./scripts/audit_score.py).
  - Render the report, targeted fixes, and Sprint-grouped `TASK-WEB-XX` backlog via [report_builder.py](./scripts/report_builder.py) (pass `--history <path> --record` using [audit_history.py](./scripts/audit_history.py) to track delta and avoid re-auditing resolved/accepted items; use `--rollover` if `docs/TASKS.md` nears 250 lines).
  - **AHC-1 Backlog Handoff (`docs/handoffs/`):** When `evals/handoff_bus.py` exists, write the `TASK-WEB-XX` backlog inside the workspace (`--tasks-out <workspace-relative-path>`) and emit an immutable manifest with `python evals/handoff_bus.py emit --file <draft.json>`: `type: "backlog"`, `from: {"kind": "skill", "id": "modern-web-audit-gate"}`, `to: {"kind": "agent", "id": "lead"}`, `domain: "web_audit"`, `outcome: "BACKLOG_READY"`, `gate: "BLOCK"` if any P0 issue else `"WARN"` if any P1/P2 issue else `"ALLOW"`, `actions`: the generated `TASK-WEB-XX` items, `artifacts`: the backlog file. Omit `task_id` unless the backlog task already exists in `docs/TASKS.md`; fall back to delivering the text backlog when the bus is unavailable.

---

## 4. Audit Action Plan Loop

Always conclude the audit with the 4-step action plan from [scoring-and-action-plan.md](./references/scoring-and-action-plan.md):
1. **Prioritize** - Critical & high-impact, easy-to-fix issues first.
2. **Fix & Optimize** - Concrete code/config changes.
3. **Test & Monitor** - Verification steps and Key Metrics to track.
4. **Re-Audit Regularly** - Recommend a 1-3 month cadence.

---

## RSI Integration (Lightweight, Optional)

- **Profile:** Machine-readable contract in [rsi-profile.json](./resources/rsi-profile.json) (`domain: web_audit`, `task_prefix: TASK-WEB`, `record_prefix: WEB`, `capabilities`).
- **Backlog (`--tasks-out`):** Writes the standalone `TASK-WEB-XX` backlog; never edit `docs/TASKS.md` directly. Merge after `python evals/rsi_orchestrator.py --rollover`.
- **Handoff sidecar (`--handoff-out`):** Writes an emit-ready AHC-1 draft (`handoff`, `task_ids`, `artifacts` with `sha256`) plus `learning_candidates` and `journal_events`; pass `handoff` to `python evals/handoff_bus.py emit --file <draft.json>`.
- **Journal drafts (`--journal-out`):** Writes JSONL drafts for `python evals/memory_journal.py append --file <drafts.jsonl>` (append-only; generated views are never hand-edited).
- **Fallback:** When the host protocol is absent, deliver the Markdown report and text backlog only.
