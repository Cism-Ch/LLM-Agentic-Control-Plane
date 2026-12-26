#!/usr/bin/env python3
"""Deterministic governance observations backlog and RSI handoff builder (pure ASCII).

Validates human-recorded governance observations against resources/governance-controls.json
and produces TASK-GOV-XX backlog items, an optional handoff sidecar, and optional memory
journal draft events. Never scores, ranks, or issues a compliance verdict.
"""

import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = SKILL_DIR / "resources" / "governance-controls.json"

SKILL_NAME = "ai-gouvernance-auditor"
SKILL_DOMAIN = "ai_governance"
DEFAULT_ACTIONS = {
    "ABSENT": "Establish and document the control, assign an owner, then re-audit.",
    "TO_VERIFY": "Collect evidence and record whether the control is present or absent.",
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


def load_catalog(path: Path = CATALOG_PATH) -> dict:
    """Load the governance control catalog from resources/."""
    return json.loads(path.read_text(encoding="utf-8"))


def _evidence_text(value: object, label: str) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return "; ".join(item.strip() for item in value if item.strip())
    raise ValueError(f"{label} evidence must be a string or a list of strings.")


def validate_observations(payload: object, catalog: dict) -> list[dict]:
    """Validate an observations payload and return normalized observation records."""
    if not isinstance(payload, dict):
        raise ValueError("Observations payload must be a JSON object.")
    raw_items = payload.get("observations")
    if not isinstance(raw_items, list):
        raise ValueError("Payload must contain an 'observations' list.")

    valid_domains = {d["id"]: d.get("name", d["id"]) for d in catalog.get("control_domains", [])}
    valid_statuses = set(catalog.get("observation_statuses", []))
    valid_branches = {b.get("id") for b in catalog.get("branches", []) if b.get("id")}

    cleaned: list[dict] = []
    for position, item in enumerate(raw_items):
        label = f"observations[{position}]"
        if not isinstance(item, dict):
            raise ValueError(f"{label} must be an object.")
        domain = item.get("domain")
        if not isinstance(domain, str) or domain.strip() not in valid_domains:
            raise ValueError(f"{label} has unknown domain: {domain}")
        domain = domain.strip()
        status = item.get("status")
        if not isinstance(status, str) or status.strip() not in valid_statuses:
            allowed = ", ".join(sorted(valid_statuses))
            raise ValueError(f"{label} has invalid status '{status}'. Allowed: {allowed}")
        status = status.strip()

        branch = item.get("branch")
        if branch is not None:
            if not isinstance(branch, str) or branch.strip() not in valid_branches:
                raise ValueError(f"{label} has unknown branch: {branch}")
            branch = branch.strip()

        rationale = item.get("rationale", "")
        if not isinstance(rationale, str):
            raise ValueError(f"{label} rationale must be a string.")
        action = item.get("action", "")
        if action is not None and not isinstance(action, str):
            raise ValueError(f"{label} action must be a string.")
        action = (action or "").strip()
        if not action:
            action = DEFAULT_ACTIONS.get(status, "")

        cleaned.append({
            "domain": domain,
            "domain_name": valid_domains[domain],
            "status": status,
            "branch": branch or "",
            "evidence": _evidence_text(item.get("evidence"), label),
            "rationale": rationale.strip(),
            "action": action,
        })
    return cleaned


def build_tasks(observations: list[dict]) -> list[dict]:
    """Group ABSENT observations by domain into TASK-GOV-XX backlog entries."""
    gaps_by_domain: dict[str, list[dict]] = {}
    for obs in observations:
        if obs["status"] == "ABSENT":
            gaps_by_domain.setdefault(obs["domain"], []).append(obs)
    tasks: list[dict] = []
    for idx, (domain_id, items) in enumerate(gaps_by_domain.items(), start=1):
        tasks.append({
            "task_id": f"TASK-GOV-{idx:02d}",
            "domain": domain_id,
            "domain_name": items[0]["domain_name"],
            "items": items,
        })
    return tasks


def build_rsi_sprint_backlog(tasks: list[dict]) -> str:
    """Render TASK-GOV-XX items for docs/TASKS.md (created separately)."""
    if not tasks:
        return "No governance gaps recorded as ABSENT. No backlog items generated.\n"
    lines = [
        "> If `docs/TASKS.md` approaches 250 lines, archive completed `[x]` sprints first with `python evals/rsi_orchestrator.py --rollover`.",
        "",
        "### Sprint Gov-01: Governance Control Gaps (Non-Blocking Advisory)",
        "",
    ]
    for task in tasks:
        task_id = task["task_id"]
        items = task["items"]
        lines.append(
            f"- [ ] **`{task_id}` - Address {task['domain_name']} governance gaps ({len(items)} item(s))**"
        )
        lines.append("  - **Priority:** MEDIUM")
        lines.append("  - **Reference:** `skills/ai-gouvernance-auditor/references/04-controls-checklist.md`")
        lines.append("  - **Acceptance criteria:**")
        for idx, item in enumerate(items, start=1):
            evidence = f" Evidence: {item['evidence']}." if item["evidence"] else ""
            lines.append(
                f"    - [ ] `{task_id}.{idx:02d}` [{item['status']}] "
                f"**{item['domain_name']}**: {item['action']} (Rationale: {item['rationale'] or 'not provided'}.{evidence})"
            )
        lines.append("")
    return "\n".join(lines)


def build_result(payload: dict, observations: list[dict], tasks: list[dict]) -> dict:
    """Build the deterministic summary result for observations."""
    absent = [obs for obs in observations if obs["status"] == "ABSENT"]
    to_verify = [obs for obs in observations if obs["status"] == "TO_VERIFY"]
    gate = "WARN" if absent else "ALLOW"
    outcome = "GAPS_FOUND" if absent else ("REVIEW_NEEDED" if to_verify else "OBSERVATIONS_RECORDED")
    target = str(payload.get("target", "") or "unspecified-ai-system")
    counts: dict[str, int] = {}
    for obs in observations:
        counts[obs["status"]] = counts.get(obs["status"], 0) + 1
    return {
        "skill": SKILL_NAME,
        "mode": "observations-backlog",
        "advisory_only": True,
        "target": target,
        "outcome": outcome,
        "gate": gate,
        "summary": {
            "total_observations": len(observations),
            "absent": len(absent),
            "to_verify": len(to_verify),
            "tasks": len(tasks),
            "status_counts": counts,
        },
        "observations": observations,
        "tasks": tasks,
    }


def build_rsi_sidecar(result: dict, observations: list[dict], tasks: list[dict], artifacts: list[dict]) -> dict:
    """Build the optional RSI handoff sidecar (emit-ready AHC-1 draft + journal drafts)."""
    target = result["target"]
    gate = result["gate"]
    outcome = result["outcome"]
    summary = (
        f"Governance observations for {target}: {result['summary']['total_observations']} recorded, "
        f"{result['summary']['absent']} absent, {result['summary']['to_verify']} to verify; "
        f"{len(tasks)} task(s)."
    )
    actions = [
        {
            "id": task["task_id"],
            "description": f"Address {task['domain_name']} governance gaps ({len(task['items'])} item(s))",
            "priority": "MEDIUM",
        }
        for task in tasks
    ]
    findings = []
    for obs in observations:
        if obs["status"] not in ("ABSENT", "TO_VERIFY"):
            continue
        findings.append({
            "ref": f"{obs['domain']}:{obs['status']}",
            "severity": "high" if obs["status"] == "ABSENT" else "medium",
            "status": obs["status"],
            "evidence": obs["evidence"] or "not provided",
            "notes": (obs["rationale"] or obs["action"])[:300],
        })
    learning_candidates = []
    if result["summary"]["absent"] or result["summary"]["to_verify"]:
        learning_candidates.append({
            "kind": "rule_candidate",
            "summary": (
                f"Governance audit recorded {result['summary']['absent']} absent and "
                f"{result['summary']['to_verify']} unverified control domain(s)."
            ),
            "rationale": "Recurring governance gaps may justify a preventive rule via memory_engine.py --propose.",
            "tags": ["ai_governance", "rsi"],
        })

    journal_draft = {
        "type": "TELEMETRY" if outcome == "OBSERVATIONS_RECORDED" else "FINDING",
        "actor": {"kind": "skill", "id": SKILL_NAME},
        "title": f"Governance audit {target}: {outcome}"[:200],
        "summary": summary,
        "rationale": (
            "Observations are advisory only and never constitute a compliance verdict; "
            "each ABSENT or TO_VERIFY item needs owner confirmation and evidence."
        ),
        "status": "OPEN",
        "tags": ["ai_governance", "rsi", "governance_audit"],
        "confidence": "MEDIUM",
        "source": "ai-gouvernance-auditor/governance_backlog.py",
    }

    handoff = {
        "type": "backlog",
        "from": {"kind": "skill", "id": SKILL_NAME},
        "to": {"kind": "agent", "id": "lead"},
        "gate": gate,
        "domain": SKILL_DOMAIN,
        "outcome": outcome,
        "summary": summary[:500],
        "actions": actions,
        "findings": findings,
        "artifacts": artifacts,
        "limitations": [
            "Advisory governance observations; not a legal opinion or evidence of conformity.",
            "Only ABSENT observations generate TASK-GOV-XX backlog items.",
        ],
    }

    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "mode": result["mode"],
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
        description="Validate governance observations and build TASK-GOV-XX backlog/sidecars."
    )
    parser.add_argument("--observations", required=True, help="Path to observations JSON.")
    parser.add_argument("--out", help="Optional output JSON path for the summary result.")
    parser.add_argument("--tasks-out", help="Optional path to write TASK-GOV-XX backlog.")
    parser.add_argument(
        "--handoff-out",
        help="Optional path to write the RSI handoff sidecar JSON (emit-ready AHC-1 draft).",
    )
    parser.add_argument(
        "--journal-out",
        help="Optional path to write memory journal draft events (JSONL).",
    )
    parser.add_argument(
        "--catalog",
        default=str(CATALOG_PATH),
        help="Optional path to governance-controls.json.",
    )
    args = parser.parse_args()

    try:
        catalog = load_catalog(Path(args.catalog))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[FAIL] Unable to load catalog: {exc}", file=sys.stderr)
        return 2

    try:
        payload = json.loads(Path(args.observations).read_text(encoding="utf-8"))
    except OSError as exc:
        print(f"[FAIL] Unable to read observations file: {exc}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"[FAIL] Observations file is not valid JSON: {exc}", file=sys.stderr)
        return 2

    try:
        observations = validate_observations(payload, catalog)
    except ValueError as exc:
        print(f"[FAIL] Invalid observations: {exc}", file=sys.stderr)
        return 2

    tasks = build_tasks(observations)
    result = build_result(payload, observations, tasks)

    output = json.dumps(result, indent=2, ensure_ascii=True)
    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
        print(f"[OK] Wrote governance backlog summary to {args.out}")
    else:
        print(output)

    if args.tasks_out:
        Path(args.tasks_out).write_text(build_rsi_sprint_backlog(tasks), encoding="utf-8")
        print(f"[OK] Wrote governance backlog to {args.tasks_out}")

    sidecar = build_rsi_sidecar(
        result,
        observations,
        tasks,
        collect_artifacts([args.out, args.tasks_out]),
    )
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
