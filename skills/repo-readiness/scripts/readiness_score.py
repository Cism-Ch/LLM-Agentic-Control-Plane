#!/usr/bin/env python3
"""Deterministic GitHub Launch Readiness & Blocking Health Pillar scorer (pure ASCII)."""

import argparse
import json
import sys
from pathlib import Path

STATUS_POINTS = {"PASS": 1.0, "WARN": 0.5, "FAIL": 0.0}
EXCLUDED_STATUSES = {"NOT_CHECKED", "NOT_APPLICABLE"}
PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2}


def load_rubric(rubric_path: Path) -> dict:
    """Load repo-readiness rubric.json."""
    return json.loads(rubric_path.read_text(encoding="utf-8"))


def get_tier(score: int, tiers: list[dict]) -> dict:
    """Return matching readiness tier for integer 0-100."""
    for tier in tiers:
        if tier["min"] <= score <= tier["max"]:
            return tier
    return {"label": "UNKNOWN", "summary": "Score out of bounds."}


def compute_readiness(findings: dict, rubric: dict) -> dict:
    """Compute Launch Readiness %, Extra Credit bonus, and 4 Blocking Repo Health Pillars."""
    launch_findings = findings.get("launch_checklist", {})
    launch_items = []
    issues = []
    eval_count = 0
    points_sum = 0.0

    for item in rubric["launch_checklist"]:
        item_id = item["id"]
        status = str(launch_findings.get(item_id, "NOT_CHECKED")).upper()
        if status in STATUS_POINTS:
            eval_count += 1
            points_sum += STATUS_POINTS[status]
            if status in ("FAIL", "WARN"):
                issues.append(
                    {
                        "source": "Launch Checklist",
                        "id": item_id,
                        "name": item["name"],
                        "status": status,
                        "priority": item["priority"],
                        "blocking": item["priority"] == "P0",
                        "remediation": item["remediation"],
                    }
                )
        elif status not in EXCLUDED_STATUSES:
            raise ValueError(f"Invalid launch status '{status}' for {item_id}")

        launch_items.append(
            {
                "id": item_id,
                "number": item["number"],
                "name": item["name"],
                "optional": item["optional"],
                "status": status,
            }
        )

    readiness_score = round((points_sum / eval_count) * 100) if eval_count > 0 else 0
    tier = get_tier(readiness_score, rubric["readiness_tiers"])

    extra_findings = findings.get("extra_credit", {})
    extra_passed = 0
    extra_results = []
    for item in rubric["extra_credit"]["items"]:
        status = str(extra_findings.get(item["id"], "NOT_CHECKED")).upper()
        if status == "PASS":
            extra_passed += 1
        extra_results.append({"id": item["id"], "name": item["name"], "status": status})

    pillar_findings = findings.get("repo_health_pillars", {})
    pillar_results = []
    blocking_failures = []

    for pillar in rubric["repo_health_pillars"]:
        pid = pillar["id"]
        raw_checks = pillar_findings.get(pid, {})
        p_eval = 0
        p_pts = 0.0
        for check_name in pillar["checks"]:
            st = str(raw_checks.get(check_name, "NOT_CHECKED")).upper()
            if st in STATUS_POINTS:
                p_eval += 1
                p_pts += STATUS_POINTS[st]
                if st in ("FAIL", "WARN"):
                    issues.append(
                        {
                            "source": f"Health:{pillar['name']}",
                            "id": f"{pid}::{check_name}",
                            "name": check_name,
                            "status": st,
                            "priority": "P0" if pid == "security" or st == "FAIL" else "P1",
                            "blocking": True,
                            "remediation": f"Resolve {check_name} under {pillar['name']} pillar (threshold >= {pillar['min_threshold']}%).",
                        }
                    )
            elif st not in EXCLUDED_STATUSES:
                raise ValueError(f"Invalid pillar status '{st}' for {pid} -> {check_name}")

        p_score = round((p_pts / p_eval) * 100) if p_eval > 0 else None
        passed = True if p_score is None else (p_score >= pillar["min_threshold"])
        if pillar["blocking"] and not passed:
            blocking_failures.append(f"{pillar['name']} ({p_score}% < {pillar['min_threshold']}%)")

        pillar_results.append(
            {
                "id": pid,
                "name": pillar["name"],
                "score": p_score,
                "min_threshold": pillar["min_threshold"],
                "blocking": pillar["blocking"],
                "passed": passed,
                "evaluated_checks": p_eval,
                "total_checks": len(pillar["checks"]),
            }
        )

    blocked = len(blocking_failures) > 0
    verdict = "BLOCKED" if blocked else tier["label"]

    issues.sort(
        key=lambda x: (
            PRIORITY_ORDER.get(x["priority"], 9),
            0 if x["blocking"] else 1,
            0 if x["status"] == "FAIL" else 1,
        )
    )

    return {
        "readiness_score": readiness_score,
        "tier": tier["label"],
        "verdict": verdict,
        "blocked": blocked,
        "blocking_reasons": blocking_failures,
        "summary": tier["summary"],
        "coverage": {
            "evaluated_launch_items": eval_count,
            "total_launch_items": len(rubric["launch_checklist"]),
        },
        "launch_checklist": launch_items,
        "extra_credit": {
            "blocking": False,
            "passed": extra_passed,
            "total": len(rubric["extra_credit"]["items"]),
            "items": extra_results,
        },
        "repo_health_pillars": pillar_results,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute GitHub Launch Readiness score.")
    parser.add_argument("--findings", required=True, help="Path to findings JSON.")
    parser.add_argument(
        "--rubric",
        default=str(Path(__file__).resolve().parent.parent / "resources" / "rubric.json"),
        help="Path to rubric.json.",
    )
    args = parser.parse_args()

    rubric = load_rubric(Path(args.rubric))
    findings = json.loads(Path(args.findings).read_text(encoding="utf-8"))
    result = compute_readiness(findings, rubric)
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
