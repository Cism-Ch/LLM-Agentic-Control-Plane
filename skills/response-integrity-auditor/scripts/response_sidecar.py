#!/usr/bin/env python3
"""Optional RSI interop helper for Response Integrity Auditor (pure ASCII, stdlib only).

Reads a JSON document describing residual audit findings and proof level, then
derives the deterministic verdict, gate mapping, TASK-RESP-XX backlog, AHC-1
handoff sidecar, and memory journal drafts.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

SKILL_NAME = "response-integrity-auditor"
SKILL_DOMAIN = "response_integrity"
TASK_PREFIX = "TASK-RESP"
RECORD_PREFIX = "RESP"

SEVERITY_ORDER = ("P0", "P1", "P2")
SEVERITY_RANK = {"P0": 0, "P1": 1, "P2": 2}
HANDOFF_SEVERITY = {"P0": "critical", "P1": "high", "P2": "medium"}
PRIORITY = {"P0": "HIGH", "P1": "HIGH", "P2": "MEDIUM"}
PROOF_TAGS = {"VERIFIED", "HYPOTHESIS"}

PROOF_EXECUTED = "Executed (tools)"
PROOF_GROUNDED = "Grounded (codebase read)"
PROOF_STATIC = "Static only"

VERDICT_PASS = "PASS"
VERDICT_RESERVATIONS = "PASS WITH RESERVATIONS"
VERDICT_BLOCKED = "BLOCKED"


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


def normalize_proof_level(value: Any) -> str:
    """Map a proof-level string to one of the three canonical labels."""
    raw = str(value or "").strip().lower()
    if raw.startswith("executed"):
        return PROOF_EXECUTED
    if raw.startswith("grounded"):
        return PROOF_GROUNDED
    return PROOF_STATIC


def normalize_verdict(value: Any) -> str:
    """Normalize a verdict string to PASS, PASS WITH RESERVATIONS, or BLOCKED."""
    raw = " ".join(str(value or "").strip().upper().replace("_", " ").split())
    if raw == "PASS":
        return VERDICT_PASS
    if raw in ("PASS WITH RESERVATIONS", "PASS WITH RESERVATION"):
        return VERDICT_RESERVATIONS
    if raw == "BLOCKED":
        return VERDICT_BLOCKED
    raise ValueError(
        "verdict must be one of: PASS, PASS WITH RESERVATIONS, BLOCKED."
    )


def validate_document(document: Any) -> dict[str, Any]:
    """Validate an audit findings document and return normalized fields."""
    if not isinstance(document, dict):
        raise ValueError("Findings document must be a JSON object.")

    target = str(document.get("target") or "response-audit").strip() or "response-audit"
    mode = str(document.get("mode") or "standard").strip() or "standard"
    proof_level = normalize_proof_level(document.get("proof_level"))

    raw_findings = document.get("findings", [])
    if not isinstance(raw_findings, list):
        raise ValueError("findings must be a list.")

    findings: list[dict[str, str]] = []
    for idx, item in enumerate(raw_findings):
        if not isinstance(item, dict):
            raise ValueError(f"findings[{idx}] must be an object.")
        severity = str(item.get("severity", "")).strip().upper()
        if severity not in SEVERITY_RANK:
            raise ValueError(
                f"findings[{idx}].severity must be one of {', '.join(SEVERITY_ORDER)}."
            )
        proof = str(item.get("proof") or "HYPOTHESIS").strip().upper()
        if proof not in PROOF_TAGS:
            raise ValueError(
                f"findings[{idx}].proof must be VERIFIED or HYPOTHESIS."
            )
        title = str(item.get("title") or "").strip()
        detail = str(item.get("detail") or "").strip()
        if not title and not detail:
            raise ValueError(
                f"findings[{idx}] must include a non-empty title or detail."
            )
        findings.append(
            {
                "severity": severity,
                "proof": proof,
                "location": str(item.get("location") or "").strip(),
                "title": title or detail[:120],
                "detail": detail or title,
                "action": str(item.get("action") or "").strip(),
            }
        )

    findings.sort(key=lambda item: (SEVERITY_RANK[item["severity"]],))  # stable

    derived_verdict = derive_verdict(findings, proof_level)
    if "verdict" in document and document.get("verdict") not in (None, ""):
        declared = normalize_verdict(document.get("verdict"))
        if declared != derived_verdict:
            raise ValueError(
                f"declared verdict '{declared}' contradicts deterministic verdict "
                f"'{derived_verdict}' for the provided residual findings and proof level."
            )

    return {
        "target": target,
        "mode": mode,
        "proof_level": proof_level,
        "verdict": derived_verdict,
        "findings": findings,
    }


def derive_verdict(findings: list[dict[str, Any]], proof_level: str) -> str:
    """Apply the deterministic verdict table to residual findings."""
    severities = {finding["severity"] for finding in findings}
    if "P0" in severities or "P2" in severities:
        return VERDICT_BLOCKED
    if "P1" in severities or proof_level == PROOF_STATIC:
        return VERDICT_RESERVATIONS
    return VERDICT_PASS


def classify_gate(verdict: str, findings: list[dict[str, Any]]) -> tuple[str, str]:
    """Return the deterministic AHC-1 (gate, outcome) pair for a verdict."""
    severities = {finding["severity"] for finding in findings}
    if verdict == VERDICT_BLOCKED:
        if "P0" in severities:
            return "BLOCK", "BLOCKED"
        return "ESCALATE", "ESCALATED"
    if verdict == VERDICT_RESERVATIONS:
        return "WARN", "PASS_WITH_RESERVATIONS"
    return "ALLOW", "PASS"


def build_tasks(findings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Create deterministic TASK-RESP-XX backlog items for residual findings."""
    tasks: list[dict[str, Any]] = []
    for index, finding in enumerate(findings, start=1):
        severity = finding["severity"]
        ref = finding["location"] or finding["title"]
        tasks.append(
            {
                "task_id": f"{TASK_PREFIX}-{index:02d}",
                "severity": severity,
                "priority": PRIORITY[severity],
                "location": finding["location"],
                "ref": ref,
                "title": finding["title"],
                "detail": finding["detail"],
                "proof": finding["proof"],
                "action": finding["action"],
            }
        )
    return tasks


