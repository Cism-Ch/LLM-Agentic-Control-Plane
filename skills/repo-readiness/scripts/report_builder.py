#!/usr/bin/env python3
"""Markdown report & RSI Sprint backlog builder for repo-readiness (pure ASCII)."""

import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path

from readiness_score import compute_readiness, load_rubric

SKILL_NAME = "repo-readiness"
SKILL_DOMAIN = "repo_readiness"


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


def build_task_actions(issues: list[dict]) -> list[dict]:
    """Return AHC-1 action entries for the generated TASK-GH-XX backlog."""
    p0_issues = [i for i in issues if i["priority"] == "P0"]
    other_issues = [i for i in issues if i["priority"] != "P0"]
    sprints = [
        ("Sprint GH-01: P0 Launch Blockers & Security", p0_issues, "HIGH"),
        ("Sprint GH-02: P1/P2 Repository Polish", other_issues, "MEDIUM"),
    ]
    actions: list[dict] = []
    task_num = 1
    for title, items, prio in sprints:
        if not items:
            continue
        actions.append({
            "id": f"TASK-GH-{task_num:02d}",
            "description": f"{title.split(': ')[1]} ({len(items)} item(s))",
            "priority": prio,
        })
        task_num += 1
    return actions


def build_rsi_sidecar(
    score_data: dict,
    target: str,
    mode: str,
    artifacts: list[dict],
) -> dict:
    """Build the optional RSI handoff sidecar (emit-ready AHC-1 draft + journal drafts)."""
    issues = score_data.get("issues", [])
    actions = build_task_actions(issues)
    blocked = bool(score_data.get("blocked"))
    if blocked:
        gate = "BLOCK"
    elif issues:
        gate = "WARN"
    else:
        gate = "ALLOW"

    score = score_data["readiness_score"]
    verdict = score_data["verdict"]
    summary = (
        f"Repository readiness for {target}: {score}% ({verdict}); "
        f"{len(issues)} open issue(s); {len(actions)} task(s)."
    )
    rationale = (
        f"Blocking reasons: {', '.join(score_data.get('blocking_reasons', [])) or 'none'}; "
        f"mode: {mode}."
    )
    learning_candidates = []
    if issues:
        learning_candidates.append({
            "kind": "rule_candidate",
            "summary": f"Repo readiness audit left {len(issues)} open issue(s) ({verdict}).",
            "rationale": "Recurring launch blockers may justify a preventive rule via memory_engine.py --propose.",
            "tags": ["repo_readiness", "rsi"],
        })

    journal_draft = {
        "type": "FINDING" if issues else "TELEMETRY",
        "actor": {"kind": "skill", "id": SKILL_NAME},
        "title": f"Repo readiness {target}: {score}% ({verdict})"[:200],
        "summary": summary,
        "rationale": rationale,
        "status": "OPEN",
        "tags": ["repo_readiness", "rsi", "audit"],
        "confidence": "MEDIUM",
        "source": "repo-readiness/report_builder.py",
    }

    handoff = {
        "type": "backlog",
        "from": {"kind": "skill", "id": SKILL_NAME},
        "to": {"kind": "agent", "id": "lead"},
        "gate": gate,
        "domain": SKILL_DOMAIN,
        "outcome": str(verdict)[:80],
        "summary": summary[:500],
        "actions": actions,
        "artifacts": artifacts,
        "limitations": [
            "Advisory audit output; verify runtime checks manually.",
            f"Mode: {mode}.",
        ],
    }

    return {
        "schema_version": "1.0",
        "skill": SKILL_NAME,
        "mode": mode,
        "target": target,
        "generated_at": _utc_now(),
        "outcome": f"{verdict} ({score}%)",
        "gate": gate,
        "artifacts": artifacts,
        "task_ids": [action["id"] for action in actions],
        "handoff": handoff,
        "learning_candidates": learning_candidates,
        "journal_events": [journal_draft],
    }


def build_rsi_sprint_backlog(issues: list[dict]) -> str:
    """Group blocking/launch issues into RSI Sprints and TASK-GH-XX entries."""
    if not issues:
        return "No open issues. Repository is ready to push.\n"

    p0_issues = [i for i in issues if i["priority"] == "P0"]
    other_issues = [i for i in issues if i["priority"] != "P0"]

    lines = [
        "> If `docs/TASKS.md` approaches 250 lines, archive completed `[x]` sprints first with `python evals/rsi_orchestrator.py --rollover`.",
        "",
    ]

    sprints = [
        ("Sprint GH-01: P0 Launch Blockers & Security", p0_issues, "HIGH"),
        ("Sprint GH-02: P1/P2 Repository Polish", other_issues, "MEDIUM"),
    ]

    task_num = 1
    for title, items, prio in sprints:
        if not items:
            continue
        lines.append(f"### {title}")
        lines.append("")
        task_id = f"TASK-GH-{task_num:02d}"
        task_num += 1
        lines.append(f"- [ ] **`{task_id}` - {title.split(': ')[1]} ({len(items)} item(s))**")
        lines.append(f"  - **Priority:** {prio}")
        lines.append("  - **Acceptance criteria:**")
        for idx, item in enumerate(items, start=1):
            lines.append(
                f"    - [ ] `{task_id}.{idx:02d}` [{item['priority']}/{item['status']}] "
                f"**{item['name']}** ({item['source']}): {item['remediation']}"
            )
        lines.append("")

    return "\n".join(lines)


