#!/usr/bin/env python3
"""Unit tests for modern-web-audit-gate validation, scanning, scoring, history, and reporting (pure ASCII)."""

import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import audit_history  # noqa: E402
import audit_score  # noqa: E402
import report_builder  # noqa: E402
import static_audit  # noqa: E402
import validate_skill  # noqa: E402


class TestWebsiteAuditSkill(unittest.TestCase):
    """Verify structural integrity, scanning, scoring, history delta, and RSI sprints."""

    def test_skill_structure_valid(self) -> None:
        errors = validate_skill.validate_skill(SKILL_DIR)
        self.assertEqual(errors, [])

    def test_all_pass_scores_100_excellent(self) -> None:
        rubric = audit_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")
        findings = {
            "areas": {
                area["id"]: {c: "PASS" for c in area["checks"]}
                for area in rubric["areas"]
            }
        }
        result = audit_score.compute_audit_score(findings, rubric)
        self.assertEqual(result["overall_score"], 100)
        self.assertEqual(result["rating"], "EXCELLENT")
        self.assertEqual(result["issues"], [])

    def test_partial_coverage_and_accepted_risk(self) -> None:
        rubric = audit_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")
        findings = {
            "areas": {
                "01-technical-seo": {
                    "Crawlability & Indexing": "PASS",
                    "XML Sitemap": "WARN",
                    "Robots.txt": "PASS",
                    "Canonical Tags": "FAIL",
                    "404 Errors": "ACCEPTED_RISK",
                }
            }
        }
        result = audit_score.compute_audit_score(findings, rubric)
        self.assertEqual(result["overall_score"], 62)
        self.assertEqual(result["rating"], "NEEDS IMPROVEMENT")
        self.assertEqual(result["coverage"]["evaluated_checks"], 4)
        self.assertEqual(len(result["issues"]), 2)

    def test_history_delta_and_rsi_sprint_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            hist_file = tmp_path / "audit_history.json"
            rubric = audit_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")

            run1 = {
                "areas": {
                    "01-technical-seo": {
                        "Robots.txt": "FAIL",
                        "XML Sitemap": "PASS",
                    }
                }
            }
            s1 = audit_score.compute_audit_score(run1, rubric)
            audit_history.record_run(hist_file, "https://Example.com/", s1["overall_score"], s1["rating"], run1)

            run2 = {
                "areas": {
                    "01-technical-seo": {
                        "Robots.txt": "PASS",
                        "XML Sitemap": "FAIL",
                    },
                    "08-security": {
                        "SSL Certificate": "ACCEPTED_RISK",
                    },
                }
            }
            s2 = audit_score.compute_audit_score(run2, rubric)
            hist = audit_history.load_history(hist_file)
            delta = audit_history.compute_delta("https://example.com", s2["overall_score"], run2, hist)

            self.assertIsNotNone(delta)
            assert delta is not None
            self.assertEqual(delta["fixed"], ["01-technical-seo::Robots.txt"])
            self.assertEqual(delta["regressed"], ["01-technical-seo::XML Sitemap"])
            self.assertEqual(delta["accepted_risk"], ["08-security::SSL Certificate"])

            md = report_builder.build_markdown_report(
                s2, "https://example.com", "Full 10-Area Audit", "Live Browser", delta=delta
            )
            self.assertIn("Delta vs Previous Audit", md)
            self.assertIn("Targeted Remediation Plan", md)
            self.assertIn("Sprint Audit-02: P1/P2 Domain Optimizations", md)
            self.assertIn("TASK-WEB-01", md)

    def test_static_scanner_and_report_builder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            site_dir = Path(tmp)
            (site_dir / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
            (site_dir / "index.html").write_text(
                '<html><head><title>Demo</title><meta name="viewport" content="width=device-width, initial-scale=1">'
                '<meta name="description" content="Demo site"></head>'
                '<body><img src="hero.webp" alt="Hero"></body></html>',
                encoding="utf-8",
            )
            findings = static_audit.scan_website_project(site_dir)
            self.assertEqual(findings["areas"]["01-technical-seo"]["Robots.txt"], "PASS")
            self.assertEqual(findings["areas"]["01-technical-seo"]["XML Sitemap"], "FAIL")

            rubric = audit_score.load_rubric(SKILL_DIR / "resources" / "rubric.json")
            score_data = audit_score.compute_audit_score(findings, rubric)
            md = report_builder.build_markdown_report(score_data, "demo", "Full 10-Area Audit", "Codebase Static")
            self.assertIn("# Website Audit Report", md)
            self.assertIn("TASK-WEB-01", md)

    def test_ahc1_backlog_handoff_documented(self) -> None:
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("evals/handoff_bus.py", text)
        self.assertIn("TASK-WEB-XX", text)
        self.assertIn('type: "backlog"', text)
        self.assertIn('"id": "modern-web-audit-gate"', text)


if __name__ == "__main__":
    unittest.main()