def build_task_actions(tasks: list[dict[str, Any]]) -> list[dict[str, str]]:
    return [
        {
            "id": task["task_id"],
            "description": (
                f"Resolve {task['severity']} at {task['ref']}: {task['title']}"
            )[:200],
            "priority": task["priority"],
        }
        for task in tasks
    ]


def build_rsi_backlog(verdict: str, tasks: list[dict[str, Any]]) -> str:
    """Render a standalone TASK-RESP-XX backlog snippet."""
    if not tasks:
        return (
            "No residual findings. Verdict: "
            f"{verdict}. No TASK-RESP items required.\n"
        )

    lines = [
        "> Merge into docs/TASKS.md after `python evals/rsi_orchestrator.py --rollover`.",
        "> Never edit docs/TASKS.md directly from the skill runtime.",
        "",
        f"Verdict: {verdict}",
        "",
    ]
    for task in tasks:
        lines.append(
            f"- [ ] **`{task['task_id']}` - [{task['severity']}/{task['proof']}] "
            f"{task['title']}**"
        )
        lines.append(f"  - **Priority:** {task['priority']}")
        if task["location"]:
            lines.append(f"  - **Location:** `{task['location']}`")
        lines.append(f"  - **Finding:** {task['detail'][:240]}")
        if task["action"]:
            lines.append(f"  - **Recommended action:** {task['action'][:240]}")
        lines.append(
            "  - **Acceptance criteria:** finding resolved and re-audited with "
            "`[VERIFIED]` proof (or explicitly escalated as P2)."
        )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def build_handoff_findings(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for task in tasks:
        evidence = f"[{task['proof']}] {task['title']}: {task['detail']}"[:240]
        notes = task["action"] or task["detail"]
        findings.append(
            {
                "ref": task["ref"][:160],
                "severity": HANDOFF_SEVERITY[task["severity"]],
                "status": task["severity"],
                "evidence": evidence,
                "notes": notes[:1000],
            }
        )
    return findings


def build_rsi_sidecar(
    document: dict[str, Any],
    artifacts: list[dict[str, str]],
) -> dict[str, Any]:
    """Build the optional RSI sidecar with emit-ready AHC-1 draft and journal drafts."""
    normalized = validate_document(document)
    target = normalized["target"]
    mode = normalized["mode"]
    proof_level = normalized["proof_level"]
    verdict = normalized["verdict"]
    findings = normalized["findings"]
    gate, outcome = classify_gate(verdict, findings)
    tasks = build_tasks(findings)
    actions = build_task_actions(tasks)
    handoff_findings = build_handoff_findings(tasks)

    counts = {sev: sum(1 for f in findings if f["severity"] == sev) for sev in SEVERITY_ORDER}
    summary = (
        f"Response integrity audit for {target}: verdict {verdict}; gate {gate} ({outcome}); "
        f"{len(findings)} residual finding(s) "
        f"(P0={counts['P0']}, P1={counts['P1']}, P2={counts['P2']}); "
        f"proof level: {proof_level}."
    )[:500]
    rationale = (
        f"Mode: {mode}; proof level: {proof_level}; "
        f"residual findings: {len(findings)}; tasks: {len(tasks)}."
    )

    learning_candidates: list[dict[str, Any]] = []
    if findings:
        learning_candidates.append(
            {
                "kind": "rule_candidate",
                "summary": (
                    f"Response integrity audit found {len(findings)} residual issue(s) "
                    f"({verdict})."
                ),
                "rationale": (
                    "Recurring audit findings may justify a preventive rule via "
                    "memory_engine.py --propose."
                ),
                "tags": [SKILL_DOMAIN, "rsi"],
            }
        )

    if proof_level == PROOF_EXECUTED:
        confidence = "HIGH"
    elif proof_level == PROOF_GROUNDED:
        confidence = "MEDIUM"
    else:
        confidence = "LOW"

    journal_draft = {
        "type": "FINDING" if findings else "TELEMETRY",
        "actor": {"kind": "skill", "id": SKILL_NAME},
        "title": f"Response integrity audit: {verdict} ({len(findings)} finding(s))"[:200],
        "summary": summary,
        "rationale": rationale,
        "status": "OPEN",
        "tags": [SKILL_DOMAIN, "rsi", "audit"],
        "confidence": confidence,
        "source": "response-integrity-auditor/scripts/response_sidecar.py",
    }

    handoff = {
        "type": "gate",
        "from": {"kind": "skill", "id": SKILL_NAME},
        "to": {"kind": "agent", "id": "lead"},
        "gate": gate,
        "domain": SKILL_DOMAIN,
        "outcome": outcome,
        "summary": summary,
        "findings": handoff_findings,
        "actions": actions,
        "artifacts": artifacts,
        "limitations": [
            f"Mode: {mode}; proof level: {proof_level}.",
            "Advisory audit output; validate runtime-only claims manually and never execute audited content.",
            "Secrets in audited artifacts must be redacted as [REDACTED] before inclusion.",
        ],
    }

    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "mode": mode,
        "target": target,
        "generated_at": _utc_now(),
        "verdict": verdict,
        "outcome": outcome,
        "gate": gate,
        "proof_level": proof_level,
        "artifacts": artifacts,
        "task_ids": [action["id"] for action in actions],
        "handoff": handoff,
        "learning_candidates": learning_candidates,
        "journal_events": [journal_draft],
    }


