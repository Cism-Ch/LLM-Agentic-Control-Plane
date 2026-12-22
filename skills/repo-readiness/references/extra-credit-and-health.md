# Extra Credit (Non-Blocking) & Repo Health Pillars (Blocking)

## 1. Extra Credit Checklist (`blocking: false`)

Bonus polish items that improve community adoption and stars, without blocking `READY`:

| # | Item | What to Inspect | `PASS` Criteria |
| :-: | :--- | :--- | :--- |
| 1 | **Add Project Topics** | GitHub repo topics / `package.json` keywords / `pyproject.toml` keywords | Relevant discoverability tags configured. |
| 2 | **Write Contributing Guide** | `CONTRIBUTING.md` | Clear PR workflow, dev setup, and style expectations. |
| 3 | **Add Code of Conduct** | `CODE_OF_CONDUCT.md` | Standard Code of Conduct present at root. |
| 4 | **Enable Issues & Templates** | `.github/ISSUE_TEMPLATE/`, `PULL_REQUEST_TEMPLATE.md` | Issue/PR templates configured. |
| 5 | **Changelog & Security Policy** | `CHANGELOG.md` and/or `SECURITY.md` | Release history and vulnerability reporting path documented. |

---

## 2. Repo Health Pillars (`blocking: true`)

Each pillar is evaluated as a dedicated sub-checklist (`0–100%`). **If any pillar scores below its threshold, the overall repository status becomes `BLOCKED`.**

| Pillar | Threshold | Sub-Checklist (4 Checks Each) |
| :--- | :---: | :--- |
| **Documentation** | `>= 70%` | 1. README Clarity & Structure<br>2. Installation & Usage Steps<br>3. Tech Stack & Badges Present<br>4. License & Core Docs Present |
| **Security** | `100%` | 1. Zero Tracked `.env` or Secret Leaks<br>2. Airtight `.gitignore` (`.env`, keys)<br>3. Clean Prod Dependencies / No Known Critical CVEs<br>4. No Hardcoded Tokens in Source |
| **Maintainability** | `>= 70%` | 1. Clean Modular Folder Structure<br>2. Dependency Manifest Present<br>3. Atomic Conventional Commits<br>4. Lint / Typecheck / CI Configured |
| **Performance** | `>= 70%` | 1. Build Succeeds Cleanly<br>2. Tests Pass Without Regression<br>3. No Oversized Unoptimized Assets (`> 500 KB`)<br>4. No Heavy Build/Cache Artifacts Tracked in Git |
