#!/usr/bin/env python3
"""Unit tests for doc-drift-gate (pure ASCII, stdlib only)."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))

import doc_drift_gate as gate  # noqa: E402


class TestDocDriftGate(unittest.TestCase):
    def test_clean_repo_allows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            specs = root / "docs" / "specs"
            specs.mkdir(parents=True)
            (specs / "README.md").write_text("# Specs\n- [PRD](PRD.md)\n", encoding="utf-8")
            (specs / "PRD.md").write_text("# PRD\nShort spec.\n", encoding="utf-8")
            (root / "README.md").write_text("# App\nSee [specs](docs/specs/README.md).\n", encoding="utf-8")
            report = gate.evaluate_repo(root)
            self.assertEqual(report["gate"], "ALLOW")
            self.assertEqual(report["findings"], [])

    def test_detects_drift_and_honors_no_doc_impact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            specs = root / "docs" / "specs"
            specs.mkdir(parents=True)
            (specs / "BACKEND_SCHEMA.md").write_text("# Schema\n", encoding="utf-8")
            (specs / "README.md").write_text("# Specs\n- [Schema](BACKEND_SCHEMA.md)\n", encoding="utf-8")

            report = gate.evaluate_repo(root, changed_files=["prisma/schema.prisma"])
            self.assertEqual(report["gate"], "WARN")
            self.assertTrue(any(f["rule_id"] == "DOC-DRIFT-MAP-DB" for f in report["findings"]))

            override = gate.evaluate_repo(
                root,
                changed_files=["prisma/schema.prisma"],
                no_doc_impact="Formatting comment only",
            )
            self.assertEqual(override["gate"], "ALLOW")

    def test_detects_broken_link_orphan_and_bloat(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            specs = root / "docs" / "specs"
            specs.mkdir(parents=True)
            (specs / "README.md").write_text("# Specs\n", encoding="utf-8")
            (specs / "ORPHAN.md").write_text("# Orphan\n", encoding="utf-8")
            (root / "README.md").write_text("# App\n[Missing](docs/missing.md)\n", encoding="utf-8")
            (root / "docs" / "TASKS.md").write_text("line\n" * 260, encoding="utf-8")

            report = gate.evaluate_repo(root)
            ids = {f["rule_id"] for f in report["findings"]}
            self.assertIn("DOC-LINK-01", ids)
            self.assertIn("DOC-ORPHAN-01", ids)
            self.assertIn("DOC-BLOAT-TASKS", ids)
            self.assertEqual(report["gate"], "BLOCK")

            sidecar = gate.build_rsi_sidecar(report, [])
            self.assertEqual(sidecar["skill"], "doc-drift-gate")
            self.assertEqual(sidecar["handoff"]["gate"], "BLOCK")
            self.assertGreaterEqual(len(sidecar["task_ids"]), 3)


if __name__ == "__main__":
    unittest.main()
