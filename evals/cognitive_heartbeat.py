#!/usr/bin/env python3
"""
RSI Cognitive Heartbeat - Cross-Project Rule Convergence Auditor
Compares registered consumer projects against source protocol rule modules.
Review-only by design: never mutates target repositories.
"""

import sys
import os
import re
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT_DIR = Path(__file__).resolve().parent.parent
EVALS_DIR = Path(__file__).resolve().parent
if str(EVALS_DIR) not in sys.path:
    sys.path.insert(0, str(EVALS_DIR))
SYNC_TARGETS_PATH = ROOT_DIR / ".agents" / "telemetry" / "sync_targets.json"
RULE_LINE_RE = re.compile(r"^\s*-\s*(?:\*\*)?\[(R-[A-Z0-9\-]+)\](?:\*\*)?\s*(.+)$")
RULE_ID_RE = re.compile(r"\[(R-[A-Z0-9\-]+)\]")
TRIGGER_RE = re.compile(r"<!--\s*triggers:\s*(.+?)\s*-->", re.IGNORECASE)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _normalize_text(text: str) -> str:
    cleaned = re.sub(r"\*\*|`", "", text or "").lower()
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def _extract_module_rules(modules_dir: Path) -> tuple[dict[str, dict], list[dict]]:
    """Returns rules keyed by rule_id and duplicate-within-repository entries."""
    rules: dict[str, dict] = {}
    duplicates: list[dict] = []
    if not modules_dir.is_dir():
        return rules, duplicates
    for mod in sorted(modules_dir.glob("*.md")):
        try:
            lines = mod.read_text(encoding="utf-8", errors="ignore").splitlines()
        except Exception:
            continue
        for ln in lines:
            match = RULE_LINE_RE.match(ln)
            if not match:
                continue
            rid = match.group(1)
            raw_text = match.group(2).strip()
            item = {
                "rule_id": rid,
                "module": mod.name,
                "text": raw_text,
                "normalized": _normalize_text(raw_text),
            }
            if rid in rules:
                duplicates.append({
                    "rule_id": rid,
                    "first_module": rules[rid]["module"],
                    "second_module": item["module"],
                })
            else:
                rules[rid] = item
    return rules, duplicates


def _read_version(target_dir: Path) -> str:
    version_file = target_dir / "VERSION"
    if version_file.is_file():
        try:
            return version_file.read_text(encoding="utf-8", errors="ignore").strip()
        except Exception:
            return "UNKNOWN"
    return "UNKNOWN"


def load_registered_targets(registry_file: Path | None = None) -> list[dict]:
    path = registry_file or SYNC_TARGETS_PATH
    if not path.is_file():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return []
    if not isinstance(raw, dict) or not isinstance(raw.get("targets"), list):
        return []
    return [item for item in raw["targets"] if isinstance(item, dict) and item.get("path")]


def _finding(
    kind: str,
    severity: str,
    target_name: str,
    target_path: str,
    *,
    module: str = "",
    rule_id: str = "",
    source_module: str = "",
    source_rule_id: str = "",
    evidence: str = "",
    suggested_action: str = "",
) -> dict:
    return {
        "kind": kind,
        "severity": severity,
        "review_only": True,
        "target": target_name,
        "target_path": target_path,
        "module": module,
        "rule_id": rule_id,
        "source_module": source_module,
        "source_rule_id": source_rule_id,
        "evidence": evidence[:260],
        "suggested_action": suggested_action,
    }


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT_DIR.resolve()).as_posix()
    except Exception:
        return str(path).replace("\\", "/")


def _sorted_counts(source: object) -> dict[str, int]:
    if not isinstance(source, dict):
        return {}
    result: dict[str, int] = {}
    for key in sorted(source, key=lambda item: str(item)):
        try:
            result[str(key)] = int(source[key])
        except (TypeError, ValueError):
            continue
    return result


