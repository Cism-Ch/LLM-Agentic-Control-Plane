#!/usr/bin/env python3
"""Target-keyed audit history & delta tracker for modern-web-audit-gate (pure ASCII)."""

import datetime
import json
from pathlib import Path

MAX_RUNS_PER_TARGET = 20


def normalize_target(target: str) -> str:
    """Normalize URL or filesystem path for consistent history lookup."""
    return target.strip().rstrip("/").lower()


def load_history(history_path: Path) -> dict:
    """Load bounded audit history JSON, or return empty structure."""
    if not history_path.exists():
        return {"schema_version": "1.0.0", "targets": {}}
    return json.loads(history_path.read_text(encoding="utf-8"))


def _flatten_statuses(findings: dict) -> dict[str, str]:
    """Flatten findings.areas into {'area_id::check_name': STATUS}."""
    flat: dict[str, str] = {}
    for area_id, checks in findings.get("areas", {}).items():
        for check_name, status in checks.items():
            flat[f"{area_id}::{check_name}"] = str(status).upper()
    return flat


def compute_delta(
    target: str,
    current_score: int,
    findings: dict,
    history: dict,
) -> dict | None:
    """Compare current audit against the latest recorded run for target."""
    key = normalize_target(target)
    runs = history.get("targets", {}).get(key, [])
    if not runs:
        return None

    prev = runs[-1]
    prev_statuses = prev.get("statuses", {})
    curr_statuses = _flatten_statuses(findings)

    fixed: list[str] = []
    regressed: list[str] = []
    new_issues: list[str] = []
    still_open: list[str] = []
    accepted: list[str] = []

    for check_key, curr in curr_statuses.items():
        old = prev_statuses.get(check_key, "NOT_CHECKED")
        if curr == "ACCEPTED_RISK":
            accepted.append(check_key)
        elif curr == "PASS" and old in ("FAIL", "WARN"):
            fixed.append(check_key)
        elif curr in ("FAIL", "WARN") and old == "PASS":
            regressed.append(check_key)
        elif curr in ("FAIL", "WARN") and old in ("NOT_CHECKED", ""):
            new_issues.append(check_key)
        elif curr in ("FAIL", "WARN") and old in ("FAIL", "WARN"):
            still_open.append(check_key)

    return {
        "previous_date": prev.get("date", "unknown"),
        "previous_score": prev.get("overall_score", 0),
        "score_delta": current_score - int(prev.get("overall_score", 0)),
        "fixed": sorted(fixed),
        "regressed": sorted(regressed),
        "new_issues": sorted(new_issues),
        "still_open": sorted(still_open),
        "accepted_risk": sorted(accepted),
    }


def record_run(
    history_path: Path,
    target: str,
    overall_score: int,
    rating: str,
    findings: dict,
) -> None:
    """Append current audit snapshot for target, capped at MAX_RUNS_PER_TARGET."""
    history = load_history(history_path)
    targets = history.setdefault("targets", {})
    key = normalize_target(target)
    runs = targets.setdefault(key, [])

    runs.append(
        {
            "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "target": target,
            "overall_score": overall_score,
            "rating": rating,
            "statuses": _flatten_statuses(findings),
        }
    )
    if len(runs) > MAX_RUNS_PER_TARGET:
        targets[key] = runs[-MAX_RUNS_PER_TARGET:]

    history_path.parent.mkdir(parents=True, exist_ok=True)
    history_path.write_text(
        json.dumps(history, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
    )
