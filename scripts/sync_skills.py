#!/usr/bin/env python3
"""Sync modular pack skills from skills/<name>/ to .agents/skills/<name>/ (pure ASCII)."""

import argparse
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_SKILLS_DIR = ROOT_DIR / "skills"
AGENT_SKILLS_DIR = ROOT_DIR / ".agents" / "skills"


def sync_skill(skill_dir: Path) -> None:
    """Copy a modular skill directory into .agents/skills/<name>/."""
    dest = AGENT_SKILLS_DIR / skill_dir.name
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(
        skill_dir,
        dest,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache"),
    )
    print(f"[OK] Synced {skill_dir.name} -> .agents/skills/{skill_dir.name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync modular pack skills to .agents/skills/.")
    parser.add_argument("--skill", help="Sync only a single skill by folder name.")
    args = parser.parse_args()

    if not PACK_SKILLS_DIR.exists():
        print("[FAIL] skills/ directory not found.")
        return 1

    AGENT_SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        d for d in sorted(PACK_SKILLS_DIR.iterdir())
        if d.is_dir() and (d / "SKILL.md").exists()
    ]
    if args.skill:
        targets = [d for d in targets if d.name == args.skill]
        if not targets:
            print(f"[FAIL] Skill '{args.skill}' not found in skills/.")
            return 1

    for target in targets:
        sync_skill(target)

    print(f"[PASS] Synced {len(targets)} pack skill(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
