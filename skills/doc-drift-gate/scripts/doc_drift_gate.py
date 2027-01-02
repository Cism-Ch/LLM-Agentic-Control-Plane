#!/usr/bin/env python3
"""Deterministic documentary watch gate for AI agent workspaces (pure ASCII).

Checks:
  1. Code-to-doc drift against resources/doc-map.json
  2. Broken local Markdown links
  3. Orphaned docs/specs/*.md files missing from docs/specs/README.md
  4. Documentation line-budget bloat (SKILL.md, docs/TASKS.md, docs/specs/*.md)
"""

import argparse
import datetime
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MAP_PATH = SKILL_DIR / "resources" / "doc-map.json"

SKILL_NAME = "doc-drift-gate"
SKILL_DOMAIN = "doc_drift"
HANDOFF_TARGET = "lead"

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SKIP_LINK_PREFIXES = ("http://", "https://", "mailto:", "tel:", "data:", "#", "file://", "conversation://")
FENCE_RE = re.compile(r"^\s*```")


def _utc_now() -> str:
    return (
        datetime.datetime.now(datetime.timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_doc_map(map_path: Path | None = None) -> dict:
    path = map_path or DEFAULT_MAP_PATH
    return json.loads(path.read_text(encoding="utf-8"))


def _make_finding(rule_id: str, severity: str, path: str, message: str, remediation: str, line: int = 1) -> dict:
    return {
        "rule_id": rule_id,
        "severity": severity,
        "path": path,
        "line": max(1, int(line)),
        "message": message,
        "remediation": remediation,
    }


def _git_changed_files(cwd: Path, base: str | None = None) -> list[str]:
    cmd = ["git", "diff", "--name-only", base] if base else ["git", "diff", "--name-only"]
    try:
        proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False, timeout=20)
        if proc.returncode != 0:
            return []
        return [ln.strip().replace("\\", "/") for ln in proc.stdout.splitlines() if ln.strip()]
    except (OSError, subprocess.SubprocessError):
        return []


def _matches_any(rel_path: str, patterns: list[str]) -> bool:
    norm = rel_path.replace("\\", "/")
    for pat in patterns:
        if fnmatch.fnmatch(norm, pat):
            return True
        if "**/" in pat:
            prefix = pat.split("**/")[0]
            if norm.startswith(prefix) and fnmatch.fnmatch(Path(norm).name, Path(pat).name):
                return True
    return False


def check_drift(
    cwd: Path,
    changed_files: list[str],
    doc_map: dict,
    no_doc_impact: str = "",
) -> list[dict]:
    """Flag mapped source changes when existing expected docs were not updated."""
    if not changed_files or no_doc_impact.strip():
        return []
    changed_set = {f.replace("\\", "/") for f in changed_files}
    findings: list[dict] = []
    for mapping in doc_map.get("drift_mappings", []):
        patterns = list(mapping.get("patterns", []))
        expected_docs = [d.replace("\\", "/") for d in mapping.get("expected_docs", [])]
        matched_src = [f for f in sorted(changed_set) if _matches_any(f, patterns)]
        if not matched_src:
            continue
        present_expected = [d for d in expected_docs if (cwd / d).exists()]
        if not present_expected:
            continue
        if any(d in changed_set for d in present_expected):
            continue
        findings.append(
            _make_finding(
                f"DOC-DRIFT-{mapping.get('id', 'GEN')}",
                "warn",
                matched_src[0],
                (
                    f"Modified {', '.join(matched_src[:3])} without updating "
                    f"{', '.join(present_expected)}."
                ),
                mapping.get("note") or "Review and update the mapped doc or pass --no-doc-impact.",
            )
        )
    return findings


def _collect_md_files(cwd: Path) -> list[Path]:
    files: list[Path] = []
    for top in ("README.md", "AGENTS.md"):
        p = cwd / top
        if p.is_file():
            files.append(p)
    docs_dir = cwd / "docs"
    if docs_dir.is_dir():
        for p in sorted(docs_dir.rglob("*.md")):
            if "archive" in p.parts:
                continue
            files.append(p)
    skills_dir = cwd / "skills"
    if skills_dir.is_dir():
        for p in sorted(skills_dir.glob("*/SKILL.md")):
            if p.is_file():
                files.append(p)
    return files


def check_broken_links(cwd: Path) -> list[dict]:
    """Validate local relative Markdown links across top-level, docs, and SKILL.md files."""
    findings: list[dict] = []
    for md_file in _collect_md_files(cwd):
        rel_md = md_file.relative_to(cwd).as_posix()
        in_fence = False
        try:
            lines = md_file.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue
        for idx, line in enumerate(lines, start=1):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for match in MD_LINK_RE.finditer(line):
                raw_target = match.group(1).strip()
                if not raw_target or raw_target.startswith(SKIP_LINK_PREFIXES):
                    continue
                target = raw_target.split("#", 1)[0].split(" ", 1)[0].strip()
                if not target or target.startswith("<") or "{" in target:
                    continue
                resolved = (md_file.parent / target).resolve()
                if not resolved.exists():
                    findings.append(
                        _make_finding(
                            "DOC-LINK-01",
                            "fail",
                            rel_md,
                            f"Broken local Markdown link: '{raw_target}'",
                            "Update the link target or restore the missing file.",
                            line=idx,
                        )
                    )
    return findings


def check_orphan_specs(cwd: Path, doc_map: dict) -> list[dict]:
    """Ensure every docs/specs/*.md file is referenced in docs/specs/README.md."""
    specs_dir = cwd / doc_map.get("specs_dir", "docs/specs")
    index_path = cwd / doc_map.get("specs_index", "docs/specs/README.md")
    if not specs_dir.is_dir():
        return []
    spec_files = [p for p in sorted(specs_dir.glob("*.md")) if p.name.lower() != "readme.md"]
    if not spec_files:
        return []
    if not index_path.is_file():
        return [
            _make_finding(
                "DOC-ORPHAN-00",
                "warn",
                index_path.relative_to(cwd).as_posix(),
                "docs/specs/ contains spec files but docs/specs/README.md index is missing.",
                "Create a compact routing index in docs/specs/README.md.",
            )
        ]
    index_text = index_path.read_text(encoding="utf-8", errors="ignore")
    findings: list[dict] = []
    for sp in spec_files:
        if sp.name not in index_text:
            findings.append(
                _make_finding(
                    "DOC-ORPHAN-01",
                    "warn",
                    sp.relative_to(cwd).as_posix(),
                    f"Orphaned spec file not listed in {index_path.relative_to(cwd).as_posix()}.",
                    "Add a progressive-disclosure routing row to docs/specs/README.md.",
                )
            )
    return findings


def check_doc_bloat(cwd: Path, doc_map: dict) -> list[dict]:
    """Enforce line budgets so docs remain concise for agent context windows."""
    findings: list[dict] = []
    max_tasks = int(doc_map.get("max_tasks_md_lines", 250))
    max_skill = int(doc_map.get("max_skill_md_lines", 200))
    max_spec = int(doc_map.get("max_spec_lines", 300))

    tasks_path = cwd / "docs" / "TASKS.md"
    if tasks_path.is_file():
        cnt = len(tasks_path.read_text(encoding="utf-8", errors="ignore").splitlines())
        if cnt > max_tasks:
            findings.append(
                _make_finding(
                    "DOC-BLOAT-TASKS",
                    "fail",
                    "docs/TASKS.md",
                    f"docs/TASKS.md exceeds budget ({cnt}/{max_tasks} lines).",
                    "Run `python evals/rsi_orchestrator.py --rollover` to archive completed blocks.",
                )
            )

    skills_dir = cwd / "skills"
    if skills_dir.is_dir():
        for sp in sorted(skills_dir.glob("*/SKILL.md")):
            cnt = len(sp.read_text(encoding="utf-8", errors="ignore").splitlines())
            if cnt > max_skill:
                findings.append(
                    _make_finding(
                        "DOC-BLOAT-SKILL",
                        "fail",
                        sp.relative_to(cwd).as_posix(),
                        f"{sp.relative_to(cwd).as_posix()} exceeds budget ({cnt}/{max_skill} lines).",
                        "Move detailed content into references/ using progressive disclosure.",
                    )
                )

    specs_dir = cwd / doc_map.get("specs_dir", "docs/specs")
    if specs_dir.is_dir():
        for sp in sorted(specs_dir.glob("*.md")):
            cnt = len(sp.read_text(encoding="utf-8", errors="ignore").splitlines())
            if cnt > max_spec:
                findings.append(
                    _make_finding(
                        "DOC-BLOAT-SPEC",
                        "warn",
                        sp.relative_to(cwd).as_posix(),
                        f"{sp.relative_to(cwd).as_posix()} exceeds budget ({cnt}/{max_spec} lines).",
                        "Split or tighten the spec so agents can load it cleanly.",
                    )
                )
    return findings


def evaluate_repo(
    cwd: Path,
    *,
    doc_map: dict | None = None,
    changed_files: list[str] | None = None,
    no_doc_impact: str = "",
) -> dict:
    """Run all documentary watch checks and return a normalized report."""
    mapping = doc_map or _load_doc_map()
    findings: list[dict] = []
    findings.extend(check_drift(cwd, list(changed_files or []), mapping, no_doc_impact=no_doc_impact))
    findings.extend(check_broken_links(cwd))
    findings.extend(check_orphan_specs(cwd, mapping))
    findings.extend(check_doc_bloat(cwd, mapping))

    fail_count = sum(1 for f in findings if f["severity"] == "fail")
    warn_count = sum(1 for f in findings if f["severity"] == "warn")
    if fail_count > 0:
        outcome, gate = "DOC_DRIFT_BLOCKED", "BLOCK"
    elif warn_count > 0:
        outcome, gate = "DOC_DRIFT_WARNINGS", "WARN"
    else:
        outcome, gate = "DOCS_IN_SYNC", "ALLOW"

    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "target": cwd.as_posix(),
        "generated_at": _utc_now(),
        "outcome": outcome,
        "gate": gate,
        "counts": {"fail": fail_count, "warn": warn_count, "total": len(findings)},
        "no_doc_impact": no_doc_impact.strip() or None,
        "findings": findings,
    }


