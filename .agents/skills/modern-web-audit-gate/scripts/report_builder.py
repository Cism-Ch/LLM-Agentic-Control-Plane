#!/usr/bin/env python3
"""Markdown report, targeted remediation, and RSI Sprint backlog builder (pure ASCII)."""

import argparse
import datetime
import json
import sys
from pathlib import Path

from audit_history import compute_delta, load_history, record_run
from audit_score import compute_audit_score, load_rubric


def build_rsi_sprint_backlog(issues: list[dict]) -> str:
    """Group FAIL/WARN issues into RSI-compatible Sprints and TASK-WEB-XX items."""
    if not issues:
        return "No open issues. All evaluated checks passed.\n"

    p0_issues = [i for i in issues if i["priority"] == "P0"]
    other_issues = [i for i in issues if i["priority"] != "P0"]

    lines = [
        "> If `docs/TASKS.md` approaches 250 lines, archive completed `[x]` sprints first with `python evals/rsi_orchestrator.py --rollover`.",
        "",
    ]

    task_counter = 1
    sprints = [
        ("Sprint Audit-01: P0 Critical & Quick Wins", p0_issues, "HIGH"),
        ("Sprint Audit-02: P1/P2 Domain Optimizations", other_issues, "MEDIUM"),
    ]

    for sprint_title, sprint_issues, default_prio in sprints:
        if not sprint_issues:
            continue
        lines.append(f"### {sprint_title}")
        lines.append("")

        by_area: dict[str, list[dict]] = {}
        for issue in sprint_issues:
            by_area.setdefault(issue["area_name"], []).append(issue)

        for area_name, area_items in by_area.items():
            task_id = f"TASK-WEB-{task_counter:02d}"
            task_counter += 1
            area_id = area_items[0]["area_id"]
            lines.append(f"- [ ] **`{task_id}` - Fix {area_name} ({len(area_items)} item(s))**")
            lines.append(f"  - **Priority:** {default_prio}")
            lines.append(f"  - **Reference:** `skills/modern-web-audit-gate/references/{area_id}.md`")
            lines.append("  - **Acceptance criteria:**")
            for idx, item in enumerate(area_items, start=1):
                lines.append(
                    f"    - [ ] `{task_id}.{idx:02d}` [{item['priority']}/{item['status']}] "
                    f"**{item['check']}**: {item['remediation']}"
                )
        lines.append("")

    return "\n".join(lines)