def build_handoff_report(handoffs_dir: Path | None = None) -> dict:
    """Builds a deterministic summary of open AHC-1 handoff threads (read-only)."""
    target = handoffs_dir or (ROOT_DIR / "docs" / "handoffs")
    empty = {
        "directory": _display_path(target),
        "total_threads": 0,
        "total_messages": 0,
        "open": 0,
        "escalated": 0,
        "resolved": 0,
        "status_counts": {"OPEN": 0, "ACKNOWLEDGED": 0, "RESOLVED": 0, "ESCALATED": 0},
        "open_by_to": {},
        "errors": [],
        "open_threads": [],
    }
    try:
        import handoff_bus
        summary = handoff_bus.summarize_handoffs(directory=target)
        open_items = handoff_bus.list_handoffs(open_only=True, directory=target)
    except Exception as exc:
        empty["errors"] = [f"handoff_bus unavailable: {exc}"]
        return empty

    open_threads: list[dict] = []
    for item in open_items:
        open_threads.append({
            "id": str(item.get("id") or ""),
            "thread_id": str(item.get("thread_id") or item.get("id") or ""),
            "status": str(item.get("thread_status") or "OPEN"),
            "from": str(item.get("from") or ""),
            "to": str(item.get("current_to") or item.get("to") or ""),
            "gate": str(item.get("gate") or ""),
            "outcome": str(item.get("outcome") or ""),
            "task_id": str(item.get("task_id") or ""),
            "summary": str(item.get("summary") or ""),
            "created_at": str(item.get("created_at") or ""),
            "message_count": int(item.get("message_count") or 0),
        })
    open_threads.sort(key=lambda item: (item["created_at"], item["id"]))
    status_counts = summary.get("status_counts") if isinstance(summary, dict) else {}
    open_by_to = summary.get("open_by_to") if isinstance(summary, dict) else {}
    errors = summary.get("errors") if isinstance(summary, dict) else []
    return {
        "directory": _display_path(target),
        "total_threads": int(summary.get("total_threads", 0)) if isinstance(summary, dict) else 0,
        "total_messages": int(summary.get("total_messages", 0)) if isinstance(summary, dict) else 0,
        "open": int(summary.get("open", 0)) if isinstance(summary, dict) else 0,
        "escalated": int(summary.get("escalated", 0)) if isinstance(summary, dict) else 0,
        "resolved": int(summary.get("resolved", 0)) if isinstance(summary, dict) else 0,
        "status_counts": _sorted_counts(status_counts),
        "open_by_to": _sorted_counts(open_by_to),
        "errors": [str(err) for err in (errors or [])],
        "open_threads": open_threads,
    }


def build_journal_report(journal_path: Path | None = None) -> dict:
    """Builds a deterministic summary of active memory journal entries (read-only)."""
    target = journal_path or (ROOT_DIR / "docs" / "memory" / "journal.jsonl")
    empty = {
        "path": _display_path(target),
        "total": 0,
        "open": 0,
        "closed": 0,
        "status_events": 0,
        "by_type": {},
        "by_status": {},
        "open_by_type": {},
        "errors": [],
        "open_entries": [],
    }
    try:
        import memory_journal
        raw_events = memory_journal.load_raw_events(target)
        entries, status_events = memory_journal.derive_entries(raw_events)
    except Exception as exc:
        empty["errors"] = [f"memory_journal unavailable: {exc}"]
        return empty

    active_statuses = getattr(memory_journal, "ACTIVE_STATUSES", {"OPEN", "ESCALATED"})
    open_entries = [
        entry for entry in entries
        if entry.get("effective_status") in active_statuses
    ]
    open_entries.sort(key=lambda entry: (str(entry.get("created_at") or ""), str(entry.get("id") or "")))
    items: list[dict] = []
    open_by_type: dict[str, int] = {}
    for entry in open_entries:
        etype = str(entry.get("type") or "UNKNOWN")
        open_by_type[etype] = open_by_type.get(etype, 0) + 1
        items.append({
            "id": str(entry.get("id") or ""),
            "type": etype,
            "effective_status": str(entry.get("effective_status") or "OPEN"),
            "title": str(entry.get("title") or ""),
            "summary": str(entry.get("summary") or ""),
            "confidence": str(entry.get("confidence") or ""),
            "created_at": str(entry.get("created_at") or ""),
            "task_id": str(entry.get("task_id") or ""),
            "handoff_id": str(entry.get("handoff_id") or ""),
            "rule_ids": [str(rid) for rid in (entry.get("rule_ids") or [])],
            "tags": [str(tag) for tag in (entry.get("tags") or [])],
            "next_review": str(entry.get("next_review") or ""),
        })

    by_type: dict[str, int] = {}
    by_status: dict[str, int] = {}
    for entry in entries:
        etype = str(entry.get("type") or "UNKNOWN")
        by_type[etype] = by_type.get(etype, 0) + 1
        status = str(entry.get("effective_status") or "OPEN")
        by_status[status] = by_status.get(status, 0) + 1

    errors: list[str] = []
    if target.exists():
        try:
            errors = [str(err) for err in memory_journal.validate_journal_path(target)]
        except Exception as exc:
            errors = [f"journal validation failed: {exc}"]

    return {
        "path": _display_path(target),
        "total": len(entries),
        "open": len(open_entries),
        "closed": len(entries) - len(open_entries),
        "status_events": len(status_events),
        "by_type": _sorted_counts(by_type),
        "by_status": _sorted_counts(by_status),
        "open_by_type": _sorted_counts(open_by_type),
        "errors": errors,
        "open_entries": items,
    }


