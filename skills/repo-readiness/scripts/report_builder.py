#!/usr/bin/env python3
"""Markdown report & RSI Sprint backlog builder for repo-readiness (pure ASCII)."""

import argparse
import datetime
import json
import sys
from pathlib import Path

from readiness_score import compute_readiness, load_rubric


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
    return 0


if __name__ == "__main__":
    sys.exit(main())
