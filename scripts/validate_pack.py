#!/usr/bin/env python3
"""Validate all modular skills in skills/ and their .agents/skills/ sync parity (pure ASCII)."""

import json
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_SKILLS_DIR = ROOT_DIR / "skills"
AGENT_SKILLS_DIR = ROOT_DIR / ".agents" / "skills"

PROFILE_REQUIRED_KEYS = (
    "schema_version", "skill", "domain", "task_prefix", "record_prefix", "capabilities",
)
PROFILE_REQUIRED_CAPABILITIES = ("tasks_out", "handoff_out", "journal_out")
MAX_SKILL_MD_LINES = 200
MIRRORED_RSI_SKILLS = (
    "ship-integrity-gate",
    "cognitive-persona-arbiter",
    "response-integrity-auditor",
    "cognitive-heartbeat",
)


def validate_profile_file(skill_dir: Path) -> list[str]:
    """Validate the resources/rsi-profile.json contract for a skill directory."""
    errors: list[str] = []
    name = skill_dir.name
    profile_path = skill_dir / "resources" / "rsi-profile.json"
    if not profile_path.exists():
        return [f"[{name}] Missing resources/rsi-profile.json"]

    raw = profile_path.read_text(encoding="utf-8")
    try:
        profile = json.loads(raw)
    except json.JSONDecodeError as exc:
        return [f"[{name}] Invalid resources/rsi-profile.json: {exc}"]
    if not isinstance(profile, dict):
        return [f"[{name}] resources/rsi-profile.json must be a JSON object"]

    for key in PROFILE_REQUIRED_KEYS:
        if key not in profile:
            errors.append(f"[{name}] rsi-profile.json missing key: {key}")
    if profile.get("schema_version") != "1.0":
        errors.append(f"[{name}] rsi-profile.json schema_version must be '1.0'")
    if profile.get("skill") != name:
        errors.append(f"[{name}] rsi-profile.json skill must equal folder name '{name}'")
    for key in ("domain", "task_prefix", "record_prefix"):
        value = profile.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"[{name}] rsi-profile.json '{key}' must be a non-empty string")
    caps = profile.get("capabilities")
    if not isinstance(caps, dict):
        errors.append(f"[{name}] rsi-profile.json capabilities must be an object")
    else:
        for cap in PROFILE_REQUIRED_CAPABILITIES:
            if cap not in caps:
                errors.append(f"[{name}] rsi-profile.json capabilities missing '{cap}'")
            elif not isinstance(caps[cap], bool):
                errors.append(f"[{name}] rsi-profile.json capabilities.{cap} must be boolean")
    return errors


def validate_rsi_profile(skill_dir: Path) -> list[str]:
    """Validate resources/rsi-profile.json and its .agents/skills/ sync parity."""
    errors = validate_profile_file(skill_dir)
    name = skill_dir.name
    raw_path = skill_dir / "resources" / "rsi-profile.json"
    if not raw_path.exists():
        return errors
    raw = raw_path.read_text(encoding="utf-8")
    synced_profile = AGENT_SKILLS_DIR / name / "resources" / "rsi-profile.json"
    if not synced_profile.exists():
        errors.append(f"[{name}] rsi-profile.json not synced to .agents/skills/{name}/")
    elif synced_profile.read_text(encoding="utf-8") != raw:
        errors.append(f"[{name}] rsi-profile.json out of sync with .agents/skills/{name}/")

    return errors


def validate_skill_md(skill_dir: Path, check_sync: bool) -> list[str]:
    """Validate SKILL.md frontmatter, line budget, and relative links."""
    errors: list[str] = []
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"

    if not skill_md.exists():
        return [f"[{name}] Missing SKILL.md"]

    text = skill_md.read_text(encoding="utf-8")
    line_count = len(text.splitlines())
    if line_count >= MAX_SKILL_MD_LINES:
        errors.append(
            f"[{name}] SKILL.md exceeds {MAX_SKILL_MD_LINES} lines ({line_count} lines)"
        )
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

    if check_sync:
        synced_md = AGENT_SKILLS_DIR / name / "SKILL.md"
        if not synced_md.exists():
            errors.append(f"[{name}] Not synced to .agents/skills/{name}/ (run scripts/sync_skills.py)")
        elif synced_md.read_text(encoding="utf-8") != text:
            errors.append(f"[{name}] Out of sync with .agents/skills/{name}/SKILL.md (run scripts/sync_skills.py)")
    return errors


def validate_single_skill(skill_dir: Path) -> list[str]:
    """Validate frontmatter, relative links, pure ASCII scripts, and sync parity."""
    errors = validate_skill_md(skill_dir, check_sync=True)
    name = skill_dir.name

    for py_file in skill_dir.rglob("*.py"):
        content = py_file.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(content.splitlines(), start=1):
            if any(ord(ch) > 127 for ch in line):
                rel_py = py_file.relative_to(ROOT_DIR)
                errors.append(f"[{name}] Non-ASCII character in {rel_py}:{idx}")
                break

    errors.extend(validate_rsi_profile(skill_dir))

    return errors


def validate_mirrored_rsi_skill(skill_dir: Path) -> list[str]:
    """Validate a mirrored native RSI skill under .agents/skills/."""
    errors = validate_skill_md(skill_dir, check_sync=False)
    name = skill_dir.name

    for py_file in skill_dir.rglob("*.py"):
        content = py_file.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(content.splitlines(), start=1):
            if any(ord(ch) > 127 for ch in line):
                rel_py = py_file.relative_to(ROOT_DIR)
                errors.append(f"[{name}] Non-ASCII character in {rel_py}:{idx}")
                break

    errors.extend(validate_profile_file(skill_dir))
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

    for name in MIRRORED_RSI_SKILLS:
        mirror_dir = AGENT_SKILLS_DIR / name
        if not mirror_dir.is_dir():
            all_errors.append(f"[{name}] Missing mirrored RSI skill in .agents/skills/{name}/")
            continue
        all_errors.extend(validate_mirrored_rsi_skill(mirror_dir))

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}")
        return 1

    print(
        f"[PASS] Pack validated: {len(skill_dirs)} modular skill(s) and "
        f"{len(MIRRORED_RSI_SKILLS)} RSI mirror(s) clean and synced."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
