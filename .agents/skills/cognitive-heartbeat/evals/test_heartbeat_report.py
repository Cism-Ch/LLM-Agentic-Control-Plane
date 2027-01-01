#!/usr/bin/env python3
"""Unit tests for the deterministic cognitive-heartbeat report runner (pure ASCII)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
EVALS_DIR = ROOT / "evals"
SCRIPT = EVALS_DIR / "cognitive_heartbeat.py"
if str(EVALS_DIR) not in sys.path:
    sys.path.insert(0, str(EVALS_DIR))

import cognitive_heartbeat  # noqa: E402


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, events: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(event, sort_keys=True) + "\n" for event in events),
        encoding="utf-8",
    )


def _journal_event(
    event_id: str,
    event_type: str,
    title: str,
    *,
    status: str = "OPEN",
    supersedes: str | None = None,
    resolution: dict | None = None,
    created_at: str = "2027-01-01T10:00:00Z",
) -> dict:
    event: dict = {
        "schema_version": "1.0",
        "id": event_id,
        "created_at": created_at,
        "type": event_type,
        "actor": {"kind": "agent", "id": "lead"},
        "title": title,
        "summary": f"Summary for {title}.",
        "status": status,
    }
    if supersedes:
        event["supersedes"] = supersedes
    if resolution is not None:
        event["resolution"] = resolution
    return event


def _handoff(
    handoff_id: str,
    *,
    reply_to: str | None = None,
    outcome: str = "SENT",
    created_at: str = "2027-01-01T10:00:00Z",
) -> dict:
    payload = {
        "id": handoff_id,
        "type": "response" if reply_to else "handoff",
        "thread_id": "HO-20270101-0001",
        "from": {"kind": "skill", "id": "ai-safety-auditor"},
        "to": {"kind": "skill", "id": "cognitive-heartbeat"},
        "gate": "WARN" if not reply_to else "ESCALATE",
        "outcome": outcome,
        "task_id": "TASK-IMP-03",
        "summary": f"Handoff {handoff_id}",
        "created_at": created_at,
    }
    if reply_to:
        payload["reply_to"] = reply_to
    return payload


class HeartbeatReportTests(unittest.TestCase):
    def _build_fixture(self, root: Path) -> dict:
        source = root / "source"
        target = root / "target"
        (source / ".agents" / "rules" / "modules").mkdir(parents=True)
        (target / ".agents" / "rules" / "modules").mkdir(parents=True)
        (source / "VERSION").write_text("0.5.0\n", encoding="utf-8")
        (target / "VERSION").write_text("0.4.0\n", encoding="utf-8")
        (source / ".agents" / "rules" / "modules" / "pattern_recognition.md").write_text(
            "# Source\n"
            "- [R-PAT-01] Always validate inputs.\n"
            "- [R-PAT-02] Keep modules concise.\n",
            encoding="utf-8",
        )
        (target / ".agents" / "rules" / "modules" / "pattern_recognition.md").write_text(
            "# Target\n"
            "- [R-PAT-01] Always validate outputs.\n",
            encoding="utf-8",
        )

        handoffs_dir = root / "handoffs"
        handoffs_dir.mkdir()
        _write_json(handoffs_dir / "HO-20270101-0001.json", _handoff("HO-20270101-0001"))
        _write_json(
            handoffs_dir / "HO-20270101-0002.json",
            _handoff(
                "HO-20270101-0002",
                reply_to="HO-20270101-0001",
                outcome="ESCALATED",
                created_at="2027-01-01T10:05:00Z",
            ),
        )

        journal_path = root / "memory" / "journal.jsonl"
        _write_jsonl(
            journal_path,
            [
                _journal_event("MEM-20270101-0001", "FINDING", "Open finding"),
                _journal_event(
                    "MEM-20270101-0002",
                    "QUESTION",
                    "Resolved question",
                    created_at="2027-01-01T10:01:00Z",
                ),
                _journal_event(
                    "MEM-20270101-0003",
                    "STATUS",
                    "Resolve question",
                    status="RESOLVED",
                    supersedes="MEM-20270101-0002",
                    resolution={"note": "Answered", "ref": "docs/TASKS.md"},
                    created_at="2027-01-01T10:02:00Z",
                ),
            ],
        )
        registry = root / "sync_targets.json"
        _write_json(registry, {"targets": [{"name": "demo-consumer", "path": str(target)}]})
        return {
            "source": source,
            "target": target,
            "handoffs_dir": handoffs_dir,
            "journal_path": journal_path,
            "registry": registry,
        }

    def test_report_summarizes_handoffs_journal_stale_rules_and_hints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture = self._build_fixture(Path(tmp))
            report = cognitive_heartbeat.build_convergence_report(
                source_dir=fixture["source"],
                registry_file=fixture["registry"],
                handoffs_dir=fixture["handoffs_dir"],
                journal_path=fixture["journal_path"],
            )
            self.assertTrue(report["review_only"])
            self.assertFalse(report["mutations_performed"])
            self.assertFalse(report["passed"])

            self.assertEqual(report["handoffs"]["open"], 1)
            self.assertEqual(report["handoffs"]["escalated"], 1)
            self.assertEqual(len(report["handoffs"]["open_threads"]), 1)
            thread = report["handoffs"]["open_threads"][0]
            self.assertEqual(thread["id"], "HO-20270101-0001")
            self.assertEqual(thread["status"], "ESCALATED")
            self.assertEqual(thread["to"], "cognitive-heartbeat")

            self.assertEqual(report["journal"]["total"], 2)
            self.assertEqual(report["journal"]["open"], 1)
            self.assertEqual(report["journal"]["closed"], 1)
            self.assertEqual(report["journal"]["errors"], [])
            self.assertEqual(
                [entry["id"] for entry in report["journal"]["open_entries"]],
                ["MEM-20270101-0001"],
            )

            stale_ids = {item["rule_id"] for item in report["stale_rules"]}
            self.assertIn("R-PAT-02", stale_ids)
            stale_rule = next(item for item in report["stale_rules"] if item["rule_id"] == "R-PAT-02")
            self.assertIn("missing from target module", stale_rule["evidence"])
            self.assertTrue(stale_rule["suggested_action"])

            categories = {hint["category"] for hint in report["remediation_hints"]}
            self.assertIn("rule-conflict", categories)
            self.assertIn("rule-stale", categories)
            self.assertIn("escalated-handoff", categories)
            self.assertIn("open-journal", categories)
            handoff_hint = next(
                hint for hint in report["remediation_hints"]
                if hint["category"] == "escalated-handoff"
            )
            self.assertIn("handoff_bus.py thread HO-20270101-0001", handoff_hint["command"])
            journal_hint = next(
                hint for hint in report["remediation_hints"]
                if hint["category"] == "open-journal"
            )
            self.assertIn("MEM-20270101-0001", journal_hint["action"])

            self.assertEqual(report["summary"]["open_handoffs"], 1)
            self.assertEqual(report["summary"]["escalated_handoffs"], 1)
            self.assertEqual(report["summary"]["open_journal"], 1)
            self.assertEqual(report["summary"]["stale_rules"], len(report["stale_rules"]))
            self.assertEqual(
                report["summary"]["remediation_hints"],
                len(report["remediation_hints"]),
            )

    def test_cli_json_is_stable_and_strict_fails_on_high_findings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fixture = self._build_fixture(Path(tmp))
            args = [
                sys.executable,
                str(SCRIPT),
                "--source",
                str(fixture["source"]),
                "--registry",
                str(fixture["registry"]),
                "--handoffs-dir",
                str(fixture["handoffs_dir"]),
                "--journal",
                str(fixture["journal_path"]),
                "--format",
                "json",
            ]
            env = os.environ.copy()
            env["PYTHONIOENCODING"] = "utf-8"
            first = subprocess.run(
                args,
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=60,
            )
            second = subprocess.run(
                args,
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=60,
            )
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(second.returncode, 0, second.stderr)
            payload = json.loads(first.stdout)
            payload_again = json.loads(second.stdout)
            payload.pop("generated_at", None)
            payload_again.pop("generated_at", None)
            self.assertEqual(payload, payload_again)
            self.assertEqual(payload["gate"], "heartbeat-convergence")
            self.assertTrue(payload["journal"]["open_entries"])
            self.assertTrue(payload["remediation_hints"])

            strict = subprocess.run(
                [*args, "--strict"],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=60,
            )
            self.assertEqual(strict.returncode, 1)
            self.assertFalse(json.loads(strict.stdout)["passed"])

            out_path = Path(tmp) / "reports" / "heartbeat.json"
            written = subprocess.run(
                [*args, "--output", str(out_path)],
                cwd=str(ROOT),
                capture_output=True,
                text=True,
                encoding="utf-8",
                env=env,
                timeout=60,
            )
            self.assertEqual(written.returncode, 0, written.stderr)
            self.assertTrue(out_path.is_file())
            saved = json.loads(out_path.read_text(encoding="utf-8"))
            self.assertEqual(saved["handoffs"]["escalated"], 1)


if __name__ == "__main__":
    unittest.main()
