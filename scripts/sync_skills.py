#!/usr/bin/env python3
"""Sync modular pack skills, refresh native skills, and distribute skills to target repositories (pure ASCII)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).resolve().parent.parent
PACK_SKILLS_DIR = ROOT_DIR / "skills"
AGENT_SKILLS_DIR = ROOT_DIR / ".agents" / "skills"
REGISTRY_PATH = ROOT_DIR / ".agents" / "telemetry" / "skill_sync_targets.json"
VERSION_PATH = ROOT_DIR / "VERSION"

IGNORE_DIR_NAMES = {".git", "__pycache__", ".pytest_cache"}
IGNORE_FILE_SUFFIXES = (".pyc", ".pyo")
IGNORE_FILE_NAMES = {".DS_Store", "Thumbs.db"}
FORBIDDEN_SYSTEM_DIR_NAMES = {
    "windows", "system32", "program files", "program files (x86)",
    "etc", "bin", "sbin", "usr", "var", ".ssh", ".gnupg", ".aws", ".gemini",
}
REMOTE_SCHEMES = {"https", "ssh", "git", "file"}
NATIVE_SKILL_SUBDIR = Path(".agents") / "skills"
NATIVE_SKILL_NAMES = (
    "ship-integrity-gate",
    "cognitive-persona-arbiter",
    "response-integrity-auditor",
    "cognitive-heartbeat",
)
NATIVE_SKILL_SOURCES = {
    "ship-integrity-gate": "https://github.com/Cism-Ch/ship-integrity-gate.git",
    "cognitive-persona-arbiter": "https://github.com/Cism-Ch/Cognitive-Persona-Arbiter.git",
    "response-integrity-auditor": "https://github.com/Cism-Ch/LLM-Response-integrity-auditor.git",
}


def get_pack_version() -> str:
    if VERSION_PATH.is_file():
        return VERSION_PATH.read_text(encoding="utf-8", errors="ignore").strip() or "0.0.0"
    return "0.0.0"


def _ignore_caches(directory: str, names: list[str]) -> set[str]:
    return {
        name for name in names
        if name in IGNORE_DIR_NAMES or name in IGNORE_FILE_NAMES or name.endswith(IGNORE_FILE_SUFFIXES)
    }


def _contains_symlink(root: Path) -> bool:
    for current, dirs, files in os.walk(root, followlinks=False):
        current_path = Path(current)
        dirs[:] = [d for d in dirs if d not in IGNORE_DIR_NAMES]
        for name in list(dirs) + list(files):
            if (current_path / name).is_symlink():
                return True
    return False


def _file_digest(path: Path) -> str:
    raw = path.read_bytes()
    if b"\x00" not in raw[:1024]:
        raw = raw.replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def _snapshot(root: Path) -> dict[str, str]:
    snapshot: dict[str, str] = {}
    for current, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in IGNORE_DIR_NAMES and not (Path(current) / d).is_symlink())
        for name in sorted(files):
            if name in IGNORE_FILE_NAMES or name.endswith(IGNORE_FILE_SUFFIXES):
                continue
            path = Path(current) / name
            if path.is_symlink():
                continue
            rel = path.relative_to(root).as_posix()
            snapshot[rel] = _file_digest(path)
    return snapshot


def _atomic_copy_skill(src: Path, dest: Path, dry_run: bool = False) -> str:
    """Copies a skill directory atomically; returns created, updated, or unchanged."""
    if src.is_symlink() or not src.is_dir():
        raise ValueError(f"Invalid skill source directory: {src}")
    if not (src / "SKILL.md").is_file():
        raise ValueError(f"Skill source is missing SKILL.md: {src}")
    if _contains_symlink(src):
        raise ValueError(f"Refusing skill source containing symlinks: {src}")
    if dest.is_symlink() or dest.parent.is_symlink() or dest.parent.parent.is_symlink():
        raise ValueError(f"Refusing symlinked destination: {dest}")
    if dest.exists() and not dest.is_dir():
        raise ValueError(f"Destination exists and is not a directory: {dest}")

    if dest.is_dir():
        status = "unchanged" if _snapshot(src) == _snapshot(dest) else "updated"
    else:
        status = "created"
    if dry_run or status == "unchanged":
        return status

    dest.parent.mkdir(parents=True, exist_ok=True)
    temp_dir = dest.parent / f".{dest.name}.tmp-{os.getpid()}"
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    try:
        shutil.copytree(src, temp_dir, ignore=_ignore_caches, copy_function=shutil.copy2)
        if dest.exists():
            shutil.rmtree(dest)
        os.replace(temp_dir, dest)
    finally:
        if temp_dir.exists():
            shutil.rmtree(temp_dir, ignore_errors=True)
    return status


def discover_modular_skills() -> dict[str, Path]:
    """Returns modular skills under skills/<name>/ that contain SKILL.md."""
    if not PACK_SKILLS_DIR.is_dir():
        return {}
    return {
        d.name: d
        for d in sorted(PACK_SKILLS_DIR.iterdir())
        if d.is_dir() and not d.is_symlink() and (d / "SKILL.md").is_file()
    }


def discover_native_skills() -> dict[str, Path]:
    """Returns native RSI skills from the modular pack registry under skills/."""
    modular = discover_modular_skills()
    return {name: modular[name] for name in NATIVE_SKILL_NAMES if name in modular}


def collect_skill_sources(skill_filter: str | None = None) -> dict[str, Path]:
    """Maps every distributable skill to its authoritative skills/<name>/ directory."""
    sources = discover_modular_skills()
    if skill_filter:
        if skill_filter not in sources:
            available = ", ".join(sorted(sources)) or "(none)"
            raise ValueError(f"Unknown skill '{skill_filter}'. Available: {available}")
        sources = {skill_filter: sources[skill_filter]}
    return sources


def supply_chain_gate_script() -> Path:
    """Returns the bundled offline supply-chain gate script path."""
    return PACK_SKILLS_DIR / "mcp-skill-supply-chain-gate" / "scripts" / "supply_chain_gate.py"


def run_supply_chain_gate(skill_sources: dict[str, Path]) -> bool:
    """Runs the offline baseline supply-chain gate on skill sources before syncing."""
    script = supply_chain_gate_script()
    if not script.is_file():
        print(f"[FAIL] Supply-chain gate script not found: {script}")
        return False
    all_ok = True
    for name, src in sorted(skill_sources.items()):
        cmd = [
            sys.executable,
            str(script),
            "--target",
            str(src),
            "--skip-external",
            "--fail-on",
            "high",
            "--format",
            "json",
        ]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
                timeout=120,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            print(f"[FAIL] Supply-chain gate error for {name}: {exc}")
            all_ok = False
            continue
        gate = "UNKNOWN"
        verdict = "UNKNOWN"
        counts: dict = {}
        if proc.stdout.strip():
            try:
                report = json.loads(proc.stdout)
                if isinstance(report, dict):
                    gate = str(report.get("gate", gate))
                    verdict = str(report.get("verdict", verdict))
                    raw_counts = report.get("counts")
                    if isinstance(raw_counts, dict):
                        counts = raw_counts
            except json.JSONDecodeError:
                pass
        if proc.returncode != 0:
            print(
                f"[FAIL] Supply-chain gate blocked {name}: "
                f"verdict={verdict} gate={gate} counts={counts}"
            )
            all_ok = False
        else:
            print(f"[OK] Supply-chain gate: {name} (gate={gate})")
    return all_ok


def sync_pack_mirrors(
    skill_name: str | None = None,
    dry_run: bool = False,
    supply_chain_gate: bool = False,
) -> int:
    """Syncs modular skills from skills/<name>/ to .agents/skills/<name>/."""
    modular = discover_modular_skills()
    if not modular:
        print("[FAIL] skills/ directory not found or contains no modular skill.")
        return 1
    if skill_name:
        if skill_name not in modular:
            print(f"[FAIL] Skill '{skill_name}' not found in skills/.")
            return 1
        targets = [skill_name]
    else:
        targets = sorted(modular)

    if supply_chain_gate:
        selected = {name: modular[name] for name in targets}
        if not run_supply_chain_gate(selected):
            return 1

    if dry_run:
        print("[DRY-RUN] Pack mirror sync preview (no files written).")
    else:
        AGENT_SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    for name in targets:
        try:
            status = _atomic_copy_skill(modular[name], AGENT_SKILLS_DIR / name, dry_run=dry_run)
        except (OSError, ValueError) as exc:
            print(f"[FAIL] {name}: {exc}")
            return 1
        if dry_run:
            print(f"[DRY-RUN] {name}: {status} (skills/{name} -> .agents/skills/{name})")
        else:
            print(f"[OK] Synced {name} -> .agents/skills/{name}")
    print(f"[PASS] Synced {len(targets)} pack skill(s).")
    return 0


def is_remote_location(location: str) -> bool:
    value = location.strip()
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*://", value):
        return True
    return bool(re.match(r"^[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:[^\s]+$", value))


def validate_remote_location(location: str) -> tuple[bool, str]:
    value = location.strip()
    if not value or any(ch.isspace() for ch in value):
        return False, "Remote target URL must be non-empty and contain no whitespace."
    if "://" in value:
        parsed = urlparse(value)
        scheme = parsed.scheme.lower()
        if scheme not in REMOTE_SCHEMES:
            return False, f"Unsupported remote scheme '{parsed.scheme}'. Allowed: {', '.join(sorted(REMOTE_SCHEMES))}."
        if "@" in parsed.netloc:
            return False, "Credentials in remote URLs are not allowed; use git credential helpers or SSH keys."
        if scheme == "file":
            if not parsed.path:
                return False, "file:// target requires a repository path."
        elif not parsed.netloc:
            return False, f"Remote URL is missing a host: {value}"
        return True, ""
    if not re.match(r"^[A-Za-z0-9._-]+@[A-Za-z0-9.-]+:[^\s]+$", value):
        return False, "Invalid SCP-like git target; expected user@host:path."
    return True, ""


def _sanitize_git_text(text: str) -> str:
    return re.sub(r"([A-Za-z][A-Za-z0-9+.-]*://)[^/\s@]+@", r"\1***@", text)


def _git_error(result: subprocess.CompletedProcess) -> str:
    raw = (result.stderr or result.stdout or "").strip()
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    message = " | ".join(lines[-3:]) if lines else f"git exited with code {result.returncode}"
    return _sanitize_git_text(message)[:400]


def _run_git(args: list[str], cwd: Path | None = None, timeout: int = 180) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["GIT_TERMINAL_PROMPT"] = "0"
    return subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=env,
        check=False,
    )


def _clone_source(location: str, dest: Path) -> tuple[bool, str]:
    try:
        result = _run_git(["clone", "--depth", "1", "--quiet", location, str(dest)])
    except FileNotFoundError:
        return False, "git executable not found on PATH."
    except subprocess.TimeoutExpired:
        return False, "git clone timed out."
    if result.returncode != 0:
        return False, _git_error(result)
    return True, ""


def validate_local_target(location: str, init_mode: bool = False) -> tuple[bool, str, Path]:
    raw = Path(location).expanduser()
    if raw.is_symlink():
        return False, f"Refusing symlink target directory: {raw}", raw
    resolved = raw.resolve()
    if resolved == ROOT_DIR.resolve():
        return False, "Cannot sync skills onto the pack repository itself.", resolved
    if resolved.is_relative_to(ROOT_DIR.resolve()):
        return False, f"Refusing target inside the pack repository: {resolved}", resolved
    if resolved.parent == resolved or resolved == Path.home().resolve():
        return False, f"Refusing filesystem root or home directory as sync target: {resolved}", resolved
    for part in resolved.parts:
        if part.lower() in FORBIDDEN_SYSTEM_DIR_NAMES:
            return False, f"Refusing protected system or credential directory segment '{part}' in path: {resolved}", resolved
    if resolved.exists():
        if not resolved.is_dir():
            return False, f"Target path is not a directory: {resolved}", resolved
        return True, "", resolved
    if not init_mode:
        return False, f"Target directory does not exist: {resolved} (use --init-target to create it)", resolved
    return True, "", resolved


def _remote_target_name(location: str) -> str:
    value = location.strip()
    if "://" in value:
        tail = Path(urlparse(value).path.rstrip("/")).name
    else:
        tail = value.split(":")[-1].rstrip("/").split("/")[-1]
    if tail.endswith(".git"):
        tail = tail[:-4]
    return tail or "remote-target"


def _location_key(location: str, kind: str) -> str:
    if kind == "local":
        return os.path.normcase(str(Path(location).resolve()))
    return location.strip().rstrip("/")


def load_registry() -> list[dict]:
    if not REGISTRY_PATH.exists():
        return []
    try:
        data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8", errors="ignore"))
        if isinstance(data, dict) and isinstance(data.get("targets"), list):
            return [t for t in data["targets"] if isinstance(t, dict) and t.get("location")]
    except Exception:
        pass
    return []


def save_registry(targets: list[dict]) -> None:
    REGISTRY_PATH.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY_PATH.write_text(
        json.dumps({"schema_version": "1.0", "targets": targets}, indent=2) + "\n",
        encoding="utf-8",
    )


def register_target(location: str, kind: str, skill_names: list[str]) -> None:
    targets = load_registry()
    now = datetime.now(timezone.utc).isoformat()
    key = _location_key(location, kind)
    entry = {
        "name": Path(location).name if kind == "local" else _remote_target_name(location),
        "location": location.strip().rstrip("/") if kind == "remote" else location,
        "kind": kind,
        "last_synced_at": now,
        "skill_count": len(skill_names),
        "skills": sorted(skill_names),
        "pack_version": get_pack_version(),
    }
    updated = False
    for index, target in enumerate(targets):
        if _location_key(str(target.get("location", "")), str(target.get("kind", "local"))) == key:
            targets[index] = entry
            updated = True
            break
    if not updated:
        targets.append(entry)
    save_registry(targets)


def list_sync_targets(print_report: bool = True) -> list[dict]:
    targets = load_registry()
    if print_report:
        print("=== [LACP SKILL SYNC TARGETS REGISTRY] ===")
        if not targets:
            print("[INFO] No skill sync targets registered yet.")
            print("       python scripts/sync_skills.py --sync-to <TARGET_DIR_OR_GIT_URL>")
        else:
            for target in targets:
                kind = str(target.get("kind", "local"))
                location = str(target.get("location", ""))
                if kind == "remote":
                    state = "REMOTE"
                else:
                    state = "OK" if Path(location).is_dir() else "MISSING_ON_DISK"
                count = target.get("skill_count", len(target.get("skills", [])))
                print(
                    f"  - [{state}] {target.get('name', location)}: {location} "
                    f"({kind}, {count} skill(s), last synced: {target.get('last_synced_at', 'never')})"
                )
        print("-" * 50)
    return targets


def sync_local_target(target_dir: Path, skill_sources: dict[str, Path], dry_run: bool = False) -> tuple[bool, dict[str, int]]:
    counts = {"created": 0, "updated": 0, "unchanged": 0}
    for rel_dir in (Path(".agents"), Path(".agents") / "skills"):
        check = target_dir / rel_dir
        if check.is_symlink():
            print(f"[FAIL] Refusing symlinked target directory: {check}")
            return False, counts
    for name, src in skill_sources.items():
        dest = target_dir / ".agents" / "skills" / name
        try:
            status = _atomic_copy_skill(src, dest, dry_run=dry_run)
        except (OSError, ValueError) as exc:
            print(f"[FAIL] {name}: {exc}")
            return False, counts
        counts[status] += 1
        if dry_run:
            print(f"[DRY-RUN] {name}: {status} (.agents/skills/{name})")
        elif status == "unchanged":
            print(f"[OK] {name}: unchanged (.agents/skills/{name})")
        else:
            print(f"[OK] {name}: {status} (.agents/skills/{name})")
    return True, counts


def sync_remote_target(
    location: str,
    skill_sources: dict[str, Path],
    dry_run: bool = False,
) -> tuple[bool, dict[str, int], str]:
    counts = {"created": 0, "updated": 0, "unchanged": 0}
    with tempfile.TemporaryDirectory(prefix="lacp-skill-sync-") as tmp:
        clone_dir = Path(tmp) / "repo"
        ok, error = _clone_source(location, clone_dir)
        if not ok:
            print(f"[FAIL] Remote clone failed for {location}: {error}")
            return False, counts, ""
        ok, counts = sync_local_target(clone_dir, skill_sources, dry_run=dry_run)
        if not ok:
            return False, counts, ""
        changed = counts["created"] + counts["updated"]
        if changed == 0:
            print(f"[OK] Remote target already up to date: {location}")
            return True, counts, ""
        if dry_run:
            print(f"[DRY-RUN] Remote target would commit and push {changed} skill(s) to {location}")
            return True, counts, ""

        add_result = _run_git(["add", "-A", "--", ".agents/skills"], cwd=clone_dir)
        if add_result.returncode != 0:
            print(f"[FAIL] git add failed: {_git_error(add_result)}")
            return False, counts, ""
        diff_result = _run_git(["diff", "--cached", "--quiet"], cwd=clone_dir)
        if diff_result.returncode == 0:
            print(f"[OK] Remote target already up to date: {location}")
            return True, counts, ""
        message = f"chore(skills): sync {len(skill_sources)} pack skill(s) from L-A-C-P"
        commit_result = _run_git(
            [
                "-c", "user.name=LACP Skill Sync",
                "-c", "user.email=lacp-sync@localhost",
                "commit", "--quiet", "-m", message,
            ],
            cwd=clone_dir,
        )
        if commit_result.returncode != 0:
            print(f"[FAIL] git commit failed: {_git_error(commit_result)}")
            return False, counts, ""
        try:
            head_text = (clone_dir / ".git" / "HEAD").read_text(encoding="utf-8", errors="ignore").strip()
        except OSError:
            head_text = ""
        branch = head_text.split("refs/heads/", 1)[1] if "refs/heads/" in head_text else ""
        if not branch:
            branch_result = _run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=clone_dir)
            branch = branch_result.stdout.strip() if branch_result.returncode == 0 else ""
        if not branch or branch == "HEAD":
            print("[FAIL] Could not determine remote branch to push.")
            return False, counts, ""
        push_result = _run_git(["push", "--quiet", "origin", branch], cwd=clone_dir)
        if push_result.returncode != 0:
            print(f"[FAIL] git push failed for {location}: {_git_error(push_result)}")
            return False, counts, ""
        print(f"[OK] Remote target synced and pushed: {location} (branch {branch}, {changed} skill(s) changed)")
        return True, counts, branch


def sync_to_target(
    location: str,
    skill_filter: str | None = None,
    init_mode: bool = False,
    dry_run: bool = False,
    supply_chain_gate: bool = False,
) -> int:
    try:
        skill_sources = collect_skill_sources(skill_filter)
    except ValueError as exc:
        print(f"[FAIL] {exc}")
        return 1
    if not skill_sources:
        print("[FAIL] No skills found to sync.")
        return 1

    print("=== [LACP SKILL PACK SYNC] ===")
    print(f"Source Pack : {ROOT_DIR} (v{get_pack_version()})")
    print(f"Target      : {location}")
    print(f"Mode        : {'INITIALIZE + SYNC' if init_mode else 'UPDATE / SYNC'}")
    print(f"Skills      : {len(skill_sources)} ({', '.join(sorted(skill_sources))})")
    print("-" * 50)

    if supply_chain_gate and not run_supply_chain_gate(skill_sources):
        return 1

    if is_remote_location(location):
        if init_mode:
            print("[FAIL] Remote targets must already exist; use --sync-to <GIT_URL>.")
            return 1
        valid, reason = validate_remote_location(location)
        if not valid:
            print(f"[FAIL] {reason}")
            return 1
        ok, _, _ = sync_remote_target(location, skill_sources, dry_run=dry_run)
        if ok and not dry_run:
            register_target(location, "remote", sorted(skill_sources))
        return 0 if ok else 1

    valid, reason, target_dir = validate_local_target(location, init_mode=init_mode)
    if not valid:
        print(f"[FAIL] {reason}")
        return 1
    if not target_dir.exists():
        if dry_run:
            print(f"[DRY-RUN] Would create target directory: {target_dir}")
        else:
            target_dir.mkdir(parents=True, exist_ok=True)
            print(f"[Init] Created target project root: {target_dir}")
    ok, counts = sync_local_target(target_dir, skill_sources, dry_run=dry_run)
    if not ok:
        return 1
    print(
        f"[OK] Summary: {counts['created']} created, {counts['updated']} updated, "
        f"{counts['unchanged']} unchanged."
    )
    if not dry_run:
        register_target(str(target_dir), "local", sorted(skill_sources))
    return 0


def sync_all_targets(
    skill_filter: str | None = None,
    dry_run: bool = False,
    supply_chain_gate: bool = False,
) -> int:
    targets = load_registry()
    if not targets:
        print("[INFO] No skill sync targets registered. Run --sync-to <TARGET> first.")
        return 1
    try:
        skill_sources = collect_skill_sources(skill_filter)
    except ValueError as exc:
        print(f"[FAIL] {exc}")
        return 1
    if supply_chain_gate and not run_supply_chain_gate(skill_sources):
        return 1
    all_ok = True
    for index, target in enumerate(targets, start=1):
        location = str(target.get("location", "")).strip()
        kind = str(target.get("kind", "local"))
        name = str(target.get("name", location))
        print(f"\n[{index}/{len(targets)}] Syncing {name} ({kind})")
        if not location:
            print("[FAIL] Registry entry has empty location.")
            all_ok = False
            continue
        if kind == "remote" or is_remote_location(location):
            valid, reason = validate_remote_location(location)
            if not valid:
                print(f"[FAIL] {reason}")
                all_ok = False
                continue
            ok, _, _ = sync_remote_target(location, skill_sources, dry_run=dry_run)
            if ok:
                if not dry_run:
                    register_target(location, "remote", sorted(skill_sources))
            else:
                all_ok = False
        else:
            valid, reason, resolved = validate_local_target(location, init_mode=False)
            if not valid:
                print(f"[FAIL] {reason}")
                all_ok = False
                continue
            ok, _ = sync_local_target(resolved, skill_sources, dry_run=dry_run)
            if ok:
                if not dry_run:
                    register_target(str(resolved), "local", sorted(skill_sources))
            else:
                all_ok = False
    return 0 if all_ok else 1


def parse_native_sources(items: list[str]) -> dict[str, str]:
    sources: dict[str, str] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"Invalid --native-source '{item}'; expected NAME=SOURCE.")
        name, value = item.split("=", 1)
        name = name.strip()
        value = value.strip()
        if not name or not value:
            raise ValueError(f"Invalid --native-source '{item}'; expected NAME=SOURCE.")
        sources[name] = value
    return sources


def _find_skill_dir_in_source(source_root: Path, skill_name: str) -> Path | None:
    if (source_root / "SKILL.md").is_file():
        return source_root
    for relative in (
        NATIVE_SKILL_SUBDIR / skill_name,
        Path("skills") / skill_name,
        Path(skill_name),
    ):
        candidate = source_root / relative
        if (candidate / "SKILL.md").is_file():
            return candidate
    return None


def refresh_native_skills(
    skill_filter: str | None = None,
    native_sources: dict[str, str] | None = None,
    dry_run: bool = False,
    supply_chain_gate: bool = False,
) -> int:
    overrides = native_sources or {}
    native = discover_native_skills()
    if not native:
        print("[FAIL] No native RSI skill found under skills/.")
        return 1
    if skill_filter:
        if skill_filter not in native:
            available = ", ".join(sorted(native))
            print(f"[FAIL] '{skill_filter}' is not a native RSI skill. Native skills: {available}")
            return 1
        targets = [skill_filter]
    else:
        targets = sorted(native)

    print("=== [LACP NATIVE RSI SKILL REFRESH] ===")
    print(f"Pack        : {ROOT_DIR} (v{get_pack_version()})")
    print(f"Mode        : {'DRY-RUN' if dry_run else 'UPDATE / SYNC'}")
    print("-" * 50)

    errors = 0
    skipped = 0
    refreshed = 0
    with tempfile.TemporaryDirectory(prefix="lacp-native-refresh-") as tmp:
        for index, name in enumerate(targets):
            source = overrides.get(name) or NATIVE_SKILL_SOURCES.get(name)
            if not source:
                message = (
                    f"[WARN] Skipped native skill '{name}': no remote native repository configured; "
                    f"pass --native-source {name}=<local-path-or-git-url>."
                )
                print(message)
                skipped += 1
                continue

            if is_remote_location(source):
                valid, reason = validate_remote_location(source)
                if not valid:
                    print(f"[FAIL] {name}: {reason}")
                    errors += 1
                    continue
                source_root = Path(tmp) / f"native-{index}"
                ok, error = _clone_source(source, source_root)
                if not ok:
                    print(f"[FAIL] {name}: clone failed: {error}")
                    errors += 1
                    continue
                display_source = source
            else:
                source_root = Path(source).expanduser().resolve()
                if not source_root.is_dir():
                    print(f"[FAIL] {name}: local source directory not found: {source_root}")
                    errors += 1
                    continue
                display_source = str(source_root)

            skill_dir = _find_skill_dir_in_source(source_root, name)
            if not skill_dir:
                print(
                    f"[FAIL] {name}: no SKILL.md found in {display_source}, its "
                    f".agents/skills/{name}/, skills/{name}/, or {name}/."
                )
                errors += 1
                continue
            profile = skill_dir / "resources" / "rsi-profile.json"
            if not profile.is_file():
                print(f"[FAIL] {name}: native source is missing resources/rsi-profile.json ({display_source}).")
                errors += 1
                continue
            if supply_chain_gate and not run_supply_chain_gate({name: skill_dir}):
                errors += 1
                continue
            pack_dest = PACK_SKILLS_DIR / name
            mirror_dest = AGENT_SKILLS_DIR / name
            try:
                status = _atomic_copy_skill(skill_dir, pack_dest, dry_run=dry_run)
                if not dry_run:
                    _atomic_copy_skill(pack_dest, mirror_dest, dry_run=False)
            except (OSError, ValueError) as exc:
                print(f"[FAIL] {name}: {exc}")
                errors += 1
                continue
            if dry_run:
                print(
                    f"[DRY-RUN] {name}: {status} from {display_source} -> skills/{name} "
                    f"(then mirror .agents/skills/{name})"
                )
            else:
                print(
                    f"[OK] {name}: {status} from {display_source} -> skills/{name} "
                    f"and synced to .agents/skills/{name}"
                )
            refreshed += 1

    if errors:
        print(f"[FAIL] Native refresh finished with {errors} error(s), {refreshed} refreshed, {skipped} skipped.")
        return 1
    if skill_filter and skipped:
        return 1
    print(f"[PASS] Native refresh complete: {refreshed} refreshed, {skipped} skipped.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Sync modular pack skills (including native RSI skills) to .agents/skills/ "
            "and distribute all pack skills to local or remote target repositories."
        )
    )
    action = parser.add_mutually_exclusive_group()
    action.add_argument(
        "--sync-to", metavar="TARGET",
        help="Install/update all pack skills in a local directory or remote git repository",
    )
    action.add_argument(
        "--init-target", metavar="TARGET_DIR",
        help="Create a new local target directory and install all pack skills",
    )
    action.add_argument("--sync-targets", action="store_true", help="List registered skill sync targets")
    action.add_argument("--sync-all", action="store_true", help="Sync skills to all registered targets")
    action.add_argument(
        "--refresh-native", action="store_true",
        help="Refresh native RSI modular skills in skills/<name>/ from their source repositories and sync mirrors",
    )
    parser.add_argument("--skill", help="Limit the operation to one skill by folder name")
    parser.add_argument(
        "--native-source", action="append", default=[], metavar="NAME=SOURCE",
        help="Override native source for --refresh-native (local path or git URL); repeatable",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Preview changes without writing files, committing, or pushing",
    )
    parser.add_argument(
        "--supply-chain-gate",
        action="store_true",
        help="Run the offline baseline supply-chain gate on skill sources before syncing; abort on high/critical findings",
    )
    args = parser.parse_args(argv)

    if args.refresh_native:
        try:
            overrides = parse_native_sources(args.native_source)
        except ValueError as exc:
            print(f"[FAIL] {exc}")
            return 1
        return refresh_native_skills(
            args.skill, overrides, args.dry_run, supply_chain_gate=args.supply_chain_gate
        )
    if args.sync_targets:
        list_sync_targets(print_report=True)
        return 0
    if args.sync_all:
        return sync_all_targets(args.skill, args.dry_run, supply_chain_gate=args.supply_chain_gate)
    if args.sync_to:
        return sync_to_target(
            args.sync_to,
            args.skill,
            init_mode=False,
            dry_run=args.dry_run,
            supply_chain_gate=args.supply_chain_gate,
        )
    if args.init_target:
        return sync_to_target(
            args.init_target,
            args.skill,
            init_mode=True,
            dry_run=args.dry_run,
            supply_chain_gate=args.supply_chain_gate,
        )
    return sync_pack_mirrors(args.skill, args.dry_run, supply_chain_gate=args.supply_chain_gate)


if __name__ == "__main__":
    sys.exit(main())