def format_text(report: dict) -> str:
    lines = [
        f"Doc Drift Gate ({report['target']})",
        f"Outcome: {report['outcome']} | Gate: {report['gate']} "
        f"(fail={report['counts']['fail']}, warn={report['counts']['warn']})",
    ]
    if report["no_doc_impact"]:
        lines.append(f"Override: no-doc-impact: {report['no_doc_impact']}")
    if not report["findings"]:
        lines.append("Findings: none")
    else:
        lines.append("Findings:")
        for item in report["findings"]:
            lines.append(
                f"  [{item['severity'].upper()}] {item['rule_id']} "
                f"{item['path']}:{item['line']} - {item['message']}"
            )
    return "\n".join(lines) + "\n"


def build_backlog_md(report: dict) -> str:
    lines = [
        f"# Doc Drift Backlog ({report['target']})",
        "",
        f"Outcome: `{report['outcome']}` | Gate: `{report['gate']}`",
        "",
    ]
    if not report["findings"]:
        lines.append("No documentation remediation tasks required.")
        return "\n".join(lines) + "\n"
    for idx, item in enumerate(report["findings"], start=1):
        lines.append(f"- [ ] `TASK-DOC-{idx:02d}` [{item['severity'].upper()}] {item['rule_id']} - {item['message']}")
        lines.append(f"  - **Target files:** `{item['path']}` (line {item['line']})")
        lines.append(f"  - **Action:** {item['remediation']}")
    return "\n".join(lines) + "\n"


