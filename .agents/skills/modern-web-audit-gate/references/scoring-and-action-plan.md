# Scoring Guide & Audit Action Plan

## 1. Check Status Values

Every check inside the 10 core areas must be assigned one of four explicit statuses based on **observed evidence** (codebase read, HTTP/CLI check, or live browser inspection):

| Status | Points | Meaning |
| :--- | :--- | :--- |
| `PASS` | `1.0` | Verified compliant with best practices; no blocking defects found. |
| `WARN` | `0.5` | Partially implemented or minor issues found; optimization recommended. |
| `FAIL` | `0.0` | Missing, broken, or critical defect directly observed. |
| `NOT_CHECKED` | *(excluded)* | Could not be verified in the current environment (e.g., no live URL or no analytics dashboard access). Never guess or award `PASS` without proof. |

---

## 2. Overall Health Score Calculation (`/100`)

- **Area Score (`0–10`)**: `(sum of check points in area / count of evaluated checks in area) * area_weight`
- **Overall Health Score (`0–100`)**: `round(sum of evaluated area scores / sum of evaluated area weights * 100)`
- If any areas are `NOT_CHECKED`, report the **Coverage** alongside the score (e.g., `72 / 100 — GOOD (Coverage: 8/10 areas)`).

### Audit Scoring Guide

| Score Range | Rating | Interpretation |
| :--- | :--- | :--- |
| **90 – 100** | **EXCELLENT** | Your site is healthy. Keep optimizing! |
| **70 – 89** | **GOOD** | Minor issues found. Easy wins ahead. |
| **50 – 69** | **NEEDS IMPROVEMENT** | Several issues need attention. |
| **30 – 49** | **POOR** | Major problems affecting performance. |
| **0 – 29** | **CRITICAL** | Immediate action required. |

---

## 3. Quick Wins to Check First

When running a **Quick Audit** (or triaging a large site), inspect these 5 high-ROI items first:
1. **Improve page speed** (LCP, render-blocking CSS/JS, server response).
2. **Fix broken links & 404s** (internal links, redirects, missing routes).
3. **Optimize images** (modern formats WebP/AVIF, compression, explicit dimensions).
4. **Update titles & meta descriptions** (unique, concise, keyword-aligned).
5. **Check mobile usability** (viewport meta, responsive layout, no horizontal scroll).

---

## 4. 4-Step Audit Action Plan

1. **PRIORITIZE**: Focus on critical issues first (high impact, easy to fix). Rank findings using an Impact × Effort matrix (`P0 Critical` > `P1 High Impact / Low Effort` > `P2 Medium` > `P3 Backlog`).
2. **FIX & OPTIMIZE**: Implement changes following best practices in the corresponding domain reference.
3. **TEST & MONITOR**: Verify fixes in the browser/codebase and track Key Metrics (`Crawl Errors`, `PageSpeed Score`, `Conversion Rate`, etc.).
4. **RE-AUDIT REGULARLY**: Schedule a follow-up audit every **1–3 months** to prevent regressions.

> *Pro Tip: Don't aim for perfection. Focus on progress. Small improvements lead to big results.*
