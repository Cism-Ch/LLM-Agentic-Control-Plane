#!/usr/bin/env python3
"""Deterministic 0-100 Website Audit Health Score calculator (pure ASCII)."""

import argparse
import json
import sys
from pathlib import Path

STATUS_POINTS = {
    "PASS": 1.0,
    "WARN": 0.5,
    "FAIL": 0.0,
}
IGNORED_STATUSES = {"NOT_CHECKED", "ACCEPTED_RISK"}
PRIORITY_ORDER = {"P0": 0, "P1": 1, "P2": 2}


def load_rubric(rubric_path: Path) -> dict:
    """Load the modern-web-audit-gate rubric JSON."""
    return json.loads(rubric_path.read_text(encoding="utf-8"))


def get_rating(score: int, scoring_guide: list[dict]) -> dict:
    """Return the matching rating tier for an integer 0-100 score."""
    for tier in scoring_guide:
        if tier["min"] <= score <= tier["max"]:
            return tier
    return {"label": "UNKNOWN", "summary": "Score out of bounds."}


def compute_audit_score(findings: dict, rubric: dict) -> dict:
    """Compute area scores, coverage, 0-100 health score, and prioritized issues."""
    area_results = []
    issues = []
    evaluated_weight = 0.0
    weighted_score_sum = 0.0
    total_evaluated_checks = 0
    total_checks = 0

    area_findings = findings.get("areas", {})

    for area in rubric["areas"]:
        area_id = area["id"]
        checks = area["checks"]
        check_meta = area.get("check_meta", {})
        weight = float(area["weight"])
        total_checks += len(checks)

        raw_checks = area_findings.get(area_id, {})
        eval_count = 0
        points_sum = 0.0

        for check_name in checks:
            status = str(raw_checks.get(check_name, "NOT_CHECKED")).upper()
            if status in STATUS_POINTS:
                eval_count += 1
                points_sum += STATUS_POINTS[status]
                if status in ("FAIL", "WARN"):
                    meta = check_meta.get(check_name, {})
                    issues.append(
                        {
                            "area_id": area_id,
                            "area_number": area["number"],
                            "area_name": area["name"],
                            "check": check_name,
                            "status": status,
                            "priority": meta.get("priority", "P1"),
                            "remediation": meta.get(
                                "remediation",
                                f"Review and fix {check_name} per references/{area_id}.md.",
                            ),
                        }
                    )
            elif status not in IGNORED_STATUSES:
                raise ValueError(
                    f"Invalid status '{status}' for {area_id} -> {check_name}"
                )

        total_evaluated_checks += eval_count
        if eval_count > 0:
            area_score = round((points_sum / eval_count) * weight, 2)
            evaluated_weight += weight
            weighted_score_sum += area_score
        else:
            area_score = None

        area_results.append(
            {
                "id": area_id,
                "number": area["number"],
                "name": area["name"],
                "key_metric": area["key_metric"],
                "score": area_score,
                "weight": weight,
                "evaluated_checks": eval_count,
                "total_checks": len(checks),
            }
        )

    if evaluated_weight == 0:
        overall_score = 0
    else:
        overall_score = round((weighted_score_sum / evaluated_weight) * 100)

    tier = get_rating(overall_score, rubric["scoring_guide"])
    evaluated_areas = sum(1 for a in area_results if a["score"] is not None)

    issues.sort(
        key=lambda item: (
            PRIORITY_ORDER.get(item["priority"], 9),
            0 if item["status"] == "FAIL" else 1,
            item["area_number"],
        )
    )

    return {
        "overall_score": overall_score,
        "rating": tier["label"],
        "summary": tier["summary"],
        "coverage": {
            "evaluated_areas": evaluated_areas,
            "total_areas": len(rubric["areas"]),
            "evaluated_checks": total_evaluated_checks,
            "total_checks": total_checks,
        },
        "areas": area_results,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Compute Website Audit Health Score.")
    parser.add_argument(
        "--findings",
        required=True,
        help="Path to JSON file mapping area IDs and check names to PASS/WARN/FAIL/NOT_CHECKED.",
    )
    parser.add_argument(
        "--rubric",
        default=str(Path(__file__).resolve().parent.parent / "resources" / "rubric.json"),
        help="Path to rubric.json.",
    )
    args = parser.parse_args()

    rubric = load_rubric(Path(args.rubric))
    findings = json.loads(Path(args.findings).read_text(encoding="utf-8"))
    result = compute_audit_score(findings, rubric)
    print(json.dumps(result, indent=2, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
