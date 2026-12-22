#!/usr/bin/env python3
"""Deterministic local Git & repository scanner for repo-readiness (pure ASCII)."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

MANIFEST_FILES = (
    "requirements.txt", "pyproject.toml", "package.json",
    "Cargo.toml", "go.mod", "Gemfile", "pom.xml",
)
LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING")
INSTALL_RE = re.compile(r"##\s*(?:install|installation|setup|getting started|quick start)", re.IGNORECASE)
STACK_RE = re.compile(r"##\s*(?:tech stack|stack|built with|technologies|architecture)", re.IGNORECASE)
BADGE_RE = re.compile(r"!\[[^\]]*\]\(https?://[^)]*(?:shields\.io|badge|github\.com/[^)]*/actions/workflows)", re.IGNORECASE)
IMG_LINK_RE = re.compile(r"!\[[^\]]*\]\([^)]+\.(?:png|jpg|jpeg|gif|webp)\)", re.IGNORECASE)
VIDEO_RE = re.compile(r"(?:youtube\.com|youtu\.be|vimeo\.com|loom\.com|asciinema\.org|\.mp4|\.webm)", re.IGNORECASE)
CONV_COMMIT_RE = re.compile(r"^(?:feat|fix|docs|chore|refactor|test|ci|build|perf|style)(?:\([^)]+\))?:\s+.+")
SECRET_LINE_RE = re.compile(r"(?:sk-[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[a-zA-Z0-9]{36}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----)")

IGNORE_DIRS = {".git", "node_modules", ".next", "dist", "build", ".venv", "venv", "__pycache__"}
MAX_ASSET_BYTES = 500 * 1024


def _run_git(repo_dir: Path, args: list[str]) -> tuple[int, str]:
    try:
        res = subprocess.run(
            ["git", *args],
            cwd=str(repo_dir),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
        return res.returncode, res.stdout.strip()
    except OSError:
        return 1, ""


def scan_repository(repo_dir: Path, non_visual: bool = False) -> dict:
    """Scan local repository files and Git metadata for launch readiness."""
    readme_path = repo_dir / "README.md"
    readme_text = readme_path.read_text(encoding="utf-8", errors="ignore") if readme_path.exists() else ""
    readme_lines = len(readme_text.splitlines())

    has_readme = readme_path.exists() and readme_lines >= 15
    has_install = bool(INSTALL_RE.search(readme_text))
    has_stack = bool(STACK_RE.search(readme_text))
    has_badges = bool(BADGE_RE.search(readme_text))
    has_screenshots = bool(IMG_LINK_RE.search(readme_text))
    has_video = bool(VIDEO_RE.search(readme_text))

    has_manifest = any((repo_dir / m).exists() for m in MANIFEST_FILES)
    has_license = any((repo_dir / lic).exists() for lic in LICENSE_FILES)

    gitignore_path = repo_dir / ".gitignore"
    gitignore_text = gitignore_path.read_text(encoding="utf-8", errors="ignore") if gitignore_path.exists() else ""
    gitignore_ok = gitignore_path.exists() and ".env" in gitignore_text

    rc_ls, tracked_out = _run_git(repo_dir, ["ls-files"])
    tracked_files = tracked_out.splitlines() if rc_ls == 0 and tracked_out else []
    tracked_env = any(Path(f).name == ".env" or Path(f).name.startswith(".env.local") for f in tracked_files)
    tracked_heavy_artifacts = any(
        any(part in ("node_modules", "__pycache__", ".next", "dist", "build") for part in Path(f).parts)
        for f in tracked_files
    )

    secret_leak_found = False
    for f in tracked_files:
        p = repo_dir / f
        if not p.is_file() or p.stat().st_size > 512_000:
            continue
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".pdf", ".zip"}:
            continue
        if SECRET_LINE_RE.search(p.read_text(encoding="utf-8", errors="ignore")):
            secret_leak_found = True
            break

    rc_log, log_out = _run_git(repo_dir, ["log", "-n", "10", "--pretty=%s"])
    commit_msgs = log_out.splitlines() if rc_log == 0 and log_out else []
    good_commits = bool(commit_msgs) and all(CONV_COMMIT_RE.match(m) for m in commit_msgs)

    has_ci = (repo_dir / ".github" / "workflows").is_dir()
    has_contributing = (repo_dir / "CONTRIBUTING.md").exists()
    has_coc = (repo_dir / "CODE_OF_CONDUCT.md").exists()
    has_templates = (repo_dir / ".github" / "ISSUE_TEMPLATE").is_dir() or (repo_dir / ".github" / "PULL_REQUEST_TEMPLATE.md").exists()
    has_changelog_or_sec = (repo_dir / "CHANGELOG.md").exists() or (repo_dir / "SECURITY.md").exists()

    oversized_assets = []
    for root, dirs, files in os.walk(repo_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in files:
            p = Path(root) / fname
            if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"} and p.stat().st_size > MAX_ASSET_BYTES:
                oversized_assets.append(str(p.relative_to(repo_dir)).replace("\\", "/"))

    screenshots_status = "PASS" if has_screenshots else ("NOT_APPLICABLE" if non_visual else "WARN")
    video_status = "PASS" if has_video else ("NOT_APPLICABLE" if non_visual else "WARN")
    env_status = "PASS" if (gitignore_ok and not tracked_env and not secret_leak_found) else "FAIL"

    return {
        "repository": str(repo_dir),
        "launch_checklist": {
            "01-readme-polished": "PASS" if has_readme else "FAIL",
            "02-screenshots-added": screenshots_status,
            "03-installation-guide": "PASS" if has_install else "FAIL",
            "04-dependencies-manifest": "PASS" if has_manifest else "FAIL",
            "05-clean-folder-structure": "PASS" if not tracked_heavy_artifacts else "FAIL",
            "06-license-added": "PASS" if has_license else "FAIL",
            "07-demo-video": video_status,
            "08-env-variables-hidden": env_status,
            "09-good-commit-messages": "PASS" if good_commits else ("NOT_CHECKED" if not commit_msgs else "WARN"),
            "10-deployment-working": "NOT_CHECKED",
            "11-tech-stack-documented": "PASS" if has_stack else "WARN",
            "12-badges-configured": "PASS" if has_badges else "WARN",
        },
        "extra_credit": {
            "project-topics": "NOT_CHECKED",
            "contributing-guide": "PASS" if has_contributing else "FAIL",
            "code-of-conduct": "PASS" if has_coc else "FAIL",
            "issues-discussions-templates": "PASS" if has_templates else "FAIL",
            "changelog-or-security": "PASS" if has_changelog_or_sec else "FAIL",
        },
        "repo_health_pillars": {
            "documentation": {
                "README Clarity & Structure": "PASS" if has_readme else "FAIL",
                "Installation & Usage Steps": "PASS" if has_install else "FAIL",
                "Tech Stack & Badges Present": "PASS" if (has_stack and has_badges) else "WARN",
                "License & Core Docs Present": "PASS" if has_license else "FAIL",
            },
            "security": {
                "Zero Tracked .env or Secret Leaks": "PASS" if (not tracked_env and not secret_leak_found) else "FAIL",
                "Airtight .gitignore (.env, keys)": "PASS" if gitignore_ok else "FAIL",
                "Clean Prod Dependencies / No Known Critical CVEs": "NOT_CHECKED",
                "No Hardcoded Tokens in Source": "PASS" if not secret_leak_found else "FAIL",
            },
            "maintainability": {
                "Clean Modular Folder Structure": "PASS" if not tracked_heavy_artifacts else "FAIL",
                "Dependency Manifest Present": "PASS" if has_manifest else "FAIL",
                "Atomic Conventional Commits": "PASS" if good_commits else ("NOT_CHECKED" if not commit_msgs else "WARN"),
                "Lint / Typecheck / CI Configured": "PASS" if has_ci else "WARN",
            },
            "performance": {
                "Build Succeeds Cleanly": "NOT_CHECKED",
                "Tests Pass Without Regression": "NOT_CHECKED",
                "No Oversized Unoptimized Assets (> 500 KB)": "FAIL" if oversized_assets else "PASS",
                "No Heavy Build/Cache Artifacts Tracked in Git": "FAIL" if tracked_heavy_artifacts else "PASS",
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan repository for GitHub launch readiness.")
    parser.add_argument("--target", required=True, help="Path to local repository.")
    parser.add_argument("--non-visual", action="store_true", help="Mark Screenshots/Demo Video as NOT_APPLICABLE when missing.")
    parser.add_argument("--out", help="Optional output JSON path.")
    args = parser.parse_args()

    repo_dir = Path(args.target).resolve()
    if not repo_dir.is_dir():
        print(f"[FAIL] Repository directory not found: {repo_dir}", file=sys.stderr)
        return 1

    result = scan_repository(repo_dir, non_visual=args.non_visual)
    payload = json.dumps(result, indent=2, ensure_ascii=True)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
        print(f"[OK] Wrote repo findings to {args.out}")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
