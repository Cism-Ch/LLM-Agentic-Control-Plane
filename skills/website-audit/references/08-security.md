# Area 8: Security

- **Key Metric:** `Security Score (100)`
- **Weight:** `10 / 100`

## Checklist (6 Checks)

| # | Check | What to Inspect | `PASS` Criteria | `FAIL` Criteria |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **SSL Certificate** | HTTPS TLS certificate validity & chain | Valid, non-expired TLS certificate; zero mixed-content (`http://`) assets. | Expired/invalid cert or mixed-content warnings. |
| 2 | **HTTPS Redirect** | HTTP (`:80`) -> HTTPS (`:443`) redirect & `HSTS` | Automatic 301/308 redirect from HTTP to HTTPS; `Strict-Transport-Security` set. | Site served over plain HTTP without redirect. |
| 3 | **Security Headers** | `CSP`, `X-Frame-Options`/`frame-ancestors`, `X-Content-Type-Options`, `Referrer-Policy` | Core security headers configured in server/middleware/CDN. | Missing clickjacking, MIME-sniffing, or CSP protections. |
| 4 | **Vulnerabilities** | Dependencies (`npm`/`pip`), XSS (`dangerouslySetInnerHTML`), exposed `.env`/secrets | Zero known critical CVEs in prod deps; sanitized inputs; no exposed secrets. | Exposed secrets, unvalidated inputs, or critical prod CVEs. |
| 5 | **Plugins & Themes** | Third-party scripts, CMS plugins, unpinned/abandoned packages | Minimal, updated, reputable dependencies and scripts with SRI where applicable. | Outdated/vulnerable plugins or untrusted third-party scripts. |
| 6 | **Access Control** | Auth guards, admin routes, API/Server Action ownership, RLS | Server-side auth & ownership checks on all protected routes/mutations. | Unauthenticated admin/API endpoints or client-only auth checks. |