def build_markdown_report(score_data: dict, target: str, mode: str) -> str:
    """Render GitHub Launch Readiness Report in Markdown."""
    today = datetime.date.today().isoformat()
    cov = score_data["coverage"]
    gate_label = "BLOCKED" if score_data["blocked"] else "PASSED"

    lines = [
        "# GitHub Launch Readiness Report",
        "",
        f"- **Repository:** `{target}`",
        f"- **Audit Mode:** `{mode}`",
        f"- **Date:** `{today}`",
        "",
        "---",
        "",
        "## Repo Readiness",
        "",
        f"> **Score:** `{score_data['readiness_score']}%` - **Verdict:** **`{score_data['verdict']}`**",
        f"> **Blocking Health Gate:** `{gate_label}`",
        f"> **Coverage:** `{cov['evaluated_launch_items']}/{cov['total_launch_items']}` evaluated launch items",
    ]

    if score_data["blocking_reasons"]:
        lines.append(f"> **Blockers:** {', '.join(score_data['blocking_reasons'])}")

    lines.extend([
        "",
        "---",
        "",
        "## Repo Health (4 Blocking Pillars)",
        "",
        "| Pillar | Score (%) | Threshold (%) | Gate Status |",
        "| :--- | :---: | :---: | :---: |",
    ])
    for p in score_data["repo_health_pillars"]:
        sc = f"{p['score']}%" if p["score"] is not None else "NOT_CHECKED"
        st = "PASS" if p["passed"] else "FAIL (BLOCKING)"
        lines.append(f"| {p['name']} | {sc} | {p['min_threshold']}% | `{st}` |")

    lines.extend([
        "",
        "---",
        "",
        "## Launch Checklist (12 Items)",
        "",
        "| # | Check | Optional | Status |",
        "| :-: | :--- | :-: | :---: |",
    ])
    for item in score_data["launch_checklist"]:
        opt = "Yes" if item["optional"] else "No"
        lines.append(f"| {item['number']:02d} | {item['name']} | {opt} | `{item['status']}` |")

    ec = score_data["extra_credit"]
    lines.extend([
        "",
        "---",
        "",
        f"## Extra Credit (Non-Blocking Bonus: {ec['passed']}/{ec['total']})",
        "",
    ])
    for item in ec["items"]:
        mark = "x" if item["status"] == "PASS" else " "
        lines.append(f"- [{mark}] {item['name']} (`{item['status']}`)")

    lines.extend([
        "",
        "---",
        "",
        "## RSI Sprint & Task Backlog (`docs/TASKS.md` Ready)",
        "",
        build_rsi_sprint_backlog(score_data.get("issues", [])).rstrip(),
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build GitHub Launch Readiness Report.")
    parser.add_argument("--findings", required=True, help="Path to findings JSON.")
    parser.add_argument("--target", default="local-repo", help="Repository label.")
    parser.add_argument("--mode", default="Full Launch Readiness", help="Audit mode label.")
    parser.add_argument(
        "--rubric",
        default=str(Path(__file__).resolve().parent.parent / "resources" / "rubric.json"),
        help="Path to rubric.json.",
    )
    parser.add_argument("--tasks-out", help="Optional path to write standalone RSI Sprint backlog.")
    parser.add_argument(
        "--handoff-out",
        help="Optional path to write the RSI handoff sidecar JSON (emit-ready AHC-1 draft).",
    )
    parser.add_argument(
        "--journal-out",
        help="Optional path to write memory journal draft events (JSONL).",
    )
    parser.add_argument("--out", help="Optional Markdown report output path.")
    args = parser.parse_args()

    rubric = load_rubric(Path(args.rubric))
    findings = json.loads(Path(args.findings).read_text(encoding="utf-8"))
    score_data = compute_readiness(findings, rubric)
    md = build_markdown_report(score_data, args.target, args.mode)

    if args.tasks_out:
        Path(args.tasks_out).write_text(
            build_rsi_sprint_backlog(score_data.get("issues", [])),
            encoding="utf-8",
        )
        print(f"[OK] Wrote RSI Sprint backlog to {args.tasks_out}")

    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"[OK] Wrote launch readiness report to {args.out}")
    else:
        print(md)

    sidecar = build_rsi_sidecar(
        score_data,
        args.target,
        args.mode,
        collect_artifacts([args.tasks_out, args.out]),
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