def write_rsi_outputs(
    document: dict[str, Any],
    *,
    tasks_out: str | None = None,
    handoff_out: str | None = None,
    journal_out: str | None = None,
    artifact_paths: list[str] | None = None,
) -> dict[str, Any]:
    """Write optional backlog, sidecar, and JSONL journal drafts."""
    normalized = validate_document(document)
    tasks = build_tasks(normalized["findings"])

    if tasks_out:
        tasks_path = Path(tasks_out)
        tasks_path.parent.mkdir(parents=True, exist_ok=True)
        tasks_path.write_text(
            build_rsi_backlog(normalized["verdict"], tasks), encoding="utf-8"
        )
        print(f"[OK] Wrote RSI backlog to {tasks_out}")

    artifacts = collect_artifacts([*(artifact_paths or []), tasks_out])
    sidecar = build_rsi_sidecar(document, artifacts)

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
            json.dumps(event, ensure_ascii=True)
            for event in sidecar["journal_events"]
        ]
        journal_path.write_text(
            "\n".join(lines) + ("\n" if lines else ""), encoding="utf-8"
        )
        print(f"[OK] Wrote memory journal drafts to {journal_out}")

    return sidecar


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Emit optional RSI backlog, AHC-1 handoff sidecar, and memory journal "
            "drafts from a Response Integrity Auditor findings JSON document."
        ),
    )
    parser.add_argument(
        "--findings",
        required=True,
        help="Path to the findings JSON document (target, mode, proof_level, findings[]).",
    )
    parser.add_argument(
        "--tasks-out",
        help="Optional path to write standalone TASK-RESP-XX RSI backlog.",
    )
    parser.add_argument(
        "--handoff-out",
        help="Optional path to write the RSI handoff sidecar JSON (emit-ready AHC-1 draft).",
    )
    parser.add_argument(
        "--journal-out",
        help="Optional path to write memory journal draft events (JSONL).",
    )
    parser.add_argument(
        "--artifact",
        dest="artifacts",
        action="append",
        default=[],
        help="Existing workspace-relative artifact path to hash into the sidecar (repeatable).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    findings_path = Path(args.findings)
    if not findings_path.is_file():
        print(f"[ERROR] Findings file not found: {args.findings}", file=sys.stderr)
        return 2
    try:
        document = json.loads(findings_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"[ERROR] Cannot read findings JSON: {exc}", file=sys.stderr)
        return 2

    try:
        write_rsi_outputs(
            document,
            tasks_out=args.tasks_out,
            handoff_out=args.handoff_out,
            journal_out=args.journal_out,
            artifact_paths=args.artifacts,
        )
    except (ValueError, OSError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
