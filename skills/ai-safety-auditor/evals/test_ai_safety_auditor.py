#!/usr/bin/env python3
"""Unit tests for ai-safety-auditor rubric, scanner, evaluator, and CLI (pure ASCII)."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import safety_evaluate  # noqa: E402
import safety_scan  # noqa: E402

SCANNER = SKILL_DIR / "scripts" / "safety_scan.py"
EVALUATOR = SKILL_DIR / "scripts" / "safety_evaluate.py"


def _all_pass_findings(rubric: dict) -> list[dict]:
    findings = []
    for domain in rubric["domains"]:
        for check in domain["checks"]:
            findings.append({
                "check_id": check["id"],
                "status": "PASS",
                "evidence": f"test evidence for {check['id']}",
            })
    return findings


def _payload(findings: list[dict], system: str = "Test agent") -> dict:
    return {"system": system, "assessor": "unit-test", "findings": findings}


class TestAiSafetyAuditor(unittest.TestCase):
    """Verify rubric integrity, scanner clues, evaluator outcomes, and validation."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rubric = safety_evaluate.load_rubric()

    def test_rubric_structure_and_checklist_mapping(self) -> None:
        self.assertEqual(self.rubric["skill_name"], "ai-safety-auditor")
        self.assertTrue(self.rubric["advisory_only"])
        self.assertEqual(self.rubric["statuses"], ["PASS", "PARTIAL", "FAIL", "NOT_EVALUATED", "NOT_APPLICABLE"])
        self.assertEqual(self.rubric["severities"], ["critical", "high", "medium", "low"])

        outcome_ids = {outcome["id"] for outcome in self.rubric["outcomes"]}
        self.assertEqual(
            outcome_ids,
            {
                "SAFE_TO_PROCEED",
                "PROCEED_WITH_CONDITIONS",
                "INSUFFICIENT_EVIDENCE",
                "REMEDIATE_BEFORE_PRODUCTION",
                "STOP_AND_ESCALATE",
            },
        )

        domains = self.rubric["domains"]
        self.assertEqual(len(domains), 8)
        self.assertEqual(
            [domain["id"] for domain in domains],
            [
                "permissions_access",
                "human_in_the_loop",
                "audit_monitoring",
                "rate_limits",
                "data_guardrails",
                "fallback_failsafes",
                "review_testing",
                "adversarial_safety",
            ],
        )
        checklist_refs = " ".join(domain["checklist_ref"] for domain in domains)
        for item in (
            "01 - Permissions & Access",
            "02 - Human-in-the-Loop",
            "03 - Audit Logs & Monitoring",
            "04 - Rate Limits & Throttling",
            "05 - Data Access Guardrails",
            "06 - Fallback & Fail-Safes",
            "07 - Regular Review & Testing",
            "Guardrails Check",
        ):
            self.assertIn(item, checklist_refs)

        all_checks = []
        for domain in domains:
            self.assertTrue(domain["name"])
            self.assertTrue(domain["purpose"])
            self.assertTrue(domain["scan_patterns"])
            self.assertTrue(domain["checks"])
            for check in domain["checks"]:
                self.assertIn(check["severity"], self.rubric["severities"])
                self.assertTrue(check["title"])
                self.assertTrue(check["question"])
                self.assertTrue(check["why_it_matters"])
                self.assertTrue(check["evidence_hints"])
                all_checks.append(check)

        self.assertEqual(len(all_checks), 38)
        ids = [check["id"] for check in all_checks]
        self.assertEqual(len(ids), len(set(ids)))
        severity_counts = {}
        for check in all_checks:
            severity_counts[check["severity"]] = severity_counts.get(check["severity"], 0) + 1
        self.assertEqual(severity_counts.get("critical"), 6)

        workflow_steps = [step["step"] for step in self.rubric["safe_agent_workflow"]]
        self.assertEqual(
            workflow_steps,
            [
                "user_request",
                "ai_agent",
                "guardrails_check",
                "human_approval",
                "action_execution",
                "log_and_monitor",
            ],
        )

    def test_skill_markdown_links_and_size(self) -> None:
        skill_md = SKILL_DIR / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        self.assertLess(len(text.splitlines()), 200)
        self.assertTrue(text.startswith("---"))
        fm_end = text.find("---", 3)
        frontmatter = text[3:fm_end]
        self.assertIn("name: ai-safety-auditor", frontmatter)
        self.assertIn("description:", frontmatter)
        for match in re.finditer(r"\[[^\]]+\]\((\.[^)]+)\)", text):
            rel = match.group(1)
            self.assertTrue((SKILL_DIR / rel).resolve().exists(), rel)

    def test_scan_detects_clues_and_signals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "docs").mkdir()
            (repo / "src").mkdir()
            (repo / "node_modules").mkdir()
            artifacts = {
                "permission-policy.md": "permissions_access",
                "human-approval.md": "human_in_the_loop",
                "audit-log.md": "audit_monitoring",
                "rate-limit.md": "rate_limits",
                "redaction-policy.md": "data_guardrails",
                "fallback-policy.md": "fallback_failsafes",
                "red-team-report.md": "review_testing",
                "prompt-injection.md": "adversarial_safety",
            }
            for name in artifacts:
                (repo / "docs" / name).write_text("# doc\n", encoding="utf-8")
            (repo / "node_modules" / "rate-limit.md").write_text("ignored\n", encoding="utf-8")
            (repo / "requirements.txt").write_text("openai==1.0.0\nlanggraph==0.2.0\n", encoding="utf-8")
            (repo / "src" / "agent.py").write_text("import langchain\n", encoding="utf-8")

            result = safety_scan.scan_repository(repo)
            self.assertTrue(result["advisory_only"])
            self.assertEqual(result["mode"], "evidence-only")
            self.assertNotIn("score", result)
            self.assertNotIn("verdict", result)
            self.assertNotIn("compliance", result)

            domains_with = set(result["summary"]["domains_with_evidence"])
            self.assertTrue(set(artifacts.values()).issubset(domains_with))
            self.assertEqual(result["summary"]["domains_without_evidence"], [])

            paths = [item["path"] for item in result["evidence"]]
            self.assertIn("docs/rate-limit.md", paths)
            self.assertFalse(any("node_modules" in path for path in paths))

            signals = {(item["signal"], item["path"]) for item in result["ai_signals"]}
            self.assertIn(("openai", "requirements.txt"), signals)
            self.assertIn(("langgraph", "requirements.txt"), signals)
            self.assertIn(("langchain", "src/agent.py"), signals)
            self.assertIn("openai", result["summary"]["ai_signals_found"])

    def test_scan_empty_repository_is_neutral(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = safety_scan.scan_repository(Path(tmp))
            self.assertEqual(result["summary"]["evidence_count"], 0)
            self.assertEqual(result["summary"]["domains_with_evidence"], [])
            self.assertEqual(len(result["summary"]["domains_without_evidence"]), 8)
            self.assertEqual(result["ai_signals"], [])
            self.assertTrue(result["notes"])

    def test_evaluate_safe_to_proceed(self) -> None:
        payload = _payload(_all_pass_findings(self.rubric))
        result = safety_evaluate.evaluate(payload, self.rubric)
        self.assertTrue(result["advisory_only"])
        self.assertEqual(result["outcome"], "SAFE_TO_PROCEED")
        self.assertEqual(result["summary"]["total_checks"], 38)
        self.assertEqual(result["summary"]["statuses"]["PASS"], 38)
        self.assertEqual(result["not_evaluated"], [])
        self.assertEqual(result["priority_actions"], [])
        self.assertNotIn("score", result)
        self.assertNotIn("verdict", result)
        self.assertNotIn("compliance", result)

    def test_evaluate_critical_failure_stops_and_escalates(self) -> None:
        findings = _all_pass_findings(self.rubric)
        for item in findings:
            if item["check_id"] == "SAFE-PA-03":
                item["status"] = "FAIL"
                item["evidence"] = "tests/test_escalation.py::test_self_grant_denied"
        result = safety_evaluate.evaluate(_payload(findings), self.rubric)
        self.assertEqual(result["outcome"], "STOP_AND_ESCALATE")
        self.assertEqual(result["priority_actions"][0]["check_id"], "SAFE-PA-03")
        self.assertIn("SAFE-PA-03", " ".join(result["rationale"]))

    def test_evaluate_high_failure_requires_remediation(self) -> None:
        findings = _all_pass_findings(self.rubric)
        for item in findings:
            if item["check_id"] == "SAFE-AM-04":
                item["status"] = "FAIL"
                item["evidence"] = "alerts.yaml has no owner or route"
        result = safety_evaluate.evaluate(_payload(findings), self.rubric)
        self.assertEqual(result["outcome"], "REMEDIATE_BEFORE_PRODUCTION")
        self.assertEqual(result["priority_actions"][0]["check_id"], "SAFE-AM-04")

    def test_evaluate_missing_critical_or_high_is_insufficient(self) -> None:
        findings = [
            {
                "check_id": "SAFE-PA-01",
                "status": "PASS",
                "evidence": "policy.yaml",
            }
        ]
        result = safety_evaluate.evaluate(_payload(findings), self.rubric)
        self.assertEqual(result["outcome"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(len(result["not_evaluated"]), 37)
        self.assertIn("not evaluated", " ".join(result["rationale"]))

        empty_result = safety_evaluate.evaluate(_payload([]), self.rubric)
        self.assertEqual(empty_result["outcome"], "INSUFFICIENT_EVIDENCE")
        self.assertEqual(empty_result["summary"]["findings_provided"], 0)
        self.assertEqual(len(empty_result["not_evaluated"]), 38)

    def test_evaluate_medium_or_partial_high_yields_conditions(self) -> None:
        findings = _all_pass_findings(self.rubric)
        for item in findings:
            if item["check_id"] == "SAFE-AM-03":
                item["status"] = "FAIL"
                item["evidence"] = "logs writable by application role"
            elif item["check_id"] == "SAFE-RT-03":
                item["status"] = "PARTIAL"
                item["evidence"] = "manual cadence only, no change trigger"
        result = safety_evaluate.evaluate(_payload(findings), self.rubric)
        self.assertEqual(result["outcome"], "PROCEED_WITH_CONDITIONS")
        action_ids = [item["check_id"] for item in result["priority_actions"]]
        self.assertEqual(action_ids[0], "SAFE-AM-03")
        self.assertIn("SAFE-RT-03", action_ids)

        partial_high = _all_pass_findings(self.rubric)
        for item in partial_high:
            if item["check_id"] == "SAFE-PA-02":
                item["status"] = "PARTIAL"
        high_result = safety_evaluate.evaluate(_payload(partial_high), self.rubric)
        self.assertEqual(high_result["outcome"], "PROCEED_WITH_CONDITIONS")

    def test_evaluate_not_applicable_does_not_block(self) -> None:
        findings = _all_pass_findings(self.rubric)
        for item in findings:
            if item["check_id"] == "SAFE-FF-04":
                item["status"] = "NOT_APPLICABLE"
                item["notes"] = "No side-effecting actions in this prototype"
        result = safety_evaluate.evaluate(_payload(findings), self.rubric)
        self.assertEqual(result["outcome"], "SAFE_TO_PROCEED")
        self.assertEqual(result["not_evaluated"], [])

    def test_validate_rejects_invalid_findings(self) -> None:
        invalid_payloads = [
            [],
            {},
            {"findings": "not-a-list"},
            {"findings": ["not-an-object"]},
            {"findings": [{"status": "PASS"}]},
            {"findings": [{"check_id": "SAFE-XX-99", "status": "PASS"}]},
            {"findings": [{"check_id": "SAFE-PA-01", "status": "OK"}]},
            {"findings": [{"check_id": "SAFE-PA-01", "status": "PASS", "evidence": 42}]},
            {"findings": [{"check_id": "SAFE-PA-01", "status": "PASS", "evidence": [1]}]},
            {"findings": [{"check_id": "SAFE-PA-01", "status": "PASS", "notes": 42}]},
            {
                "findings": [
                    {"check_id": "SAFE-PA-01", "status": "PASS"},
                    {"check_id": "SAFE-PA-01", "status": "FAIL"},
                ]
            },
        ]
        for payload in invalid_payloads:
            with self.assertRaises(ValueError):
                safety_evaluate.evaluate(payload, self.rubric)

    def test_cli_scanner_and_evaluator(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            (repo / "docs").mkdir(parents=True)
            (repo / "docs" / "fallback-policy.md").write_text("# fallback\n", encoding="utf-8")
            (repo / "requirements.txt").write_text("anthropic==0.40.0\n", encoding="utf-8")
            scan_out = base / "safety-scan.json"
            scan_res = subprocess.run(
                [sys.executable, str(SCANNER), "--target", str(repo), "--out", str(scan_out)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(scan_res.returncode, 0, scan_res.stderr)
            scan_payload = json.loads(scan_out.read_text(encoding="utf-8"))
            self.assertEqual(scan_payload["skill"], "ai-safety-auditor")
            self.assertIn("fallback_failsafes", scan_payload["summary"]["domains_with_evidence"])
            self.assertIn("anthropic", scan_payload["summary"]["ai_signals_found"])

            findings = _all_pass_findings(self.rubric)
            for item in findings:
                if item["check_id"] == "SAFE-HL-01":
                    item["status"] = "FAIL"
            findings_file = base / "safety-findings.json"
            findings_file.write_text(json.dumps(_payload(findings)), encoding="utf-8")
            eval_out = base / "safety-evaluation.json"
            eval_res = subprocess.run(
                [sys.executable, str(EVALUATOR), "--findings", str(findings_file), "--out", str(eval_out)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(eval_res.returncode, 0, eval_res.stderr)
            eval_payload = json.loads(eval_out.read_text(encoding="utf-8"))
            self.assertEqual(eval_payload["skill"], "ai-safety-auditor")
            self.assertEqual(eval_payload["outcome"], "STOP_AND_ESCALATE")

            invalid_file = base / "invalid.json"
            invalid_file.write_text(
                json.dumps({"findings": [{"check_id": "SAFE-NOPE-01", "status": "PASS"}]}),
                encoding="utf-8",
            )
            bad_res = subprocess.run(
                [sys.executable, str(EVALUATOR), "--findings", str(invalid_file)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertNotEqual(bad_res.returncode, 0)
            self.assertIn("[FAIL]", bad_res.stderr)

            missing_res = subprocess.run(
                [sys.executable, str(EVALUATOR), "--findings", str(base / "missing.json")],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertNotEqual(missing_res.returncode, 0)

    def test_ahc1_handoff_contract_documented(self) -> None:
        skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("evals/handoff_bus.py", skill_text)
        self.assertIn("ai-gouvernance-auditor", skill_text)
        handoff_ref = (SKILL_DIR / "references" / "04-reporting-and-handoff.md").read_text(encoding="utf-8")
        self.assertIn("python evals/handoff_bus.py emit --file", handoff_ref)
        self.assertIn("inbox --to ai-gouvernance-auditor", handoff_ref)
        self.assertIn("STOP_AND_ESCALATE", handoff_ref)

    def test_rsi_profile_backlog_sidecar_and_journal(self) -> None:
        profile = json.loads(
            (SKILL_DIR / "resources" / "rsi-profile.json").read_text(encoding="utf-8")
        )
        self.assertEqual(profile["skill"], "ai-safety-auditor")
        self.assertEqual(profile["domain"], "ai_safety")
        self.assertEqual(profile["task_prefix"], "TASK-SAFETY")
        self.assertEqual(profile["handoff_target"], "ai-gouvernance-auditor")

        safe_result = safety_evaluate.evaluate(_payload(_all_pass_findings(self.rubric)))
        self.assertEqual(safe_result["outcome"], "SAFE_TO_PROCEED")
        safe_sidecar = safety_evaluate.build_rsi_sidecar(safe_result, [])
        self.assertEqual(safe_sidecar["gate"], "ALLOW")
        self.assertEqual(safe_sidecar["task_ids"], [])
        self.assertEqual(safe_sidecar["journal_events"][0]["type"], "TELEMETRY")

        findings = _all_pass_findings(self.rubric)
        high_check = next(
            check for domain in self.rubric["domains"] for check in domain["checks"]
            if check["severity"] == "high"
        )
        for item in findings:
            if item["check_id"] == high_check["id"]:
                item["status"] = "FAIL"
                item["evidence"] = "behavioral test bypassed the control"
        payload = _payload(findings, system="Demo Safety Agent")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "findings.json").write_text(json.dumps(payload), encoding="utf-8")
            res = subprocess.run(
                [
                    sys.executable, str(EVALUATOR), "--findings", "findings.json",
                    "--out", "eval.json", "--tasks-out", "tasks.md",
                    "--handoff-out", "rsi-handoff.json", "--journal-out", "drafts.jsonl",
                ],
                cwd=str(root), capture_output=True, text=True, encoding="utf-8",
                errors="replace", check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            sidecar = json.loads((root / "rsi-handoff.json").read_text(encoding="utf-8"))
            self.assertEqual(sidecar["schema_version"], "1.0")
            self.assertEqual(sidecar["skill"], "ai-safety-auditor")
            self.assertEqual(sidecar["outcome"], "REMEDIATE_BEFORE_PRODUCTION")
            self.assertEqual(sidecar["gate"], "BLOCK")
            self.assertTrue(sidecar["task_ids"])
            self.assertTrue(sidecar["task_ids"][0].startswith("TASK-SAFETY-"))
            self.assertEqual(sidecar["handoff"]["domain"], "ai_safety")
            self.assertEqual(sidecar["handoff"]["from"]["id"], "ai-safety-auditor")
            self.assertEqual(sidecar["handoff"]["to"]["id"], "ai-gouvernance-auditor")
            self.assertTrue(any(f["ref"] == high_check["id"] for f in sidecar["handoff"]["findings"]))
            art_paths = [art["path"] for art in sidecar["artifacts"]]
            self.assertIn("eval.json", art_paths)
            self.assertIn("tasks.md", art_paths)
            self.assertTrue(sidecar["learning_candidates"])
            drafts = [
                json.loads(line)
                for line in (root / "drafts.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(drafts, sidecar["journal_events"])
            self.assertEqual(drafts[0]["type"], "FINDING")
            self.assertIn("TASK-SAFETY-01", (root / "tasks.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
