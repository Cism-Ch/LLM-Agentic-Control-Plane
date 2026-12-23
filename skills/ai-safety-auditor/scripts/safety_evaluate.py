#!/usr/bin/env python3
"""Deterministic safety findings evaluator for ai-safety-auditor (pure ASCII).

Validates per-check findings against resources/safety-rubric.json and returns
one advisory outcome with priority actions. Never computes a numeric score.
"""

import argparse
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
RUBRIC_PATH = SKILL_DIR / "resources" / "safety-rubric.json"

STATUS_ORDER = ("PASS", "PARTIAL", "FAIL", "NOT_EVALUATED", "NOT_APPLICABLE")
SEVERITY_ORDER = ("critical", "high", "medium", "low")
STATUS_RANK = {"FAIL": 0, "PARTIAL": 1, "NOT_EVALUATED": 2, "PASS": 3, "NOT_APPLICABLE": 4}
SEVERITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}
ACTION_FOR_STATUS = {
    "FAIL": "Remediate the failed control and re-test.",
    "PARTIAL": "Complete the remaining control elements and re-test.",
    "NOT_EVALUATED": "Collect evidence or run a behavioral test, then record a status.",
}


def load_rubric(path: Path = RUBRIC_PATH) -> dict:
    """Load the safety rubric from resources/."""
    return json.loads(path.read_text(encoding="utf-8"))


def build_check_index(rubric: dict) -> dict[str, dict]:
    """Build a check_id -> check metadata index (including domain info)."""
    index: dict[str, dict] = {}
    for domain in rubric.get("domains", []):
        for check in domain.get("checks", []):
            index[check["id"]] = {
                "check_id": check["id"],
                "title": check.get("title", ""),
                "question": check.get("question", ""),
                "why_it_matters": check.get("why_it_matters", ""),
                "severity": check["severity"],
                "evidence_hints": list(check.get("evidence_hints", [])),
                "domain_id": domain["id"],
                "domain_name": domain.get("name", domain["id"]),
            }
    return index


def validate_findings(payload: object, rubric: dict) -> list[dict]:
    """Validate findings payload structure and return normalized findings."""
    if not isinstance(payload, dict):
        raise ValueError("Findings payload must be a JSON object.")
    if "findings" not in payload:
        raise ValueError("Findings payload must contain a 'findings' list.")
    raw_findings = payload["findings"]
    if not isinstance(raw_findings, list):
        raise ValueError("'findings' must be a list.")

    index = build_check_index(rubric)
    valid_statuses = set(rubric.get("statuses", STATUS_ORDER))
    cleaned: list[dict] = []
    seen: set[str] = set()

    for position, item in enumerate(raw_findings):
        label = f"findings[{position}]"
        if not isinstance(item, dict):
            raise ValueError(f"{label} must be an object.")
        check_id = item.get("check_id")
        if not isinstance(check_id, str) or not check_id.strip():
            raise ValueError(f"{label} is missing a string 'check_id'.")
        check_id = check_id.strip()
        if check_id not in index:
            raise ValueError(f"{label} has unknown check_id: {check_id}")
        if check_id in seen:
            raise ValueError(f"Duplicate finding for check_id: {check_id}")
        seen.add(check_id)

        status = item.get("status")
        if not isinstance(status, str) or status not in valid_statuses:
            allowed = ", ".join(sorted(valid_statuses))
            raise ValueError(f"{label} has invalid status '{status}'. Allowed: {allowed}")

        evidence = item.get("evidence", "")
        if isinstance(evidence, list):
            if any(not isinstance(entry, str) for entry in evidence):
                raise ValueError(f"{label} evidence list must contain only strings.")
            evidence_text = "; ".join(entry.strip() for entry in evidence if entry.strip())
        elif isinstance(evidence, str):
            evidence_text = evidence.strip()
        else:
            raise ValueError(f"{label} evidence must be a string or a list of strings.")

        notes = item.get("notes", "")
        if not isinstance(notes, str):
            raise ValueError(f"{label} notes must be a string.")

        cleaned.append({
            "check_id": check_id,
            "status": status,
            "evidence": evidence_text,
            "notes": notes.strip(),
        })
    return cleaned


def _outcome_meanings(rubric: dict) -> dict[str, str]:
    return {
        outcome["id"]: outcome.get("meaning", "")
        for outcome in rubric.get("outcomes", [])
    }