def build_markdown_report(
    score_data: dict,
    target: str,
    mode: str,
    proof_level: str,
    delta: dict | None = None,
) -> str:
    """Render a complete Website Audit Report with targeted fixes and RSI Sprints."""
    today = datetime.date.today().isoformat()
    cov = score_data["coverage"]
    lines = [
        "# Website Audit Report",
        "",
        f"- **Target:** `{target}`",
        f"- **Audit Mode:** `{mode}`",
        f"- **Date:** `{today}`",
        f"- **Proof Level:** `{proof_level}`",
        "",
        "---",
        "",
        "## Overall Health Score",
        "",
        f"> **Score:** `{score_data['overall_score']} / 100` - **`{score_data['rating']}`**",
        f"> **Summary:** {score_data['summary']}",
        f"> **Coverage:** `{cov['evaluated_areas']}/{cov['total_areas']}` areas (`{cov['evaluated_checks']}/{cov['total_checks']}` checks)",
    ]

    if delta is not None:
        sign = "+" if delta["score_delta"] >= 0 else ""
        lines.extend([
            "",
            "### Delta vs Previous Audit",
            "",
            f"- **Previous Run:** `{delta['previous_date']}` (`{delta['previous_score']}/100` -> `{sign}{delta['score_delta']} pts`)",
            f"- **Fixed:** `{len(delta['fixed'])}` | **Regressed:** `{len(delta['regressed'])}` | "
            f"**New Issues:** `{len(delta['new_issues'])}` | **Still Open:** `{len(delta['still_open'])}` | "
            f"**Accepted Risk:** `{len(delta['accepted_risk'])}`",
        ])

    lines.extend([
        "",
        "---",
        "",
        "## 10 Core Areas Breakdown",
        "",
        "| # | Area | Score (/10) | Checks | Key Metric |",
        "| :-: | :--- | :---: | :---: | :--- |",
    ])

    for idx, area in enumerate(score_data["areas"], start=1):
        score_str = f"{area['score']}" if area["score"] is not None else "NOT_CHECKED"
        checks_str = f"{area['evaluated_checks']}/{area['total_checks']}"
        lines.append(
            f"| {idx} | {area['name']} | {score_str} | {checks_str} | {area['key_metric']} |"
        )

    issues = score_data.get("issues", [])
    lines.extend([
        "",
        "---",
        "",
        "## Targeted Remediation Plan",
        "",
    ])
    if issues:
        lines.extend([
            "| Priority | Status | Area | Check | Recommended Fix |",
            "| :-: | :-: | :--- | :--- | :--- |",
        ])
        for item in issues:
            lines.append(
                f"| `{item['priority']}` | `{item['status']}` | {item['area_name']} | "
                f"{item['check']} | {item['remediation']} |"
            )
    else:
        lines.append("No `FAIL` or `WARN` findings detected in evaluated checks.")

    lines.extend([
        "",
        "---",
        "",
        "## RSI Sprint & Task Backlog (`docs/TASKS.md` Ready)",
        "",
        build_rsi_sprint_backlog(issues).rstrip(),
        "",
        "---",
        "",
        "## Audit Action Plan (4-Step Loop)",
        "",
        "1. **Prioritize:** Execute `Sprint Audit-01` (`P0` & Quick Wins) before `Sprint Audit-02`.",
        "2. **Fix & Optimize:** Implement the targeted fixes above using the domain reference modules.",
        "3. **Test & Monitor:** Re-run `static_audit.py` / browser checks and track Key Metrics.",
        "4. **Re-Audit Regularly:** Re-audit with `--history` every 1-3 months to verify delta.",
        "",
    ])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Markdown Website Audit Report.")
    parser.add_argument("--findings", required=True, help="Path to findings JSON.")
    parser.add_argument("--target", default="local-workspace", help="Audited URL or path label.")
    parser.add_argument("--mode", default="Full 10-Area Audit", help="Audit mode label.")
    parser.add_argument("--proof", default="Codebase Static", help="Proof level label.")
    parser.add_argument(
        "--rubric",
        default=str(Path(__file__).resolve().parent.parent / "resources" / "rubric.json"),
        help="Path to rubric.json.",
    )
    parser.add_argument("--history", help="Optional audit history JSON path for delta tracking.")
    parser.add_argument("--record", action="store_true", help="Record current run into --history.")
    parser.add_argument("--tasks-out", help="Optional path to write standalone RSI Sprint backlog.")
    parser.add_argument("--out", help="Optional Markdown output path.")
    args = parser.parse_args()

    rubric = load_rubric(Path(args.rubric))
    findings = json.loads(Path(args.findings).read_text(encoding="utf-8"))
    score_data = compute_audit_score(findings, rubric)

    delta = None
    if args.history:
        history_path = Path(args.history)
        history = load_history(history_path)
        delta = compute_delta(args.target, score_data["overall_score"], findings, history)
        if args.record:
            record_run(
                history_path,
                args.target,
                score_data["overall_score"],
                score_data["rating"],
                findings,
            )

    md = build_markdown_report(score_data, args.target, args.mode, args.proof, delta=delta)

    if args.tasks_out:
        Path(args.tasks_out).write_text(
            build_rsi_sprint_backlog(score_data.get("issues", [])),
            encoding="utf-8",
        )
        print(f"[OK] Wrote RSI Sprint backlog to {args.tasks_out}")

    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"[OK] Wrote audit report to {args.out}")
    else:
        print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