def build_remediation_hints(
    findings: list[dict],
    handoff_report: dict,
    journal_report: dict,
) -> list[dict]:
    """Builds deterministic remediation hints from convergence, handoff, and journal findings."""
    hints: list[dict] = []
    for item in findings:
        kind = str(item.get("kind") or "finding")
        target = str(item.get("target") or "")
        identifier = str(item.get("rule_id") or item.get("module") or target)
        hints.append({
            "category": f"rule-{kind}",
            "severity": str(item.get("severity") or "low"),
            "target": target,
            "id": identifier,
            "action": str(item.get("suggested_action") or "Review convergence finding."),
            "command": "python evals/cognitive_heartbeat.py --check --format text",
        })
    for thread in handoff_report.get("open_threads", []):
        status = str(thread.get("status") or "OPEN")
        hid = str(thread.get("id") or "")
        owner = str(thread.get("to") or "unknown")
        if status == "ESCALATED":
            category = "escalated-handoff"
            severity = "high"
            action = (
                f"Escalated AHC-1 thread {hid} owned by {owner}: inspect the thread "
                "and reply RESOLVED or ESCALATED after lead review."
            )
        else:
            category = "open-handoff"
            severity = "medium" if status == "OPEN" else "low"
            action = (
                f"Open AHC-1 thread {hid} owned by {owner}: inspect and reply "
                "ACKNOWLEDGED, RESOLVED, or ESCALATED with verified evidence."
            )
        hints.append({
            "category": category,
            "severity": severity,
            "target": owner,
            "id": hid,
            "action": action,
            "command": f"python evals/handoff_bus.py thread {hid}",
        })
    for entry in journal_report.get("open_entries", []):
        jid = str(entry.get("id") or "")
        etype = str(entry.get("type") or "ENTRY")
        status = str(entry.get("effective_status") or "OPEN")
        category = "escalated-journal" if status == "ESCALATED" else "open-journal"
        severity = "high" if status == "ESCALATED" else "medium"
        action = (
            f"Open journal {etype} {jid}: review and resolve it with "
            f"python evals/memory_journal.py resolve {jid} --status RESOLVED --note \"...\" once addressed."
        )
        hints.append({
            "category": category,
            "severity": severity,
            "target": "journal",
            "id": jid,
            "action": action,
            "command": f"python evals/memory_journal.py show {jid}",
        })
    for err in handoff_report.get("errors", [])[:10]:
        hints.append({
            "category": "handoff-error",
            "severity": "high",
            "target": "docs/handoffs",
            "id": "",
            "action": f"Fix invalid AHC-1 handoff data: {err}",
            "command": "python evals/handoff_bus.py validate",
        })
    for err in journal_report.get("errors", [])[:10]:
        hints.append({
            "category": "journal-error",
            "severity": "high",
            "target": "journal",
            "id": "",
            "action": f"Fix memory journal validation error: {err}",
            "command": "python evals/memory_journal.py validate",
        })
    return hints