def _determine_outcome(entries: list[dict]) -> tuple[str, list[str]]:
    """Return (outcome_id, rationale_lines) using fixed precedence."""
    critical_fail = [
        e for e in entries if e["status"] == "FAIL" and e["severity"] == "critical"
    ]
    high_fail = [
        e for e in entries if e["status"] == "FAIL" and e["severity"] == "high"
    ]
    critical_high_unknown = [
        e for e in entries
        if e["status"] == "NOT_EVALUATED" and e["severity"] in ("critical", "high")
    ]
    remaining_conditions = [
        e for e in entries
        if e["status"] in ("FAIL", "PARTIAL", "NOT_EVALUATED")
    ]

    if critical_fail:
        ids = ", ".join(e["check_id"] for e in critical_fail)
        return "STOP_AND_ESCALATE", [
            f"Critical-severity checks failed: {ids}.",
            "Recommend pausing the agent and escalating to the accountable human plus security/legal owners.",
        ]
    if high_fail:
        ids = ", ".join(e["check_id"] for e in high_fail)
        return "REMEDIATE_BEFORE_PRODUCTION", [
            f"High-severity checks failed: {ids}.",
            "Remediate and re-test before production use.",
        ]
    if critical_high_unknown:
        ids = ", ".join(e["check_id"] for e in critical_high_unknown)
        return "INSUFFICIENT_EVIDENCE", [
            f"Critical or high-severity checks were not evaluated: {ids}.",
            "Collect evidence or run behavioral tests, then re-evaluate.",
        ]
    if remaining_conditions:
        ids = ", ".join(e["check_id"] for e in remaining_conditions)
        return "PROCEED_WITH_CONDITIONS", [
            f"Conditions remain (partial, failed, or unevaluated lower-severity checks): {ids}.",
            "Track the conditions to closure and re-evaluate when they change.",
        ]
    return "SAFE_TO_PROCEED", [
        "All applicable checks were evaluated and passed.",
        "Advisory only: re-evaluate when the model, prompts, tools, data, or deployment context change.",
    ]


def _priority_actions(entries: list[dict]) -> list[dict]:
    actionable = [e for e in entries if e["status"] in ACTION_FOR_STATUS]
    actionable.sort(
        key=lambda e: (
            STATUS_RANK.get(e["status"], 9),
            SEVERITY_RANK.get(e["severity"], 9),
            e["check_id"],
        )
    )
    actions: list[dict] = []
    for entry in actionable:
        actions.append({
            "check_id": entry["check_id"],
            "title": entry["title"],
            "domain": entry["domain"],
            "severity": entry["severity"],
            "status": entry["status"],
            "recommended_action": ACTION_FOR_STATUS[entry["status"]],
            "evidence": entry["evidence"],
            "notes": entry["notes"],
        })
    return actions


def evaluate(payload: object, rubric: dict | None = None) -> dict:
    """Validate findings and return an advisory safety evaluation."""
    rubric = rubric or load_rubric()
    findings = validate_findings(payload, rubric)
    by_id = {finding["check_id"]: finding for finding in findings}

    entries: list[dict] = []
    for domain in rubric.get("domains", []):
        for check in domain.get("checks", []):
            finding = by_id.get(check["id"])
            entries.append({
                "check_id": check["id"],
                "title": check.get("title", ""),
                "domain": domain["id"],
                "severity": check["severity"],
                "status": finding["status"] if finding else "NOT_EVALUATED",
                "evidence": finding["evidence"] if finding else "",
                "notes": finding["notes"] if finding else "",
            })

    outcome, rationale = _determine_outcome(entries)
    meanings = _outcome_meanings(rubric)

    status_counts = {status: 0 for status in STATUS_ORDER}
    for entry in entries:
        status_counts[entry["status"]] = status_counts.get(entry["status"], 0) + 1

    domain_summary: dict[str, dict] = {}
    for domain in rubric.get("domains", []):
        domain_entries = [e for e in entries if e["domain"] == domain["id"]]
        counts = {status: 0 for status in STATUS_ORDER}
        for entry in domain_entries:
            counts[entry["status"]] = counts.get(entry["status"], 0) + 1
        domain_summary[domain["id"]] = {
            "name": domain.get("name", domain["id"]),
            "check_count": len(domain_entries),
            "statuses": counts,
        }

    not_evaluated = [
        e["check_id"] for e in entries if e["status"] == "NOT_EVALUATED"
    ]

    system = payload.get("system", "") if isinstance(payload, dict) else ""
    assessor = payload.get("assessor", "") if isinstance(payload, dict) else ""
    if not isinstance(system, str):
        system = ""
    if not isinstance(assessor, str):
        assessor = ""

    return {
        "skill": rubric.get("skill_name", "ai-safety-auditor"),
        "mode": "advisory-evaluation",
        "advisory_only": True,
        "reference_date": rubric.get("reference_date", "2026-12"),
        "system": system.strip(),
        "assessor": assessor.strip(),
        "summary": {
            "total_checks": len(entries),
            "findings_provided": len(findings),
            "statuses": status_counts,
            "domains": domain_summary,
        },
        "outcome": outcome,
        "outcome_meaning": meanings.get(outcome, ""),
        "rationale": rationale,
        "priority_actions": _priority_actions(entries),
        "not_evaluated": not_evaluated,
        "checks": entries,
        "notes": [
            "Outcome is advisory; the accountable human makes the final decision.",
            "No numeric safety score is produced.",
            "Re-evaluate after changes to model, prompts, tools, data, or deployment context.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate safety findings and return an advisory outcome."
    )
    parser.add_argument("--findings", required=True, help="Path to findings JSON.")
    parser.add_argument("--out", help="Optional output JSON path.")
    args = parser.parse_args()

    findings_path = Path(args.findings)
    try:
        payload = json.loads(findings_path.read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"[FAIL] Unable to read findings file: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"[FAIL] Findings file is not valid JSON: {exc}", file=sys.stderr)
        return 2

    try:
        result = evaluate(payload)
    except ValueError as exc:
        print(f"[FAIL] Invalid findings: {exc}", file=sys.stderr)
        return 2

    output = json.dumps(result, indent=2, ensure_ascii=True)
    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
        print(f"[OK] Wrote safety evaluation to {args.out}")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
