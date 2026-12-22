# Launch Checklist (12 Items)

Status values: `PASS` (`1.0`), `WARN` (`0.5`), `FAIL` (`0.0`), `NOT_CHECKED` *(excluded)*, `NOT_APPLICABLE` *(excluded — valid for optional items `02` and `07`)*.

| # | Item | Optional | What to Inspect | `PASS` Criteria | `FAIL` Criteria |
| :-: | :--- | :-: | :--- | :--- | :--- |
| 01 | **README Polished** | No | `README.md` | Clear title, summary, features, and well-structured sections (`>= 20` lines). | Missing or placeholder `README.md`. |
| 02 | **Screenshots Added** | **Yes** | `README.md` image links / `assets/` | Screenshots/GIFs embedded cleanly, or `NOT_APPLICABLE` for CLI/backend. | Broken image links when visual UI exists. |
| 03 | **Installation Guide** | No | `README.md` install/run commands | Copy-pasteable install, config, and run steps. | No install or run instructions. |
| 04 | **Dependencies Manifest** | No | `requirements.txt`, `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod` | Clean manifest listing project dependencies and versions. | Missing manifest or unlisted imports. |
| 05 | **Clean Folder Structure** | No | Top-level directory tree | Logical separation (`src/`, `tests/`, `docs/`, `scripts/`), no stray temp files. | Cluttered root with build/temp dumps. |
| 06 | **License Added** | No | `LICENSE` / `LICENSE.md` | Valid OSI/standard license file at root. | Missing `LICENSE` file. |
| 07 | **Demo Video** | **Yes** | `README.md` video/asciinema link | Working demo link, or `NOT_APPLICABLE` when not needed. | Broken video link. |
| 08 | **Env Variables Hidden** | No | `.gitignore`, `git ls-files`, `.env.example` | `.env` gitignored, 0 tracked secrets/keys, `.env.example` present if env vars used. | Tracked `.env` or hardcoded secret/token. |
| 09 | **Good Commit Messages** | No | `git log -n 10 --oneline` | Meaningful, atomic commits (e.g. `feat:`, `fix:`, `docs:`, `chore:`). | Generic "wip", "fix", "asdf" commit history. |
| 10 | **Deployment Working** | No | Build/test run + live URL (if any) | Build succeeds, tests pass, and live URL (if applicable) returns HTTP 200. | Failing build/tests or broken live URL. |
| 11 | **Tech Stack Documented** | No | `README.md` stack section / badges | Languages, frameworks, and key tools explicitly listed. | Tech stack undocumented. |
| 12 | **Badges Configured** | No | `README.md` top shields/badges | CI/build, license, or version badges present with valid URLs. | No badges or broken badge URLs. |
