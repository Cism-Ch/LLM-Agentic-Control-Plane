#!/usr/bin/env python3
"""Optional RSI interop outputs for Ship Integrity Gate (pure ASCII, stdlib only)."""

from __future__ import annotations

import datetime
import hashlib
import json
from pathlib import Path
from typing import Any

SKILL_NAME = "ship-integrity-gate"
SKILL_DOMAIN = "ship_integrity"
TASK_PREFIX = "TASK-SHIP"
RECORD_PREFIX = "SHIP"

CHECK_ORDER = (
    "dependency_cves",
    "secrets",
    "public_assets",
    "db_n_plus_one",
    "ui_lcp_advisory",
    "server_security",
    "db_migrations",
    "env_sync",
    "runtime_hardening",
)

CHECK_LABELS = {
    "dependency_cves": "Dependency CVEs",
    "secrets": "Secret Shield",
    "public_assets": "Public Assets",
    "db_n_plus_one": "DB N+1 Guard",
    "ui_lcp_advisory": "UI LCP Advisory",
    "server_security": "Server Security",
    "db_migrations": "DB Migrations and RLS",
    "env_sync": "Environment Variable Sync",
    "runtime_hardening": "Runtime Hardening",
}

ACTIONABLE_STATUSES = {"FAIL", "WARN"}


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


def collect_artifacts(paths: list[str | None]) -> list[dict[str, str]]:
    """Return AHC-1 artifact entries for existing workspace-relative output paths."""
    artifacts: list[dict[str, str]] = []
    seen: set[str] = set()
    for raw in paths:
        if not raw:
            continue
        path = Path(raw)
        if path.is_absolute() or not path.is_file():
            continue
        norm = path.as_posix()
        if norm in seen:
            continue
        seen.add(norm)
        artifacts.append({"path": norm, "kind": "file", "sha256": _sha256_file(path)})
    return artifacts


def _check_items(name: str, check: dict[str, Any]) -> list[Any]:
    if name == "ui_lcp_advisory":
        pages = list(check.get("pages") or [])
        hints = list(check.get("hints") or [])
        return [{"kind": "page", "file": page} for page in pages] + [
            {"kind": "hint", **hint} for hint in hints if isinstance(hint, dict)
        ]
    return list(check.get("items") or [])


def _check_count(name: str, check: dict[str, Any]) -> int:
    raw = check.get("count")
    if isinstance(raw, int):
        return raw
    return len(_check_items(name, check))


def classify_gate(report: dict[str, Any]) -> tuple[str, str]:
    """Map a gate report to a deterministic (gate, outcome) pair."""
    checks = report.get("checks") or {}
    failed = {
        name
        for name in CHECK_ORDER
        if str((checks.get(name) or {}).get("status", "")).upper() == "FAIL"
    }
    warned = {
        name
        for name in CHECK_ORDER
        if str((checks.get(name) or {}).get("status", "")).upper() == "WARN"
    }

    if failed:
        cve_items = _check_items("dependency_cves", checks.get("dependency_cves") or {})
        critical_cve = any(
            isinstance(item, dict)
            and str(item.get("severity", "")).upper() == "CRITICAL"
            for item in cve_items
        )
        mig_items = _check_items("db_migrations", checks.get("db_migrations") or {})
        destructive_migration = any(
            isinstance(item, dict) and item.get("rule") == "destructive-sql"
            for item in mig_items
        )
        if "secrets" in failed or critical_cve or destructive_migration:
            return "ESCALATE", "ESCALATED"
        return "BLOCK", "FAIL"

    if warned and not report.get("passed", True):
        return "BLOCK", "FAIL"
    if warned:
        return "WARN", "PASS_WITH_WARNINGS"
    return "ALLOW", "PASS"


def group_check_tasks(report: dict[str, Any]) -> list[dict[str, Any]]:
    """Create deterministic TASK-SHIP-XX backlog items for FAIL/WARN checks."""
    checks = report.get("checks") or {}
    grouped: list[dict[str, Any]] = []
    task_num = 1
    for name in CHECK_ORDER:
        check = checks.get(name) or {}
        status = str(check.get("status", "")).upper()
        if status not in ACTIONABLE_STATUSES:
            continue
        count = _check_count(name, check)
        grouped.append(
            {
                "task_id": f"{TASK_PREFIX}-{task_num:02d}",
                "check": name,
                "label": CHECK_LABELS.get(name, name),
                "status": status,
                "count": count,
                "message": str(check.get("message", "")),
                "priority": "HIGH" if status == "FAIL" else "MEDIUM",
                "items": _check_items(name, check),
            }
        )
        task_num += 1
    return grouped