def build_convergence_report(
    *,
    source_dir: Path | None = None,
    targets: list[dict] | None = None,
    registry_file: Path | None = None,
    modules_subdir: str = os.path.join(".agents", "rules", "modules"),
    handoffs_dir: Path | None = None,
    journal_path: Path | None = None,
) -> dict:
    """Builds a deterministic review-only convergence report without writing to any target."""
    source = (source_dir or ROOT_DIR).resolve()
    source_modules_dir = source / modules_subdir
    source_rules, source_duplicates = _extract_module_rules(source_modules_dir)
    source_version = _read_version(source)
    target_list = targets if targets is not None else load_registered_targets(registry_file)

    findings: list[dict] = []

    for dup in source_duplicates:
        findings.append(
            _finding(
                "duplicate",
                "high",
                source.name,
                str(source),
                module=dup["second_module"],
                rule_id=dup["rule_id"],
                source_module=dup["first_module"],
                evidence=f"Rule ID [{dup['rule_id']}] declared in both {dup['first_module']} and {dup['second_module']}.",
                suggested_action="Keep one canonical declaration and retire the duplicate.",
            )
        )

    seen_target_rules: dict[tuple[str, str], tuple[str, str]] = {}
    for entry in target_list:
        raw_path = entry.get("path") if isinstance(entry, dict) else str(entry)
        if not raw_path:
            continue
        target_path = Path(str(raw_path))
        target_name = str(entry.get("name") or target_path.name) if isinstance(entry, dict) else target_path.name
        if not target_path.is_dir():
            findings.append(
                _finding(
                    "stale",
                    "high",
                    target_name,
                    str(target_path),
                    evidence="Registered target directory is missing on disk.",
                    suggested_action="Remove the stale registry entry or restore the target workspace.",
                )
            )
            continue

        target_modules_dir = target_path / modules_subdir
        target_rules, target_duplicates = _extract_module_rules(target_modules_dir)
        target_version = _read_version(target_path)

        if target_version != source_version:
            findings.append(
                _finding(
                    "stale",
                    "low",
                    target_name,
                    str(target_path),
                    evidence=f"VERSION mismatch: source={source_version}, target={target_version}.",
                    suggested_action="Review protocol sync status before relying on target rules.",
                )
            )

        for dup in target_duplicates:
            findings.append(
                _finding(
                    "duplicate",
                    "high",
                    target_name,
                    str(target_path),
                    module=dup["second_module"],
                    rule_id=dup["rule_id"],
                    source_module=dup["first_module"],
                    evidence=f"Rule ID [{dup['rule_id']}] declared in both {dup['first_module']} and {dup['second_module']}.",
                    suggested_action="Keep one canonical declaration and retire the duplicate.",
                )
            )

        source_modules = {item["module"] for item in source_rules.values()}
        target_modules = {item["module"] for item in target_rules.values()}
        if target_modules_dir.is_dir():
            for missing_mod in sorted(source_modules - target_modules):
                findings.append(
                    _finding(
                        "stale",
                        "medium",
                        target_name,
                        str(target_path),
                        module=missing_mod,
                        evidence=f"Source module {missing_mod} is missing from target.",
                        suggested_action="Review the next protocol sync diff before applying it.",
                    )
                )

        for rid, rule in sorted(target_rules.items()):
            source_rule = source_rules.get(rid)
            if source_rule:
                if rule["normalized"] != source_rule["normalized"]:
                    findings.append(
                        _finding(
                            "conflict",
                            "high",
                            target_name,
                            str(target_path),
                            module=rule["module"],
                            rule_id=rid,
                            source_module=source_rule["module"],
                            source_rule_id=rid,
                            evidence=(
                                f"[{rid}] differs: source='{source_rule['text'][:100]}' "
                                f"target='{rule['text'][:100]}'."
                            ),
                            suggested_action="Review and reconcile the divergent rule text with explicit approval.",
                        )
                    )
                continue

            duplicate_source = next(
                (s for s in source_rules.values() if s["normalized"] and s["normalized"] == rule["normalized"]),
                None,
            )
            if duplicate_source:
                findings.append(
                    _finding(
                        "duplicate",
                        "medium",
                        target_name,
                        str(target_path),
                        module=rule["module"],
                        rule_id=rid,
                        source_module=duplicate_source["module"],
                        source_rule_id=duplicate_source["rule_id"],
                        evidence=f"[{rid}] duplicates [{duplicate_source['rule_id']}] from {duplicate_source['module']}.",
                        suggested_action="Deduplicate the rule using a reviewed migration.",
                    )
                )
                continue

            rule_key = (rule["normalized"], rid)
            if rule_key in seen_target_rules:
                prev_target, prev_rule = seen_target_rules[rule_key]
                findings.append(
                    _finding(
                        "duplicate",
                        "medium",
                        target_name,
                        str(target_path),
                        module=rule["module"],
                        rule_id=rid,
                        source_rule_id=prev_rule,
                        evidence=f"[{rid}] matches rule [{prev_rule}] in target {prev_target}.",
                        suggested_action="Confirm whether the shared rule should be promoted to the protocol source.",
                    )
                )
            else:
                seen_target_rules[rule_key] = (target_name, rid)

        for rid, source_rule in sorted(source_rules.items()):
            if rid not in target_rules and source_rule["module"] in target_modules:
                findings.append(
                    _finding(
                        "stale",
                        "medium",
                        target_name,
                        str(target_path),
                        module=source_rule["module"],
                        rule_id=rid,
                        source_module=source_rule["module"],
                        source_rule_id=rid,
                        evidence=f"Source rule [{rid}] is missing from target module {source_rule['module']}.",
                        suggested_action="Review the next protocol sync diff before applying it.",
                    )
                )

    severity_rank = {"high": 3, "medium": 2, "low": 1}
    kind_rank = {"conflict": 4, "duplicate": 3, "stale": 2}
    findings.sort(
        key=lambda f: (
            -severity_rank.get(f["severity"], 0),
            -kind_rank.get(f["kind"], 0),
            f["target"],
            f["rule_id"],
            f["module"],
        )
    )
    counts = {"conflict": 0, "duplicate": 0, "stale": 0}
    for item in findings:
        counts[item["kind"]] = counts.get(item["kind"], 0) + 1

    handoff_report = build_handoff_report(
        handoffs_dir if handoffs_dir is not None else (source / "docs" / "handoffs")
    )
    journal_report = build_journal_report(
        journal_path if journal_path is not None else (source / "docs" / "memory" / "journal.jsonl")
    )
    stale_rules = [
        {
            "target": item.get("target", ""),
            "target_path": item.get("target_path", ""),
            "module": item.get("module", ""),
            "rule_id": item.get("rule_id", ""),
            "source_module": item.get("source_module", ""),
            "source_rule_id": item.get("source_rule_id", ""),
            "severity": item.get("severity", ""),
            "evidence": item.get("evidence", ""),
            "suggested_action": item.get("suggested_action", ""),
        }
        for item in findings
        if item.get("kind") == "stale"
    ]
    remediation_hints = build_remediation_hints(findings, handoff_report, journal_report)

    return {
        "schema_version": "1.0",
        "gate": "heartbeat-convergence",
        "generated_at": _utc_now_iso(),
        "review_only": True,
        "mutations_performed": False,
        "source": {"name": source.name, "version": source_version, "rules": len(source_rules)},
        "targets_checked": len(target_list),
        "passed": not any(item["severity"] == "high" for item in findings),
        "counts": counts,
        "total_findings": len(findings),
        "findings": findings,
        "summary": {
            "conflict": counts.get("conflict", 0),
            "duplicate": counts.get("duplicate", 0),
            "stale": counts.get("stale", 0),
            "open_handoffs": handoff_report["open"],
            "escalated_handoffs": handoff_report["escalated"],
            "open_journal": journal_report["open"],
            "stale_rules": len(stale_rules),
            "remediation_hints": len(remediation_hints),
        },
        "handoffs": handoff_report,
        "journal": journal_report,
        "stale_rules": stale_rules,
        "remediation_hints": remediation_hints,
    }


