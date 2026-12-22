#!/usr/bin/env python3
"""Validate all modular skills in skills/ and their .agents/skills/ sync parity (pure ASCII)."""

import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_SKILLS_DIR = ROOT_DIR / "skills"
AGENT_SKILLS_DIR = ROOT_DIR / ".agents" / "skills"


def validate_single_skill(skill_dir: Path) -> list[str]:
    """Validate frontmatter, relative links, pure ASCII scripts, and sync parity."""
    errors: list[str] = []
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"

    if not skill_md.exists():
        return [f"[{name}] Missing SKILL.md"]

    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        errors.append(f"[{name}] SKILL.md missing YAML frontmatter")
    else:
        fm_end = text.find("---", 3)
        if fm_end == -1:
            errors.append(f"[{name}] SKILL.md frontmatter not closed")
        else:
            fm = text[3:fm_end]
            if f"name: {name}" not in fm:
                errors.append(f"[{name}] SKILL.md frontmatter missing 'name: {name}'")
            if "description:" not in fm:
                errors.append(f"[{name}] SKILL.md frontmatter missing 'description:'")

    for match in re.finditer(r"\[[^\]]+\]\((\./[^)]+)\)", text):
        rel = match.group(1)
        if not (skill_dir / rel).resolve().exists():
            errors.append(f"[{name}] Broken relative link in SKILL.md: {rel}")

    for py_file in skill_dir.rglob("*.py"):
        content = py_file.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(content.splitlines(), start=1):
            if any(ord(ch) > 127 for ch in line):
                rel_py = py_file.relative_to(ROOT_DIR)
                errors.append(f"[{name}] Non-ASCII character in {rel_py}:{idx}")
                break

    synced_md = AGENT_SKILLS_DIR / name / "SKILL.md"
    if not synced_md.exists():
        errors.append(f"[{name}] Not synced to .agents/skills/{name}/ (run scripts/sync_skills.py)")
    elif synced_md.read_text(encoding="utf-8") != text:
        errors.append(f"[{name}] Out of sync with .agents/skills/{name}/SKILL.md (run scripts/sync_skills.py)")

    return errors


def main() -> int:
    if not PACK_SKILLS_DIR.exists():
        print("[FAIL] skills/ directory not found.")
        return 1

    skill_dirs = [d for d in sorted(PACK_SKILLS_DIR.iterdir()) if d.is_dir()]
    if not skill_dirs:
        print("[FAIL] No skills found under skills/.")
        return 1

    all_errors: list[str] = []
    for d in skill_dirs:
        all_errors.extend(validate_single_skill(d))

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}")
        return 1

    print(f"[PASS] Pack validated: {len(skill_dirs)} modular skill(s) clean and synced.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
