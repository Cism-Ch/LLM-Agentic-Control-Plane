#!/usr/bin/env python3
"""Unit tests for repo-readiness scanner, scorer, and report builder (pure ASCII)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import readiness_score  # noqa: E402
import repo_scanner  # noqa: E402
import report_builder  # noqa: E402


class TestGithubRepoReady(unittest.TestCase):
    """Verify optional exclusions, blocking health pillars, and scanner."""

    def test_optional_not_applicable_and_non_blocking_extra_credit(self) -> None:
        rubric = readiness_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")
        launch = {}
        for item in rubric["launch_checklist"]:
            launch[item["id"]] = "NOT_APPLICABLE" if item["optional"] else "PASS"

        pillars = {
            p["id"]: {c: "PASS" for c in p["checks"]}
            for p in rubric["repo_health_pillars"]
        }
        extra = {item["id"]: "FAIL" for item in rubric["extra_credit"]["items"]}

        result = readiness_score.compute_readiness(
            {
                "launch_checklist": launch,
                "repo_health_pillars": pillars,
                "extra_credit": extra,
            },
            rubric,
        )
        self.assertEqual(result["readiness_score"], 100)
        self.assertEqual(result["verdict"], "READY")
        self.assertFalse(result["blocked"])
        self.assertEqual(result["coverage"]["evaluated_launch_items"], 10)
        self.assertEqual(result["extra_credit"]["passed"], 0)

    def test_security_pillar_failure_blocks_even_with_high_readiness(self) -> None:
        rubric = readiness_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")
        launch = {item["id"]: "PASS" for item in rubric["launch_checklist"]}
        pillars = {
            p["id"]: {c: "PASS" for c in p["checks"]}
            for p in rubric["repo_health_pillars"]
        }
        pillars["security"]["Zero Tracked .env or Secret Leaks"] = "FAIL"

        result = readiness_score.compute_readiness(
            {"launch_checklist": launch, "repo_health_pillars": pillars},
            rubric,
        )
        self.assertEqual(result["readiness_score"], 100)
        self.assertTrue(result["blocked"])
        self.assertEqual(result["verdict"], "BLOCKED")
        self.assertTrue(any("Security" in r for r in result["blocking_reasons"]))

    def test_repo_scanner_and_report_builder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / ".gitignore").write_text(".env\n", encoding="utf-8")
            (repo / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (repo / "requirements.txt").write_text("fastapi==0.115.0\n", encoding="utf-8")
            (repo / "README.md").write_text(
                "# Demo\n\n![License](https://img.shields.io/badge/license-MIT-blue)\n\n"
                "## Installation\n\n`pip install -r requirements.txt`\n\n"
                "## Tech Stack\n\n- Python\n- FastAPI\n\n"
                + "\n".join(f"Line {i}" for i in range(10)),
                encoding="utf-8",
            )
            subprocess.run(["git", "init"], cwd=str(repo), capture_output=True, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=str(repo), check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=str(repo), check=True)
            subprocess.run(["git", "add", "."], cwd=str(repo), check=True)
            subprocess.run(["git", "commit", "-m", "feat: initial commit"], cwd=str(repo), capture_output=True, check=True)

            findings = repo_scanner.scan_repository(repo, non_visual=True)
            self.assertEqual(findings["launch_checklist"]["02-screenshots-added"], "NOT_APPLICABLE")
            self.assertEqual(findings["launch_checklist"]["11-tech-stack-documented"], "PASS")
            self.assertEqual(findings["launch_checklist"]["12-badges-configured"], "PASS")
            self.assertEqual(findings["launch_checklist"]["09-good-commit-messages"], "PASS")

            rubric = readiness_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")
            score_data = readiness_score.compute_readiness(findings, rubric)
            md = report_builder.build_markdown_report(score_data, "demo-repo", "Full Launch Readiness")
            self.assertIn("# GitHub Launch Readiness Report", md)
            self.assertIn("TASK-GH-01", md)

    def test_ahc1_backlog_handoff_documented(self) -> None:
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("evals/handoff_bus.py", text)
        self.assertIn("TASK-GH-XX", text)
        self.assertIn('type: "backlog"', text)
        self.assertIn('"id": "repo-readiness"', text)

    def test_rsi_profile_sidecar_and_journal_outputs(self) -> None:
        profile = json.loads(
            (SKILL_DIR / "resources" / "rsi-profile.json").read_text(encoding="utf-8")
        )
        self.assertEqual(profile["skill"], "repo-readiness")
        self.assertEqual(profile["domain"], "repo_readiness")
        self.assertEqual(profile["task_prefix"], "TASK-GH")
        self.assertTrue(all(profile["capabilities"].values()))

        rubric = readiness_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")
        launch = {
            item["id"]: ("NOT_APPLICABLE" if item["optional"] else "PASS")
            for item in rubric["launch_checklist"]
        }
        pillars = {}
        for pillar in rubric["repo_health_pillars"]:
            pillars[pillar["id"]] = {c: "PASS" for c in pillar["checks"]}
        security_checks = pillars["security"]
        first_check = next(iter(security_checks))
        security_checks[first_check] = "FAIL"
        extra = {item["id"]: "PASS" for item in rubric["extra_credit"]["items"]}
        findings = {
            "launch_checklist": launch,
            "repo_health_pillars": pillars,
            "extra_credit": extra,
        }
        score_data = readiness_score.compute_readiness(findings, rubric)
        self.assertTrue(score_data["blocked"])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "findings.json").write_text(json.dumps(findings), encoding="utf-8")
            runner = SKILL_DIR / "scripts" / "report_builder.py"
            res = subprocess.run(
                [
                    sys.executable, str(runner), "--findings", "findings.json", "--target", "demo-repo",
                    "--tasks-out", "tasks.md", "--out", "report.md",
                    "--handoff-out", "rsi-handoff.json", "--journal-out", "drafts.jsonl",
                ],
                cwd=str(root), capture_output=True, text=True, check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            sidecar = json.loads((root / "rsi-handoff.json").read_text(encoding="utf-8"))
            self.assertEqual(sidecar["schema_version"], "1.0")
            self.assertEqual(sidecar["skill"], "repo-readiness")
            self.assertEqual(sidecar["gate"], "BLOCK")
            self.assertIn("TASK-GH-01", sidecar["task_ids"])
            self.assertEqual(sidecar["handoff"]["domain"], "repo_readiness")
            self.assertEqual(sidecar["handoff"]["from"]["id"], "repo-readiness")
            art_paths = [art["path"] for art in sidecar["artifacts"]]
            self.assertIn("tasks.md", art_paths)
            self.assertIn("report.md", art_paths)
            self.assertEqual(len(sidecar["journal_events"]), 1)
            drafts = [
                json.loads(line)
                for line in (root / "drafts.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(drafts, sidecar["journal_events"])
            self.assertEqual(drafts[0]["type"], "FINDING")
            self.assertIn("TASK-GH-01", (root / "tasks.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