def build_heartbeat_report(**kwargs) -> dict:
    """Returns the full deterministic heartbeat report (convergence + AHC-1 + journal)."""
    return build_convergence_report(**kwargs)


def format_convergence_report(report: dict) -> str:
    lines = ["=== [RSI COGNITIVE HEARTBEAT - CONVERGENCE] ==="]
    lines.append(
        f"Review-only: {report['review_only']} | Mutations: {report['mutations_performed']} | "
        f"Targets: {report['targets_checked']} | Findings: {report['total_findings']} "
        f"(conflict={report['counts'].get('conflict', 0)}, duplicate={report['counts'].get('duplicate', 0)}, "
        f"stale={report['counts'].get('stale', 0)})"
    )
    for item in report["findings"]:
        rid = f" [{item['rule_id']}]" if item.get("rule_id") else ""
        lines.append(
            f"  - [{item['severity'].upper()}] {item['kind'].upper()} {item['target']}{rid}: {item['evidence']}"
        )
        if item.get("suggested_action"):
            lines.append(f"    -> {item['suggested_action']}")
    if not report["findings"]:
        lines.append("  [OK] No duplicate, conflicting, or stale rules detected across registered targets.")

    handoffs = report.get("handoffs") if isinstance(report.get("handoffs"), dict) else {}
    journal = report.get("journal") if isinstance(report.get("journal"), dict) else {}
    hints = report.get("remediation_hints") if isinstance(report.get("remediation_hints"), list) else []
    lines.append(
        f"Handoffs (AHC-1): {handoffs.get('open', 0)} open "
        f"({handoffs.get('escalated', 0)} escalated, {handoffs.get('resolved', 0)} resolved)"
    )
    for thread in handoffs.get("open_threads", [])[:10]:
        lines.append(
            f"  - [{thread.get('status', 'OPEN')}] {thread.get('id', '')} to={thread.get('to', '')} "
            f"gate={thread.get('gate', '')}"
        )
    lines.append(
        f"Journal: {journal.get('open', 0)} open entries | "
        f"Stale rules: {len(report.get('stale_rules') or [])}"
    )
    if hints:
        lines.append("Remediation hints:")
        for hint in hints[:20]:
            lines.append(
                f"  - [{str(hint.get('severity', '')).upper()}] "
                f"{hint.get('category', 'hint')}: {hint.get('action', '')}"
            )
            if hint.get("command"):
                lines.append(f"    $ {hint['command']}")
    return "\n".join(lines)


