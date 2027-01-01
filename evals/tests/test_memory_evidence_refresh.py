#!/usr/bin/env python3
"""Unit tests for append-only evidence hash refresh in evals/memory_journal.py (pure ASCII)."""

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

EVALS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EVALS_DIR))

import memory_journal  # noqa: E402


class TestMemoryEvidenceRefresh(unittest.TestCase):
    def test_refresh_evidence_supersedes_stale_hash_append_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "README.md"
            doc.write_text("# v1\n", encoding="utf-8")
            sha_v1 = hashlib.sha256(doc.read_bytes()).hexdigest()

            journal = root / "journal.jsonl"
            orig_event = {
                "schema_version": memory_journal.SCHEMA_VERSION,
                "id": "MEM-20270101-0001",
                "created_at": "2027-01-01T10:00:00Z",
                "type": "DECISION",
                "actor": {"kind": "agent", "id": "lead"},
                "title": "Initial README structure",
                "summary": "Documented v1 layout.",
                "rationale": "Baseline docs.",
                "alternatives": [],
                "evidence": [{"path": "README.md", "sha256": sha_v1}],
                "tags": ["docs"],
                "confidence": "HIGH",
                "status": "OPEN",
                "supersedes": None,
                "task_id": None,
                "handoff_id": None,
            }
            journal.write_text(json.dumps(orig_event) + "\n", encoding="utf-8")

            with patch.object(memory_journal, "ROOT_DIR", root), patch.object(
                memory_journal, "JOURNAL_PATH", journal
            ):
                # Valid before edit
                self.assertEqual(memory_journal.validate_journal_path(journal), [])

                # Edit doc -> stale sha256 fails validation
                doc.write_text("# v2 updated\n", encoding="utf-8")
                errs_before = memory_journal.validate_journal_path(journal)
                self.assertEqual(len(errs_before), 1)
                self.assertIn("sha256 does not match", errs_before[0])

                # Refresh appends STATUS event without rewriting line 1
                appended = memory_journal.refresh_evidence(
                    "README.md", reason="Updated README v2", journal_path=journal
                )
                self.assertEqual(len(appended), 1)
                lines = [ln for ln in journal.read_text(encoding="utf-8").splitlines() if ln.strip()]
                self.assertEqual(len(lines), 2)
                self.assertEqual(json.loads(lines[0])["evidence"][0]["sha256"], sha_v1)
                self.assertEqual(json.loads(lines[1])["type"], "STATUS")
                self.assertEqual(json.loads(lines[1])["supersedes"], "MEM-20270101-0001")

                # Validation now passes
                self.assertEqual(memory_journal.validate_journal_path(journal), [])

                # Modifying doc again fails validation again
                doc.write_text("# v3 changed again\n", encoding="utf-8")
                errs_after = memory_journal.validate_journal_path(journal)
                self.assertGreaterEqual(len(errs_after), 1)

                # A second refresh stays append-only and validates cleanly
                appended_again = memory_journal.refresh_evidence(
                    "README.md", reason="Updated README v3", journal_path=journal
                )
                self.assertEqual(len(appended_again), 1)
                lines = [ln for ln in journal.read_text(encoding="utf-8").splitlines() if ln.strip()]
                self.assertEqual(len(lines), 3)
                self.assertEqual(json.loads(lines[0])["evidence"][0]["sha256"], sha_v1)
                self.assertEqual(json.loads(lines[2])["supersedes"], "MEM-20270101-0001")
                self.assertEqual(memory_journal.validate_journal_path(journal), [])


if __name__ == "__main__":
    unittest.main()