def collect_artifacts(paths: list[str | None]) -> list[dict]:
    artifacts: list[dict] = []
    seen: set[str] = set()
    for raw in paths:
        if not raw:
            continue
        p = Path(raw)
        if p.is_absolute() or not p.is_file():
            continue
        norm = p.as_posix()
        if norm in seen:
            continue
        seen.add(norm)
        artifacts.append({"path": norm, "kind": "file", "sha256": _sha256_file(p)})
    return artifacts


def build_rsi_sidecar(report: dict, artifacts: list[dict]) -> dict:
    actions = [
        {
            "id": f"TASK-DOC-{idx:02d}",
            "title": f"{item['rule_id']}: {item['message'][:100]}",
            "severity": "high" if item["severity"] == "fail" else "medium",
            "status": "OPEN",
        }
        for idx, item in enumerate(report["findings"], start=1)
    ]
    summary = (
        f"Doc drift check on {report['target']}: {report['outcome']} "
        f"(gate={report['gate']}, findings={report['counts']['total']})."
    )
    journal_draft = {
        "type": "TELEMETRY" if report["gate"] == "ALLOW" else "FINDING",
        "actor": {"kind": "skill", "id": SKILL_NAME},
        "title": f"Doc drift check: {report['outcome']}"[:200],
        "summary": summary,
        "rationale": "Deterministic documentary watch preventing code-to-doc divergence.",
        "status": "OPEN",
        "tags": ["doc_drift", "rsi", "docs"],
        "confidence": "HIGH",
        "source": f"{SKILL_NAME}/doc_drift_gate.py",
    }
    handoff = {
        "type": "handoff",
        "from": {"kind": "skill", "id": SKILL_NAME},
        "to": {"kind": "skill", "id": HANDOFF_TARGET},
        "gate": report["gate"],
        "domain": SKILL_DOMAIN,
        "outcome": report["outcome"][:80],
        "summary": summary[:500],
        "actions": actions,
        "findings": [
            {
                "ref": item["rule_id"],
                "severity": "high" if item["severity"] == "fail" else "medium",
                "status": "FAIL",
                "evidence": f"{item['path']}:{item['line']}",
                "notes": item["message"],
            }
            for item in report["findings"]
        ],
        "artifacts": artifacts,
        "limitations": [],
    }
    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "mode": "doc-drift-watch",
        "target": report["target"],
        "generated_at": _utc_now(),
        "outcome": report["outcome"],
        "gate": report["gate"],
        "artifacts": artifacts,
        "task_ids": [a["id"] for a in actions],
        "handoff": handoff,
        "learning_candidates": [],
        "journal_events": [journal_draft],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic documentary watch gate.")
    parser.add_argument("--cwd", default=".", help="Target repository root (default: .).")
    parser.add_argument("--map", help="Custom doc-map.json path.")
    parser.add_argument("--base", help="Git base ref for changed files (e.g. origin/main).")
    parser.add_argument("--diff-only", action="store_true", help="Inspect working tree git diff.")
    parser.add_argument("--files", nargs="*", help="Explicit changed workspace-relative file paths.")
    parser.add_argument("--no-doc-impact", default="", help="Explicit reason when code change has no doc impact.")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as failures.")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    parser.add_argument("--out", help="Optional output file path.")
    parser.add_argument("--tasks-out", help="Optional TASK-DOC-XX Markdown backlog path.")
    parser.add_argument("--handoff-out", help="Optional rsi-handoff.json sidecar path.")
    parser.add_argument("--journal-out", help="Optional memory journal JSONL draft path.")
    args = parser.parse_args()

    cwd = Path(args.cwd).resolve()
    if not cwd.exists():
        print(f"[FAIL] Target directory not found: {args.cwd}", file=sys.stderr)
        return 2

    doc_map = _load_doc_map(Path(args.map)) if args.map else _load_doc_map()
    changed: list[str] = []
    if args.files is not None:
        changed = list(args.files)
    elif args.base:
        changed = _git_changed_files(cwd, base=args.base)
    elif args.diff_only:
        changed = _git_changed_files(cwd)

    report = evaluate_repo(cwd, doc_map=doc_map, changed_files=changed, no_doc_impact=args.no_doc_impact)
    rendered = json.dumps(report, indent=2, ensure_ascii=True) + "\n" if args.format == "json" else format_text(report)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
        print(f"[OK] Wrote doc-drift report to {args.out}")
    else:
        print(rendered, end="")

    if args.tasks_out:
        tp = Path(args.tasks_out)
        tp.parent.mkdir(parents=True, exist_ok=True)
        tp.write_text(build_backlog_md(report), encoding="utf-8")
        print(f"[OK] Wrote doc-drift backlog to {args.tasks_out}")

    sidecar = build_rsi_sidecar(report, collect_artifacts([args.out, args.tasks_out]))
    if args.handoff_out:
        hp = Path(args.handoff_out)
        hp.parent.mkdir(parents=True, exist_ok=True)
        hp.write_text(json.dumps(sidecar, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
        print(f"[OK] Wrote RSI handoff sidecar to {args.handoff_out}")
    if args.journal_out:
        jp = Path(args.journal_out)
        jp.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(ev, ensure_ascii=True) for ev in sidecar["journal_events"]]
        jp.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        print(f"[OK] Wrote memory journal drafts to {args.journal_out}")

    if report["counts"]["fail"] > 0:
        return 1
    if args.strict and report["counts"]["warn"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