def run_convergence_heartbeat(
    *,
    source_dir: Path | None = None,
    registry_file: Path | None = None,
    targets: list[dict] | None = None,
    handoffs_dir: Path | None = None,
    journal_path: Path | None = None,
    output_format: str = "text",
    strict: bool = False,
    output_file: Path | None = None,
) -> tuple[bool, str]:
    report = build_convergence_report(
        source_dir=source_dir,
        registry_file=registry_file,
        targets=targets,
        handoffs_dir=handoffs_dir,
        journal_path=journal_path,
    )
    if output_format == "json":
        rendered = json.dumps(report, indent=2, ensure_ascii=True)
    elif output_format == "sarif":
        rendered = json.dumps(build_convergence_sarif(report), indent=2, ensure_ascii=True)
    else:
        rendered = format_convergence_report(report)
    if output_file is not None:
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(rendered + "\n", encoding="utf-8")
    passed = report["passed"] if strict else True
    return passed, rendered


def build_convergence_sarif(report: dict) -> dict:
    level_map = {"high": "error", "medium": "warning", "low": "note"}
    results = []
    for item in report.get("findings", []):
        results.append({
            "ruleId": f"RSI-CONV-{item.get('kind', 'stale').upper()}",
            "level": level_map.get(str(item.get("severity", "")).lower(), "warning"),
            "message": {"text": f"{item.get('evidence', '')} {item.get('suggested_action', '')}".strip()},
            "properties": {
                "target": item.get("target", ""),
                "module": item.get("module", ""),
                "rule_id": item.get("rule_id", ""),
                "review_only": True,
            },
        })
    return {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "rsi-cognitive-heartbeat",
                        "version": str(report.get("schema_version", "1.0")),
                        "rules": [
                            {
                                "id": "RSI-CONV-CONFLICT",
                                "name": "RuleConflict",
                                "shortDescription": {"text": "Conflicting rule text detected."},
                            },
                            {
                                "id": "RSI-CONV-DUPLICATE",
                                "name": "RuleDuplicate",
                                "shortDescription": {"text": "Duplicate rule detected."},
                            },
                            {
                                "id": "RSI-CONV-STALE",
                                "name": "RuleStale",
                                "shortDescription": {"text": "Stale rule or target detected."},
                            },
                        ],
                    }
                },
                "results": results,
            }
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="RSI Cross-Project Rule Convergence & Operational Heartbeat (review-only)"
    )
    parser.add_argument("--check", action="store_true", help="Run convergence checks (default action)")
    parser.add_argument("--source", metavar="DIR", help="Override source protocol repository path")
    parser.add_argument("--registry", metavar="FILE", help="Override sync_targets.json path")
    parser.add_argument("--handoffs-dir", metavar="DIR", help="Override docs/handoffs directory")
    parser.add_argument("--journal", metavar="FILE", help="Override docs/memory/journal.jsonl path")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    parser.add_argument("--format", choices=("text", "json", "sarif"), default="text", help="Output format")
    parser.add_argument("--strict", action="store_true", help="Return exit code 1 when high-severity findings exist")
    parser.add_argument("--output", metavar="FILE", help="Optional report output file")
    args = parser.parse_args(argv)

    fmt = "json" if args.json else args.format
    passed, rendered = run_convergence_heartbeat(
        source_dir=Path(args.source) if args.source else None,
        registry_file=Path(args.registry) if args.registry else None,
        handoffs_dir=Path(args.handoffs_dir) if args.handoffs_dir else None,
        journal_path=Path(args.journal) if args.journal else None,
        output_format=fmt,
        strict=args.strict,
        output_file=Path(args.output) if args.output else None,
    )
    print(rendered)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
