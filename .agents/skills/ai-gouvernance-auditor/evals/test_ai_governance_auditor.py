#!/usr/bin/env python3
"""Unit tests for ai-gouvernance-auditor catalog, scanner, and advisory output (pure ASCII)."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import governance_scan  # noqa: E402

SCANNER = SKILL_DIR / "scripts" / "governance_scan.py"


class TestAiGouvernanceAuditer(unittest.TestCase):
    """Verify catalog integrity, evidence collection, and advisory boundaries."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = governance_scan.load_catalog()

    def test_catalog_is_advisory_and_structured(self) -> None:
        self.assertEqual(self.catalog["skill_name"], "ai-gouvernance-auditor")
        self.assertTrue(self.catalog["advisory_only"])
        self.assertEqual(self.catalog["jurisdictions"], ["EU", "US", "UK"])
        self.assertEqual(
            self.catalog["observation_statuses"],
            ["PRESENT", "ABSENT", "TO_VERIFY", "NOT_APPLICABLE"],
        )
        self.assertEqual(
            self.catalog["applicability_levels"],
            ["APPLIES", "LIKELY", "UNKNOWN", "NOT_APPLICABLE"],
        )

        branch_ids = {branch["id"] for branch in self.catalog["branches"]}
        self.assertEqual(
            branch_ids,
            {"regulation", "standards", "roles", "controls", "strategy"},
        )
        for branch in self.catalog["branches"]:
            self.assertTrue((SKILL_DIR / branch["reference"]).exists(), branch["reference"])

        domains = self.catalog["control_domains"]
        self.assertEqual(len(domains), 12)
        ids = [domain["id"] for domain in domains]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn("ai_safety", ids)
        for domain in domains:
            self.assertTrue(domain["name"])
            self.assertTrue(domain["purpose"])
            self.assertTrue(domain["scan_patterns"])
            self.assertTrue(domain["questions"])
            self.assertTrue(domain["evidence_hints"])

    def test_skill_markdown_links_and_size(self) -> None:
        skill_md = SKILL_DIR / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        self.assertLess(len(text.splitlines()), 200)
        self.assertTrue(text.startswith("---"))
        fm_end = text.find("---", 3)
        frontmatter = text[3:fm_end]
        self.assertIn("name: ai-gouvernance-auditor", frontmatter)
        self.assertIn("description:", frontmatter)
        for match in re.finditer(r"\[[^\]]+\]\((\./[^)]+)\)", text):
            rel = match.group(1)
            self.assertTrue((SKILL_DIR / rel).resolve().exists(), rel)

    def test_scan_detects_evidence_and_signals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            (repo / "docs").mkdir()
            (repo / "src").mkdir()
            (repo / "node_modules").mkdir()
            (repo / "docs" / "ai-inventory.md").write_text("# Inventory\n", encoding="utf-8")
            (repo / "docs" / "risk-assessment.md").write_text("# Risk\n", encoding="utf-8")
            (repo / "docs" / "ai-policy.md").write_text("# Policy\n", encoding="utf-8")
            (repo / "docs" / "agent-threat-model.md").write_text("# Threats\n", encoding="utf-8")
            (repo / "node_modules" / "ai-registry.md").write_text("ignored\n", encoding="utf-8")
            (repo / "requirements.txt").write_text("openai==1.0.0\nlangfuse==2.0.0\n", encoding="utf-8")
            (repo / "src" / "agent.py").write_text("import openai\n", encoding="utf-8")

            result = governance_scan.scan_repository(repo)
            self.assertTrue(result["advisory_only"])
            self.assertEqual(result["mode"], "evidence-only")
            self.assertNotIn("score", result)
            self.assertNotIn("verdict", result)
            self.assertNotIn("compliance", result)

            domains_with = set(result["summary"]["domains_with_evidence"])
            self.assertTrue(
                {"inventory", "risk_assessment", "policies_training", "agent_controls"}.issubset(
                    domains_with
                )
            )
            self.assertIn("change_management", result["summary"]["domains_without_evidence"])
            self.assertNotIn("data_controls", domains_with)

            paths = [item["path"] for item in result["evidence"]]
            self.assertIn("docs/ai-inventory.md", paths)
            self.assertFalse(any("node_modules" in path for path in paths))

            signals = {(item["signal"], item["path"]) for item in result["ai_signals"]}
            self.assertIn(("openai", "requirements.txt"), signals)
            self.assertIn(("langfuse", "requirements.txt"), signals)
            self.assertIn(("openai", "src/agent.py"), signals)
            self.assertIn("openai", result["summary"]["ai_signals_found"])

    def test_scan_empty_repository_is_neutral(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = governance_scan.scan_repository(Path(tmp))
            self.assertEqual(result["summary"]["evidence_count"], 0)
            self.assertEqual(result["summary"]["domains_with_evidence"], [])
            self.assertEqual(len(result["summary"]["domains_without_evidence"]), 12)
            self.assertEqual(result["ai_signals"], [])
            self.assertEqual(result["summary"]["ai_signals_found"], [])
            self.assertTrue(result["notes"])

    def test_cli_writes_neutral_json_and_rejects_missing_target(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            (repo / "docs").mkdir()
            (repo / "docs" / "ai-inventory.md").write_text("# Inventory\n", encoding="utf-8")
            (repo / "requirements.txt").write_text("anthropic==0.40.0\n", encoding="utf-8")
            out = Path(tmp) / "scan.json"

            res = subprocess.run(
                [sys.executable, str(SCANNER), "--target", str(repo), "--out", str(out)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(out.exists())
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["skill"], "ai-gouvernance-auditor")
            self.assertIn("inventory", payload["summary"]["domains_with_evidence"])
            self.assertIn("anthropic", payload["summary"]["ai_signals_found"])

            missing = subprocess.run(
                [sys.executable, str(SCANNER), "--target", str(Path(tmp) / "missing")],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertNotEqual(missing.returncode, 0)

    def test_ahc1_handoff_inbox_contract_documented(self) -> None:
        skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("python evals/handoff_bus.py inbox --to ai-gouvernance-auditor", skill_text)
        self.assertIn("reply <HO-ID>", skill_text)
        controls = (SKILL_DIR / "references" / "04-controls-checklist.md").read_text(encoding="utf-8")
        self.assertIn("python evals/handoff_bus.py inbox --to ai-gouvernance-auditor", controls)


if __name__ == "__main__":
    unittest.main()
