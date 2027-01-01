#!/usr/bin/env python3
"""Unit tests for automated cognitive-persona-arbiter <-> RSI integration (pure ASCII)."""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
EVALS_DIR = ROOT_DIR / "evals"
ARB_SCRIPTS_DIR = ROOT_DIR / "skills" / "cognitive-persona-arbiter" / "scripts"
sys.path.insert(0, str(EVALS_DIR))
sys.path.insert(0, str(ARB_SCRIPTS_DIR))

import arbiter_audit  # noqa: E402
import memory_engine  # noqa: E402
import rsi_orchestrator  # noqa: E402


class TestArbiterRsiAutomation(unittest.TestCase):
    def test_memory_engine_captures_arbiter_state_with_recurrence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mods = root / "modules"
            mods.mkdir()
            (mods / "integration_ai.md").write_text(
                "<!-- triggers: ai, arbiter -->\n# AI Module\n- **[R-AI-01] Baseline:** Verify prompts.\n",
                encoding="utf-8",
            )
            sess_file = root / "active_session.json"
            sess_file.write_text("{}", encoding="utf-8")
            arb_state = root / "arbiter_state.json"
            arb_state.write_text(
                json.dumps(
                    {
                        "schema_version": "2.3.0",
                        "mode": "deterministic",
                        "persona_override": True,
                        "bottlenecks": ["sycophancy_risk"],
                        "biases": ["confirmation_bias"],
                        "reach_gaps": ["visibility"],
                        "sycophancy_blocked": True,
                        "confidence": 0.92,
                        "assumptions": [],
                    }
                ),
                encoding="utf-8",
            )
            cfile = root / "candidates.json"

            ok1, out1 = memory_engine.capture_candidates(
                modules_dir=mods,
                session_file=sess_file,
                arbiter_state_file=arb_state,
                candidates_file=cfile,
            )
            self.assertTrue(ok1)
            self.assertIn("[CAPTURED]", out1)

            ok2, out2 = memory_engine.capture_candidates(
                modules_dir=mods,
                session_file=sess_file,
                arbiter_state_file=arb_state,
                candidates_file=cfile,
            )
            self.assertTrue(ok2)
            self.assertIn("[RECURRENCE]", out2)

    def test_pulse_displays_compact_arbiter_state(self) -> None:
        arb_payload = {
            "mode": "deterministic",
            "persona_override": True,
            "bottlenecks": ["instruction_conflict"],
            "sycophancy_blocked": False,
            "confidence": 0.94,
        }
        buf = io.StringIO()
        with patch.object(memory_engine, "load_arbiter_state", return_value=arb_payload):
            with redirect_stdout(buf):
                rsi_orchestrator.run_session_pulse()
        self.assertIn("Arbiter State", buf.getvalue())
        self.assertIn("instruction_conflict", buf.getvalue())
        self.assertIn("0.94", buf.getvalue())

    def test_arbiter_record_writes_tasks_out_and_sidecar_task_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            history_path = root / "arbiter_history.jsonl"
            tasks_out = root / "arbiter-backlog.md"
            handoff_out = root / "rsi-handoff.json"
            rc = arbiter_audit.record_event(
                mode="deterministic",
                override=True,
                bottlenecks=["instruction_conflict"],
                sycophancy_blocked=True,
                confidence=0.95,
                assumptions=[],
                reach_gaps=["visibility"],
                explicit_path=history_path,
                tasks_out=tasks_out,
                handoff_out=handoff_out,
            )
            self.assertEqual(rc, 0)
            self.assertTrue(tasks_out.exists())
            md = tasks_out.read_text(encoding="utf-8")
            self.assertIn("TASK-ARB-01", md)
            self.assertIn("sycophancy", md.lower())
            self.assertIn("visibility", md)

            sidecar = json.loads(handoff_out.read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(sidecar["task_ids"]), 3)
            self.assertEqual(sidecar["task_ids"][0], "TASK-ARB-01")


if __name__ == "__main__":
    unittest.main()
