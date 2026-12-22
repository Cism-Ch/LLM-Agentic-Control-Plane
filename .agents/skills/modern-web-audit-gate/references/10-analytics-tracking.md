# Area 10: Analytics & Tracking

- **Key Metric:** `Tracked Goals (%)`
- **Weight:** `10 / 100`

## Checklist (6 Checks)

| # | Check | What to Inspect | `PASS` Criteria | `FAIL` Criteria |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Google Analytics** | GA4 / Tag Manager / privacy-compliant analytics snippet | Analytics tag installed once, firing pageviews cleanly with consent compliance. | Missing analytics, duplicate firing, or loading before required consent. |
| 2 | **Goal Tracking** | Primary business goals (signup, lead, purchase) configured | Key macro/micro goals defined and mapped to user actions. | Only raw pageviews tracked with zero goal definitions. |
| 3 | **Conversion Events** | Event listeners on CTAs, form submits, checkout steps | Clean, deduplicated conversion events firing on actual success states. | Events firing on button click before validation or not firing at all. |
| 4 | **UTM Parameters** | `utm_source`, `utm_medium`, `utm_campaign` preservation | UTM parameters preserved across redirects/navigation into forms or checkout. | Redirects stripping query strings or broken attribution across steps. |
| 5 | **Heatmaps** | Session/scroll/click heatmap tooling (if applicable) | Heatmap/behavior script configured without blocking main-thread performance. | Heavy unoptimized tracking scripts degrading INP/LCP. |
| 6 | **Data Accuracy** | Bot/internal filtering, cross-domain tracking, PII exclusion | No duplicate tags, no PII leaked in URLs/events, clean event naming. | Double-counted conversions, PII in query params, or broken tag config. |
