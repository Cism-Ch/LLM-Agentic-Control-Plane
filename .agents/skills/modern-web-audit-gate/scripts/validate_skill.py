#!/usr/bin/env python3
"""Structural validator for the modern-web-audit-gate skill package (pure ASCII)."""

import json
import re
import sys
from pathlib import Path


def validate_skill(skill_dir: Path) -> list[str]:
    """Validate SKILL.md, rubric.json, references, and internal links."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    rubric_path = skill_dir / "resources" / "rubric.json"

    if not skill_md.exists():
        errors.append("Missing SKILL.md")
        return errors

    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        errors.append("SKILL.md missing YAML frontmatter")
    else:
        fm_end = text.find("---", 3)
        if fm_end == -1:
            errors.append("SKILL.md frontmatter not closed")
        else:
            fm = text[3:fm_end]
            if "name: modern-web-audit-gate" not in fm:
                errors.append("SKILL.md frontmatter missing 'name: modern-web-audit-gate'")
            if "description:" not in fm:
                errors.append("SKILL.md frontmatter missing 'description:'")

    # Verify all relative markdown links inside SKILL.md resolve on disk
    for match in re.finditer(r"\[[^\]]+\]\((\./[^)]+)\)", text):
        rel = match.group(1)
        target = (skill_dir / rel).resolve()
        if not target.exists():
            errors.append(f"Broken relative link in SKILL.md: {rel}")

    if not rubric_path.exists():
        errors.append("Missing resources/rubric.json")
        return errors

    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
    areas = rubric.get("areas", [])
    if len(areas) != 10:
        errors.append(f"Expected 10 areas in rubric.json, found {len(areas)}")

    total_checks = 0
    for area in areas:
        area_id = area["id"]
        checks = area.get("checks", [])
        total_checks += len(checks)
        if len(checks) != 6:
            errors.append(f"Area {area_id} has {len(checks)} checks (expected 6)")
        ref_file = skill_dir / "references" / f"{area_id}.md"
        if not ref_file.exists():
            errors.append(f"Missing reference file: references/{area_id}.md")

    if total_checks != 60:
        errors.append(f"Expected 60 total checks, found {total_checks}")

    return errors


def main() -> int:
    skill_dir = Path(__file__).resolve().parent.parent
    errors = validate_skill(skill_dir)
    if errors:
        for err in errors:
            print(f"[FAIL] {err}")
        return 1
    print("[PASS] modern-web-audit-gate skill structure validated (10 areas, 60 checks, links OK)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