def build_task_actions(tasks: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {
            "id": task["task_id"],
            "description": f"Remediate {task['label']} ({task['count']} item(s), {task['status']})",
            "priority": task["priority"],
        }
        for task in tasks
    ]


def _summarize_item(check_name: str, item: Any) -> str:
    if isinstance(item, str):
        return item[:160]
    if not isinstance(item, dict):
        return str(item)[:160]
    if check_name == "dependency_cves":
        pkg = item.get("package", "package")
        ver = item.get("version", "?")
        vid = item.get("id", "CVE")
        sev = item.get("severity", "")
        fixed = item.get("fixed") or "no fix listed"
        return f"{vid} {pkg}@{ver} [{sev}] -> {fixed}"
    if check_name == "public_assets":
        return f"{item.get('file', '?')} ({item.get('size_kb', '?')} KB)"
    loc = item.get("file") or item.get("page") or "unknown"
    line = item.get("line")
    prefix = f"{loc}:{line}" if line else str(loc)
    rule = item.get("rule") or item.get("type") or ""
    message = item.get("message") or ""
    text = f"{prefix} - {rule}" if rule else prefix
    if message:
        text += f": {message}"
    return text[:220]


def build_rsi_backlog(report: dict[str, Any]) -> str:
    """Render a standalone TASK-SHIP-XX backlog snippet."""
    tasks = group_check_tasks(report)
    if not tasks:
        return "No actionable Ship Integrity Gate findings. Gate is clean.\n"

    lines = [
        "> Merge into docs/TASKS.md after `python evals/rsi_orchestrator.py --rollover`.",
        "> Never edit docs/TASKS.md directly from the skill runtime.",
        "",
    ]
    for task in tasks:
        lines.append(
            f"- [ ] **`{task['task_id']}` - {task['label']} ({task['count']} item(s))**"
        )
        lines.append(f"  - **Priority:** {task['priority']}")
        lines.append(f"  - **Check:** `{task['check']}` ({task['status']}) - {task['message']}")
        lines.append("  - **Acceptance criteria:**")
        items = task["items"]
        if items:
            for item in items[:8]:
                lines.append(f"    - Remediate: {_summarize_item(task['check'], item)}")
            if len(items) > 8:
                lines.append(f"    - ... and {len(items) - 8} more item(s) in the JSON report.")
        else:
            lines.append(f"    - Resolve check `{task['check']}` and re-run the gate.")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_handoff_findings(report: dict[str, Any]) -> list[dict[str, Any]]:
    checks = report.get("checks") or {}
    findings: list[dict[str, Any]] = []
    for name in CHECK_ORDER:
        check = checks.get(name) or {}
        status = str(check.get("status", "")).upper()
        if status not in ACTIONABLE_STATUSES:
            continue
        severity = "high" if status == "FAIL" else "medium"
        if status == "FAIL" and name in ("secrets", "dependency_cves"):
            severity = "critical"
        items = _check_items(name, check)
        check_msg = str(check.get("message", ""))
        if not items:
            findings.append(
                {
                    "ref": name,
                    "severity": severity,
                    "status": status.lower(),
                    "evidence": check_msg[:240],
                    "notes": check_msg[:1000],
                }
            )
            continue
        for item in items:
            ref = name
            if isinstance(item, dict):
                loc = item.get("file") or item.get("page")
                line = item.get("line")
                if loc:
                    ref = f"{loc}:{line}" if line else str(loc)
            evidence = _summarize_item(name, item)
            findings.append(
                {
                    "ref": ref,
                    "severity": severity,
                    "status": status.lower(),
                    "evidence": evidence[:240],
                    "notes": f"{CHECK_LABELS.get(name, name)}: {check_msg}"[:1000],
                }
            )
    return findings


