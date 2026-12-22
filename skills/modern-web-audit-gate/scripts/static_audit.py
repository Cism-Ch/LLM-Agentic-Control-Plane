#!/usr/bin/env python3
"""Static local codebase scanner for modern-web-audit-gate findings JSON (pure ASCII)."""

import argparse
import json
import os
import re
import sys
from pathlib import Path

IGNORE_DIRS = {
    ".git", "node_modules", ".next", "dist", "build", ".venv", "venv",
    "__pycache__", ".turbo", ".cache", "coverage", "out",
}
CODE_EXTS = {".html", ".htm", ".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte"}
IMG_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif"}
MAX_ASSET_BYTES = 500 * 1024

IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
ALT_ATTR_RE = re.compile(r"\balt\s*=", re.IGNORECASE)
VIEWPORT_RE = re.compile(r'<meta[^>]+name=["\']viewport["\']|viewport\s*:', re.IGNORECASE)
TITLE_RE = re.compile(r"<title\b[^>]*>|title\s*:", re.IGNORECASE)
META_DESC_RE = re.compile(r'<meta[^>]+name=["\']description["\']|description\s*:', re.IGNORECASE)
SEC_HEADER_RE = re.compile(
    r"Content-Security-Policy|X-Frame-Options|Strict-Transport-Security|X-Content-Type-Options",
    re.IGNORECASE,
)
GA_RE = re.compile(r"gtag\(|googletagmanager\.com|GoogleAnalytics|@next/third-parties", re.IGNORECASE)


def _iter_files(target_dir: Path, exts: set[str] | None = None):
    for root, dirs, files in os.walk(target_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in files:
            p = Path(root) / fname
            if exts is None or p.suffix.lower() in exts:
                yield p


def scan_website_project(target_dir: Path) -> dict:
    """Scan a local website project directory and emit partial findings JSON."""
    has_robots = any(
        (target_dir / rel).exists()
        for rel in ("public/robots.txt", "robots.txt", "app/robots.ts", "src/app/robots.ts")
    )
    has_sitemap = any(
        (target_dir / rel).exists()
        for rel in ("public/sitemap.xml", "sitemap.xml", "app/sitemap.ts", "src/app/sitemap.ts")
    )

    has_viewport = False
    has_title = False
    has_meta_desc = False
    has_sec_headers = False
    has_analytics = False
    imgs_total = 0
    imgs_missing_alt = 0

    for p in _iter_files(target_dir, CODE_EXTS):
        try:
            text = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if VIEWPORT_RE.search(text):
            has_viewport = True
        if TITLE_RE.search(text):
            has_title = True
        if META_DESC_RE.search(text):
            has_meta_desc = True
        if SEC_HEADER_RE.search(text):
            has_sec_headers = True
        if GA_RE.search(text):
            has_analytics = True
        for tag in IMG_TAG_RE.findall(text):
            imgs_total += 1
            if not ALT_ATTR_RE.search(tag):
                imgs_missing_alt += 1

    for cfg_name in ("next.config.js", "next.config.mjs", "next.config.ts", "vercel.json", "public/_headers", "_headers"):
        cfg = target_dir / cfg_name
        if cfg.exists() and SEC_HEADER_RE.search(cfg.read_text(encoding="utf-8", errors="ignore")):
            has_sec_headers = True

    oversized_images = []
    public_dir = target_dir / "public"
    img_root = public_dir if public_dir.exists() else target_dir
    for p in _iter_files(img_root, IMG_EXTS):
        try:
            size = p.stat().st_size
            if size > MAX_ASSET_BYTES:
                oversized_images.append(str(p.relative_to(target_dir)).replace("\\", "/"))
        except OSError:
            continue

    alt_status = "NOT_CHECKED"
    if imgs_total > 0:
        alt_status = "PASS" if imgs_missing_alt == 0 else "FAIL"

    return {
        "target": str(target_dir),
        "static_signals": {
            "images_scanned": imgs_total,
            "images_missing_alt": imgs_missing_alt,
            "oversized_images": oversized_images,
        },
        "areas": {
            "01-technical-seo": {
                "Robots.txt": "PASS" if has_robots else "FAIL",
                "XML Sitemap": "PASS" if has_sitemap else "FAIL",
            },
            "02-performance": {
                "Image Optimization": "FAIL" if oversized_images else "PASS",
            },
            "03-mobile-usability": {
                "Viewport Settings": "PASS" if has_viewport else "WARN",
            },
            "04-on-page-seo": {
                "Title Tags": "PASS" if has_title else "FAIL",
                "Meta Descriptions": "PASS" if has_meta_desc else "WARN",
                "Image Alt Text": alt_status,
            },
            "08-security": {
                "Security Headers": "PASS" if has_sec_headers else "WARN",
            },
            "09-accessibility": {
                "Alt Text for Images": alt_status,
            },
            "10-analytics-tracking": {
                "Google Analytics": "PASS" if has_analytics else "NOT_CHECKED",
            },
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Static local scanner for modern-web-audit-gate.")
    parser.add_argument("--target", required=True, help="Path to local web project directory.")
    parser.add_argument("--out", help="Optional output JSON file path.")
    args = parser.parse_args()

    target_dir = Path(args.target).resolve()
    if not target_dir.is_dir():
        print(f"[FAIL] Target directory not found: {target_dir}", file=sys.stderr)
        return 1

    result = scan_website_project(target_dir)
    payload = json.dumps(result, indent=2, ensure_ascii=True)
    if args.out:
        Path(args.out).write_text(payload + "\n", encoding="utf-8")
        print(f"[OK] Wrote static findings to {args.out}")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
