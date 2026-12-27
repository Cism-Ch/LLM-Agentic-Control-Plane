#!/usr/bin/env python3
"""Unit tests for controlled RSI self-capitalization in evals/memory_engine.py (pure ASCII)."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EVALS_DIR))

import memory_engine  # noqa: E402


class TestMemoryAutocap(unittest.TestCase):
    def _seed_module(self, modules_dir: Path, name: str = "pattern_recognition.md") -> Path:
        mod = modules_dir / name
        mod.write_text(
            "<!-- triggers: pattern, eval -->\n"
            "# Pattern Module\n"
            "- **[R-PAT-01] Baseline Rule:** Always validate inputs before processing.\n",
            encoding="utf-8",
        )
        return mod

    def test_capture_explicit_recurrence_and_weakening_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mods = root / "modules"
            mods.mkdir()
            self._seed_module(mods)
            cfile = root / "candidates.json"

            ok, out = memory_engine.capture_candidates(
                title="Enforce strict subprocess lists",
                rule_text="Use list args with shell=False in evals subprocess calls.",
                module="pattern_recognition.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            self.assertTrue(ok)
            self.assertIn("[CAPTURED]", out)

            ok2, out2 = memory_engine.capture_candidates(
                title="Enforce strict subprocess lists",
                rule_text="Use list args with shell=False in evals subprocess calls.",
                module="pattern_recognition.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            self.assertTrue(ok2)
            self.assertIn("[RECURRENCE]", out2)

            bad_ok, bad_out = memory_engine.capture_candidates(
                title="Skip failing check",
                rule_text="Always disable tests when CI is slow.",
                module="pattern_recognition.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            self.assertFalse(bad_ok)
            self.assertIn("[BLOCKED]", bad_out)

    def test_promote_policy_local_vs_global_and_blocked_after_three(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mods = root / "modules"
            mods.mkdir()
            self._seed_module(mods, "pattern_recognition.md")
            self._seed_module(mods, "security_auth.md")
            cfile = root / "candidates.json"

            memory_engine.capture_candidates(
                title="Local recurring fix",
                rule_text="Check encoding explicitly when reading local JSONL files.",
                module="pattern_recognition.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            # Single incident should need approval
            _, out_single = memory_engine.promote_candidates(candidates_file=cfile)
            self.assertIn("[NEEDS-APPROVAL]", out_single)

            # Second recurrence enables auto-promotion for local reversible rule
            memory_engine.capture_candidates(
                title="Local recurring fix",
                rule_text="Check encoding explicitly when reading local JSONL files.",
                module="pattern_recognition.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            _, out_auto = memory_engine.promote_candidates(candidates_file=cfile)
            self.assertIn("[APPROVED]", out_auto)

            # Global security_auth rule requires explicit --approve even with recurrence >= 2
            memory_engine.capture_candidates(
                title="Global auth invariant",
                rule_text="Rotate session signing keys across all deployed regions.",
                module="security_auth.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            memory_engine.capture_candidates(
                title="Global auth invariant",
                rule_text="Rotate session signing keys across all deployed regions.",
                module="security_auth.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            _, out_glob = memory_engine.promote_candidates(candidates_file=cfile)
            self.assertIn("global/non-reversible", out_glob)

            # 3-attempt circuit breaker marks BLOCKED
            data = json.loads(cfile.read_text(encoding="utf-8"))
            for c in data["candidates"]:
                if c["title"] == "Global auth invariant":
                    c["attempts"] = 3
            cfile.write_text(json.dumps(data), encoding="utf-8")
            _, out_blk = memory_engine.promote_candidates(approve=True, candidates_file=cfile)
            self.assertIn("[!] BLOCKED", out_blk)

    def test_apply_rollback_and_consolidate_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mods = root / "modules"
            mods.mkdir()
            mod_path = self._seed_module(mods)
            original = mod_path.read_text(encoding="utf-8")
            cfile = root / "candidates.json"

            memory_engine.capture_candidates(
                title="Pin module line budget",
                rule_text="Keep rule modules concise and split before 80 lines.",
                module="pattern_recognition.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            data = json.loads(cfile.read_text(encoding="utf-8"))
            cid = data["candidates"][0]["id"]
            memory_engine.promote_candidates(cand_id=cid, approve=True, candidates_file=cfile)

            ok_apply, out_apply = memory_engine.apply_approved_candidates(
                cand_id=cid,
                record_journal=False,
                modules_dir=mods,
                candidates_file=cfile,
            )
            self.assertTrue(ok_apply)
            self.assertIn("PROBATION", out_apply)
            self.assertIn("Pin module line budget", mod_path.read_text(encoding="utf-8"))

            # Simulate hit with zero recurrence -> PROVEN
            data = json.loads(cfile.read_text(encoding="utf-8"))
            data["candidates"][0]["hits_since_apply"] = 1
            cfile.write_text(json.dumps(data), encoding="utf-8")
            _, out_cons = memory_engine.consolidate_learning(modules_dir=mods, candidates_file=cfile)
            self.assertIn("[PROVEN]", out_cons)

            # Rollback restores exact original module content
            ok_rb, out_rb = memory_engine.apply_approved_candidates(
                rollback_id=cid,
                record_journal=False,
                modules_dir=mods,
                candidates_file=cfile,
            )
            self.assertTrue(ok_rb)
            self.assertIn("[ROLLBACK]", out_rb)
            self.assertEqual(mod_path.read_text(encoding="utf-8"), original)

    def test_consolidate_retires_ineffective_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mods = root / "modules"
            mods.mkdir()
            self._seed_module(mods)
            cfile = root / "candidates.json"

            memory_engine.capture_candidates(
                title="Weak heuristic rule",
                rule_text="Inspect logs after intermittent timeout errors.",
                module="pattern_recognition.md",
                modules_dir=mods,
                candidates_file=cfile,
            )
            data = json.loads(cfile.read_text(encoding="utf-8"))
            data["candidates"][0]["status"] = "PROBATION"
            data["candidates"][0]["recurred_since_apply"] = 2
            cfile.write_text(json.dumps(data), encoding="utf-8")
            _, out_cons = memory_engine.consolidate_learning(modules_dir=mods, candidates_file=cfile)
            self.assertIn("[RETIRED]", out_cons)


if __name__ == "__main__":
    unittest.main()
