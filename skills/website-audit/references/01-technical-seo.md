# Area 1: Technical SEO

- **Key Metric:** `Crawl Errors`
- **Weight:** `10 / 100`

## Checklist (6 Checks)

| # | Check | What to Inspect | `PASS` Criteria | `FAIL` Criteria |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Crawlability & Indexing** | HTML source, SSR/SSG output, `X-Robots-Tag`, JS-only links | Primary content & links render in initial HTML or are crawlable. | Critical pages blocked or empty without JS. |
| 2 | **XML Sitemap** | `/sitemap.xml` or `app/sitemap.ts` | Valid XML/route present, lists canonical indexable URLs, no 4xx/5xx URLs. | Missing sitemap or contains broken/redirected URLs. |
| 3 | **Robots.txt** | `/robots.txt` or `app/robots.ts` | Valid `robots.txt` allowing public routes and referencing `Sitemap:`. | Missing, or accidentally disallows `/` in production. |
| 4 | **Canonical Tags** | `<link rel="canonical">` / Next.js `alternates.canonical` | Self-referencing canonical on indexable pages; consistent host/protocol. | Missing, duplicate, or pointing to wrong/404 URLs. |
| 5 | **Noindex Pages** | `<meta name="robots">` & HTTP `X-Robots-Tag` | `noindex` used intentionally on private/admin/search/staging pages only. | Public landing/money pages accidentally marked `noindex`. |
| 6 | **404 Errors** | Internal `<a href>` / `<Link>` targets & custom `404` page | Zero broken internal links; custom `404` returns HTTP `404` with nav back. | Broken internal links or soft-404 returning HTTP `200`. |