def build_rsi_sidecar(
    report: dict[str, Any],
    target: str,
    artifacts: list[dict[str, str]],
) -> dict[str, Any]:
    """Build the optional RSI sidecar with emit-ready AHC-1 draft and journal drafts."""
    gate, outcome = classify_gate(report)
    tasks = group_check_tasks(report)
    actions = build_task_actions(tasks)
    findings = build_handoff_findings(report)
    checks = report.get("checks") or {}
    failed = [
        name
        for name in CHECK_ORDER
        if str((checks.get(name) or {}).get("status", "")).upper() == "FAIL"
    ]
    warned = [
        name
        for name in CHECK_ORDER
        if str((checks.get(name) or {}).get("status", "")).upper() == "WARN"
    ]
    issue_count = len(failed) + len(warned)
    version = str(report.get("version", "unknown"))
    summary = (
        f"Ship Integrity Gate v{version} for {target}: gate {gate} ({outcome}); "
        f"{len(failed)} failed check(s), {len(warned)} warned check(s); "
        f"{len(tasks)} task(s), {len(findings)} finding(s)."
    )[:500]
    rationale = (
        f"Failed checks: {', '.join(failed) or 'none'}; "
        f"warned checks: {', '.join(warned) or 'none'}; "
        f"strict={bool(report.get('strict'))}."
    )

    learning_candidates: list[dict[str, Any]] = []
    if issue_count:
        learning_candidates.append(
            {
                "kind": "rule_candidate",
                "summary": (
                    f"Ship gate surfaced {issue_count} failing/warned check(s) ({gate})."
                ),
                "rationale": (
                    "Recurring gate findings may justify a preventive rule via "
                    "memory_engine.py --propose."
                ),
                "tags": [SKILL_DOMAIN, "rsi"],
            }
        )

    journal_draft = {
        "type": "FINDING" if issue_count else "TELEMETRY",
        "actor": {"kind": "skill", "id": SKILL_NAME},
        "title": f"Ship Integrity Gate: {gate} ({issue_count} issue(s))"[:200],
        "summary": summary,
        "rationale": rationale,
        "status": "OPEN",
        "tags": [SKILL_DOMAIN, "rsi", "audit"],
        "confidence": "HIGH",
        "source": "ship-integrity-gate/gate_rsi.py",
    }

    handoff = {
        "type": "gate",
        "from": {"kind": "skill", "id": SKILL_NAME},
        "to": {"kind": "agent", "id": "lead"},
        "gate": gate,
        "domain": SKILL_DOMAIN,
        "outcome": outcome,
        "summary": summary,
        "findings": findings,
        "actions": actions,
        "artifacts": artifacts,
        "limitations": [
            (
                f"Gate v{version}; strict={bool(report.get('strict'))}; "
                f"diff_only={bool(report.get('diff_only'))}; staged={bool(report.get('staged'))}."
            ),
            "Static regex/stack checks; verify runtime and dynamic behavior manually.",
            "Secret values are redacted at collection time and omitted from this sidecar.",
        ],
    }

    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "mode": "staged"
        if report.get("staged")
        else ("diff" if report.get("diff_only") else "full"),
        "target": target,
        "generated_at": _utc_now(),
        "outcome": outcome,
        "gate": gate,
        "artifacts": artifacts,
        "task_ids": [action["id"] for action in actions],
        "handoff": handoff,
        "learning_candidates": learning_candidates,
        "journal_events": [journal_draft],
    }


def write_rsi_outputs(
    report: dict[str, Any],
    target: str,
    *,
    tasks_out: str | None = None,
    handoff_out: str | None = None,
    journal_out: str | None = None,
) -> dict[str, Any]:
    """Write optional backlog, sidecar, and JSONL journal drafts."""
    if tasks_out:
        tasks_path = Path(tasks_out)
        tasks_path.parent.mkdir(parents=True, exist_ok=True)
        tasks_path.write_text(build_rsi_backlog(report), encoding="utf-8")
        print(f"[OK] Wrote RSI backlog to {tasks_out}")

    artifacts = collect_artifacts([tasks_out])
    sidecar = build_rsi_sidecar(report, target, artifacts)

    if handoff_out:
        handoff_path = Path(handoff_out)
        handoff_path.parent.mkdir(parents=True, exist_ok=True)
        handoff_path.write_text(
            json.dumps(sidecar, indent=2, ensure_ascii=True) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Wrote RSI handoff sidecar to {handoff_out}")

    if journal_out:
        journal_path = Path(journal_out)
        journal_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            json.dumps(event, ensure_ascii=True) for event in sidecar["journal_events"]
        ]
        journal_path.write_text(
            "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8"
        )
        print(f"[OK] Wrote memory journal drafts to {journal_out}")

    return sidecar
