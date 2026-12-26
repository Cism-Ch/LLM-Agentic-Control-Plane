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

import governance_backlog  # noqa: E402
import governance_scan  # noqa: E402

SCANNER = SKILL_DIR / "scripts" / "governance_scan.py"
BACKLOG = SKILL_DIR / "scripts" / "governance_backlog.py"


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

    def test_rsi_profile_observations_backlog_sidecar_and_journal(self) -> None:
        profile = json.loads(
            (SKILL_DIR / "resources" / "rsi-profile.json").read_text(encoding="utf-8")
        )
        self.assertEqual(profile["skill"], "ai-gouvernance-auditor")
        self.assertEqual(profile["domain"], "ai_governance")
        self.assertEqual(profile["task_prefix"], "TASK-GOV")
        self.assertTrue(all(profile["capabilities"].values()))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            observations = {
                "target": "demo-ai-system",
                "observations": [
                    {
                        "domain": "inventory",
                        "status": "PRESENT",
                        "evidence": "docs/ai-inventory.md",
                        "rationale": "Inventory exists and names an owner.",
                    },
                    {
                        "domain": "human_oversight",
                        "status": "ABSENT",
                        "branch": "controls",
                        "rationale": "No approval gate before high-impact actions.",
                    },
                    {
                        "domain": "monitoring_audit",
                        "status": "TO_VERIFY",
                        "evidence": ["logs/audit.jsonl"],
                        "rationale": "Logs exist but retention is unconfirmed.",
                    },
                ],
            }
            (root / "observations.json").write_text(json.dumps(observations), encoding="utf-8")
            res = subprocess.run(
                [
                    sys.executable, str(BACKLOG), "--observations", "observations.json",
                    "--out", "summary.json", "--tasks-out", "tasks.md",
                    "--handoff-out", "rsi-handoff.json", "--journal-out", "drafts.jsonl",
                ],
                cwd=str(root), capture_output=True, text=True, encoding="utf-8",
                errors="replace", check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            summary = json.loads((root / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["gate"], "WARN")
            self.assertEqual(summary["outcome"], "GAPS_FOUND")
            self.assertEqual(summary["summary"]["absent"], 1)
            self.assertEqual(summary["summary"]["to_verify"], 1)

            sidecar = json.loads((root / "rsi-handoff.json").read_text(encoding="utf-8"))
            self.assertEqual(sidecar["schema_version"], "1.0")
            self.assertEqual(sidecar["skill"], "ai-gouvernance-auditor")
            self.assertEqual(sidecar["gate"], "WARN")
            self.assertEqual(sidecar["task_ids"], ["TASK-GOV-01"])
            self.assertEqual(sidecar["handoff"]["domain"], "ai_governance")
            self.assertEqual(sidecar["handoff"]["from"]["id"], "ai-gouvernance-auditor")
            self.assertEqual(sidecar["handoff"]["to"]["id"], "lead")
            refs = {f["ref"] for f in sidecar["handoff"]["findings"]}
            self.assertIn("human_oversight:ABSENT", refs)
            self.assertIn("monitoring_audit:TO_VERIFY", refs)
            art_paths = [art["path"] for art in sidecar["artifacts"]]
            self.assertIn("summary.json", art_paths)
            self.assertIn("tasks.md", art_paths)
            self.assertTrue(sidecar["learning_candidates"])
            drafts = [
                json.loads(line)
                for line in (root / "drafts.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
            self.assertEqual(drafts, sidecar["journal_events"])
            self.assertEqual(drafts[0]["type"], "FINDING")
            tasks_text = (root / "tasks.md").read_text(encoding="utf-8")
            self.assertIn("TASK-GOV-01", tasks_text)
            self.assertIn("Human Oversight", tasks_text)

            # All-present observations yield ALLOW and no backlog items.
            ok_payload = {
                "target": "demo-ai-system",
                "observations": [{"domain": "inventory", "status": "PRESENT"}],
            }
            ok_data = governance_backlog.build_result(
                ok_payload,
                governance_backlog.validate_observations(ok_payload, self.catalog),
                [],
            )
            self.assertEqual(ok_data["gate"], "ALLOW")
            self.assertEqual(ok_data["outcome"], "OBSERVATIONS_RECORDED")

            # Invalid domain/status are rejected without writing outputs.
            invalid = {
                "target": "demo",
                "observations": [{"domain": "not-a-domain", "status": "ABSENT"}],
            }
            (root / "invalid.json").write_text(json.dumps(invalid), encoding="utf-8")
            bad = subprocess.run(
                [sys.executable, str(BACKLOG), "--observations", "invalid.json"],
                cwd=str(root), capture_output=True, text=True, encoding="utf-8",
                errors="replace", check=False,
            )
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn("[FAIL]", bad.stderr)
            with self.assertRaises(ValueError):
                governance_backlog.validate_observations(
                    {"observations": [{"domain": "inventory", "status": "BOGUS"}]},
                    self.catalog,
                )


if __name__ == "__main__":
    unittest.main()
