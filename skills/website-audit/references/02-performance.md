# Area 2: Performance

- **Key Metric:** `PageSpeed Score`
- **Weight:** `10 / 100`

## Checklist (6 Checks)

| # | Check | What to Inspect | `PASS` Criteria | `FAIL` Criteria |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Page Speed** | Initial load time, bundle sizes, render-blocking scripts | Fast initial paint; no blocking `<script>` in `<head>` without `defer`/`async`. | Heavy blocking bundles or slow page load (> 3s). |
| 2 | **Core Web Vitals** | LCP (`<= 2.5s`), INP (`<= 200ms`), CLS (`<= 0.1`) | All 3 CWV within Good thresholds; hero image uses `fetchpriority="high"` / `priority`. | Poor LCP/CLS/INP or layout shifts from unsized media. |
| 3 | **Image Optimization** | `<img>` / `next/image`, formats, sizes in `public/` | Modern formats (WebP/AVIF), responsive `srcset`, explicit `width`/`height`, lazy-load below fold. | Uncompressed multi-MB PNG/JPGs or missing dimensions. |
| 4 | **Minify CSS/JS** | Build output, CSS/JS minification & tree-shaking | Production assets minified, compressed (`gzip`/`br`), dead code removed. | Unminified source CSS/JS served in production. |
| 5 | **Caching** | `Cache-Control`, `ETag`, CDN/static asset headers | Immutable long-lived cache for hashed assets; sensible revalidation for HTML/API. | `no-store` on static assets or missing cache strategy. |
| 6 | **Server Response** | TTFB (`<= 800ms`), DB/API latency, N+1 queries | Low TTFB; no synchronous heavy work or N+1 loops on page render. | TTFB > 1.8s or blocking waterfall requests. |
