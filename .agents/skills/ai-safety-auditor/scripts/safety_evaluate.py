#!/usr/bin/env python3
"""Deterministic safety findings evaluator for ai-safety-auditor (pure ASCII).

Validates per-check findings against resources/safety-rubric.json and returns
one advisory outcome with priority actions. Never computes a numeric score.
"""

import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
RUBRIC_PATH = SKILL_DIR / "resources" / "safety-rubric.json"

SKILL_NAME = "ai-safety-auditor"
SKILL_DOMAIN = "ai_safety"
GATE_BY_OUTCOME = {
    "SAFE_TO_PROCEED": "ALLOW",
    "PROCEED_WITH_CONDITIONS": "WARN",
    "REMEDIATE_BEFORE_PRODUCTION": "BLOCK",
    "INSUFFICIENT_EVIDENCE": "BLOCK",
    "STOP_AND_ESCALATE": "ESCALATE",
}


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


def collect_artifacts(paths: list[str | None]) -> list[dict]:
    """Return AHC-1 artifact entries for existing workspace-relative output paths."""
    artifacts: list[dict] = []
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


def group_priority_actions(result: dict) -> list[dict]:
    """Group priority actions by safety domain into TASK-SAFETY-XX blocks."""
    actions = result.get("priority_actions", [])
    if not actions:
        return []
    domain_names = {
        domain_id: info.get("name", domain_id)
        for domain_id, info in result.get("summary", {}).get("domains", {}).items()
    }
    grouped: dict[str, list[dict]] = {}
    for action in actions:
        grouped.setdefault(action["domain"], []).append(action)
    tasks: list[dict] = []
    for idx, (domain_id, items) in enumerate(grouped.items(), start=1):
        task_id = f"TASK-SAFETY-{idx:02d}"
        has_high = any(item["severity"] in ("critical", "high") for item in items)
        tasks.append({
            "task_id": task_id,
            "domain_id": domain_id,
            "domain_name": domain_names.get(domain_id, domain_id),
            "priority": "HIGH" if has_high else "MEDIUM",
            "items": items,
        })
    return tasks


def build_rsi_sprint_backlog(result: dict) -> str:
    """Render the TASK-SAFETY-XX backlog for docs/TASKS.md (created separately)."""
    tasks = group_priority_actions(result)
    if not tasks:
        return "No priority actions. All evaluated checks passed or are not applicable.\n"
    lines = [
        "> If `docs/TASKS.md` approaches 250 lines, archive completed `[x]` sprints first with `python evals/rsi_orchestrator.py --rollover`.",
        "",
        "### Sprint Safety-01: Remediate Safety Findings",
        "",
    ]
    for task in tasks:
        task_id = task["task_id"]
        items = task["items"]
        lines.append(
            f"- [ ] **`{task_id}` - Remediate {task['domain_name']} ({len(items)} item(s))**"
        )
        lines.append(f"  - **Priority:** {task['priority']}")
        lines.append("  - **Reference:** `skills/ai-safety-auditor/references/01-safety-domains-and-rubric.md`")
        lines.append("  - **Acceptance criteria:**")
        for idx, item in enumerate(items, start=1):
            lines.append(
                f"    - [ ] `{task_id}.{idx:02d}` [{item['severity']}/{item['status']}] "
                f"**{item['title']}** (`{item['check_id']}`): {item['recommended_action']}"
            )
        lines.append("")
    return "\n".join(lines)


def build_rsi_sidecar(result: dict, artifacts: list[dict]) -> dict:
    """Build the optional RSI handoff sidecar (safety -> governance + journal drafts)."""
    outcome = result["outcome"]
    gate = GATE_BY_OUTCOME.get(outcome, "WARN")
    target = result.get("system") or "unspecified-ai-system"
    tasks = group_priority_actions(result)
    actions = [
        {
            "id": task["task_id"],
            "description": f"Remediate {task['domain_name']} ({len(task['items'])} item(s))",
            "priority": task["priority"],
        }
        for task in tasks
    ]
    rationale = result.get("rationale", [])
    summary = (
        f"Safety evaluation for {target}: {outcome}; "
        f"{len(result.get('priority_actions', []))} priority action(s); {len(actions)} task(s)."
    )
    findings = [
        {
            "ref": item["check_id"],
            "severity": item["severity"],
            "status": item["status"],
            "evidence": item.get("evidence", ""),
            "notes": item.get("notes") or item.get("title", ""),
        }
        for item in result.get("priority_actions", [])
    ]
    learning_candidates = []
    if result.get("priority_actions"):
        learning_candidates.append({
            "kind": "rule_candidate",
            "summary": f"Safety evaluation returned {outcome} with {len(findings)} open finding(s).",
            "rationale": "Recurring safety failures may justify a preventive rule via memory_engine.py --propose.",
            "tags": ["ai_safety", "rsi"],
        })

    journal_draft = {
        "type": "TELEMETRY" if outcome == "SAFE_TO_PROCEED" else "FINDING",
        "actor": {"kind": "skill", "id": SKILL_NAME},
        "title": f"Safety evaluation {target}: {outcome}"[:200],
        "summary": summary,
        "rationale": " ".join(str(line) for line in rationale)[:4000],
        "status": "OPEN",
        "tags": ["ai_safety", "rsi", "safety_audit"],
        "confidence": "MEDIUM",
        "source": "ai-safety-auditor/safety_evaluate.py",
    }

    handoff = {
        "type": "handoff",
        "from": {"kind": "skill", "id": SKILL_NAME},
        "to": {"kind": "skill", "id": "ai-gouvernance-auditor"},
        "gate": gate,
        "domain": SKILL_DOMAIN,
        "outcome": str(outcome)[:80],
        "summary": summary[:500],
        "actions": actions,
        "findings": findings,
        "artifacts": artifacts,
        "limitations": list(result.get("notes", [])),
    }

    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "mode": result.get("mode", "advisory-evaluation"),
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


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate safety findings and return an advisory outcome."
    )
    parser.add_argument("--findings", required=True, help="Path to findings JSON.")
    parser.add_argument("--out", help="Optional output JSON path.")
    parser.add_argument("--tasks-out", help="Optional path to write TASK-SAFETY-XX backlog.")
    parser.add_argument(
        "--handoff-out",
        help="Optional path to write the RSI handoff sidecar JSON (emit-ready AHC-1 draft).",
    )
    parser.add_argument(
        "--journal-out",
        help="Optional path to write memory journal draft events (JSONL).",
    )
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

    if args.tasks_out:
        Path(args.tasks_out).write_text(
            build_rsi_sprint_backlog(result),
            encoding="utf-8",
        )
        print(f"[OK] Wrote safety backlog to {args.tasks_out}")

    sidecar = build_rsi_sidecar(result, collect_artifacts([args.out, args.tasks_out]))
    if args.handoff_out:
        handoff_path = Path(args.handoff_out)
        handoff_path.parent.mkdir(parents=True, exist_ok=True)
        handoff_path.write_text(
            json.dumps(sidecar, indent=2, ensure_ascii=True) + "\n",
            encoding="utf-8",
        )
        print(f"[OK] Wrote RSI handoff sidecar to {args.handoff_out}")
    if args.journal_out:
        journal_path = Path(args.journal_out)
        journal_path.parent.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps(event, ensure_ascii=True) for event in sidecar["journal_events"]]
        journal_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
        print(f"[OK] Wrote memory journal drafts to {args.journal_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
