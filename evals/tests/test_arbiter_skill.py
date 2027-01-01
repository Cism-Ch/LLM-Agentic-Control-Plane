"""Unit tests for the cognitive-persona-arbiter contract, reach audit, and bias catalog (pure ASCII)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / "skills" / "cognitive-persona-arbiter"
SCRIPT = SKILL_DIR / "scripts" / "arbiter_audit.py"
CATALOG_PATH = SKILL_DIR / "resources" / "bias_catalog.json"


def run_cli(args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=env,
        timeout=60,
    )


class ArbiterContractTests(unittest.TestCase):
    def test_contract_flag_and_validation(self) -> None:
        proc = run_cli(["--contract"], ROOT)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        contract = json.loads(proc.stdout)
        self.assertEqual(contract["skill"], "cognitive-persona-arbiter")
        self.assertEqual(contract["skill_version"], "2.3.0")
        self.assertEqual(
            contract["mode_order"],
            ["deterministic", "analytical", "conversational"],
        )
        factor_ids = [f["id"] for f in contract["reach_audit"]["factors"]]
        self.assertEqual(
            factor_ids,
            [
                "visibility",
                "salience",
                "recurrence",
                "proximity",
                "friction",
                "readiness",
                "combination",
                "manipulability",
                "feedback",
            ],
        )
        self.assertEqual(
            contract["bias_watchlist"]["families"],
            ["memory", "social", "learning", "belief", "money", "politics"],
        )
        self.assertEqual(contract["rsi"]["domain"], "cognitive_arbitration")
        self.assertEqual(contract["rsi"]["task_prefix"], "TASK-ARB")
        self.assertEqual(contract["rsi"]["capabilities"]["tasks_out"], False)

        validate = run_cli(["--validate-contract"], ROOT)
        self.assertEqual(validate.returncode, 0, validate.stderr)
        self.assertIn("[PASS] Agent contract valid", validate.stdout)

    def test_bias_catalog_has_50_unique_entries(self) -> None:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        self.assertEqual(catalog["schema_version"], "1.0")
        self.assertEqual(catalog["skill"], "cognitive-persona-arbiter")
        self.assertEqual(
            catalog["families"],
            ["memory", "social", "learning", "belief", "money", "politics"],
        )
        biases = catalog["biases"]
        self.assertEqual(len(biases), 50)
        ids = [b["id"] for b in biases]
        self.assertEqual(len(set(ids)), 50)
        for bias in biases:
            self.assertIn(bias["family"], catalog["families"])
            for field in ("id", "name", "cue", "counter"):
                self.assertTrue(isinstance(bias[field], str) and bias[field].strip())

    def test_record_with_bias_and_reach_and_rsi_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            handoff = work / "rsi-handoff.json"
            journal = work / "journal-drafts.jsonl"
            proc = run_cli(
                [
                    "--record",
                    "--mode",
                    "analytical",
                    "--override",
                    "false",
                    "--bottlenecks",
                    "bias_blind_spot",
                    "--biases",
                    "confirmation_bias,anchoring",
                    "--reach-gaps",
                    "visibility,feedback",
                    "--sycophancy-blocked",
                    "false",
                    "--confidence",
                    "0.72",
                    "--assumptions",
                    "Draft evidence reviewed",
                    "--handoff-out",
                    str(handoff),
                    "--journal-out",
                    str(journal),
                ],
                work,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)

            telemetry_dir = work / ".agents" / "telemetry"
            state_path = telemetry_dir / "arbiter_state.json"
            history_path = telemetry_dir / "arbiter_history.jsonl"
            self.assertTrue(state_path.is_file())
            self.assertTrue(history_path.is_file())

            state_text = state_path.read_text(encoding="utf-8")
            self.assertLessEqual(len(state_text.splitlines()), 15)
            state = json.loads(state_text)
            self.assertEqual(state["schema_version"], "2.3.0")
            self.assertEqual(state["biases"], ["confirmation_bias", "anchoring"])
            self.assertEqual(state["reach_gaps"], ["visibility", "feedback"])
            self.assertEqual(state["bottlenecks"], ["bias_blind_spot"])

            history_lines = history_path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(history_lines), 1)
            entry = json.loads(history_lines[0])
            self.assertEqual(entry["biases"], ["confirmation_bias", "anchoring"])
            self.assertEqual(entry["reach_gaps"], ["visibility", "feedback"])
            self.assertEqual(entry["confidence"], 0.72)

            sidecar = json.loads(handoff.read_text(encoding="utf-8"))
            self.assertEqual(sidecar["skill"], "cognitive-persona-arbiter")
            self.assertEqual(sidecar["gate"], "WARN")
            self.assertEqual(sidecar["outcome"], "BOTTLENECK_DETECTED")
            refs = {f["ref"] for f in sidecar["handoff"]["findings"]}
            self.assertIn("arbiter:bias_blind_spot", refs)
            self.assertIn("arbiter:bias:confirmation_bias", refs)
            self.assertIn("arbiter:reach:visibility", refs)
            self.assertTrue(sidecar["learning_candidates"])
            self.assertEqual(sidecar["journal_events"][0]["type"], "FINDING")

            journal_lines = journal.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(journal_lines), 1)
            self.assertEqual(json.loads(journal_lines[0])["type"], "FINDING")

            audit = run_cli(["--strict", "--json"], work)
            self.assertEqual(audit.returncode, 0, audit.stderr)
            payload = json.loads(audit.stdout)
            self.assertEqual(payload["total"], 1)
            self.assertTrue(payload["state_valid"])
            self.assertEqual(payload["errors"], [])
            self.assertEqual(payload["biases"]["confirmation_bias"], 1)
            self.assertEqual(payload["reach_gaps"]["feedback"], 1)

    def test_record_requires_trigger_and_allows_bias_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            noop = run_cli(
                [
                    "--record",
                    "--mode",
                    "analytical",
                    "--override",
                    "false",
                    "--confidence",
                    "0.80",
                ],
                work,
            )
            self.assertEqual(noop.returncode, 1)
            self.assertFalse((work / ".agents" / "telemetry").exists())

            bias_only = run_cli(
                [
                    "--record",
                    "--mode",
                    "analytical",
                    "--override",
                    "false",
                    "--biases",
                    "confirmation_bias",
                    "--sycophancy-blocked",
                    "false",
                    "--confidence",
                    "0.70",
                ],
                work,
            )
            self.assertEqual(bias_only.returncode, 0, bias_only.stderr)
            history_path = work / ".agents" / "telemetry" / "arbiter_history.jsonl"
            entry = json.loads(history_path.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(entry["biases"], ["confirmation_bias"])
            self.assertEqual(entry["bottlenecks"], [])

    def test_unknown_bias_and_reach_gap_rejected(self) -> None:
        cases = [
            (["--biases", "not_a_real_bias"], "unknown bias"),
            (["--reach-gaps", "blindspot"], "unknown reach gap"),
        ]
        for extra, label in cases:
            with self.subTest(label=label):
                with tempfile.TemporaryDirectory() as tmp:
                    work = Path(tmp)
                    proc = run_cli(
                        [
                            "--record",
                            "--mode",
                            "deterministic",
                            "--override",
                            "true",
                            "--sycophancy-blocked",
                            "false",
                            "--confidence",
                            "0.90",
                            *extra,
                        ],
                        work,
                    )
                    self.assertEqual(proc.returncode, 1)
                    self.assertIn("RECORD VALIDATION FAILED", proc.stderr)
                    self.assertFalse((work / ".agents" / "telemetry").exists())

    def test_legacy_v22_history_and_state_remain_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            telemetry_dir = work / ".agents" / "telemetry"
            telemetry_dir.mkdir(parents=True)
            legacy_state = {
                "schema_version": "2.2.1",
                "last_updated": "2026-12-01T10:00:00Z",
                "mode": "analytical",
                "persona_override": False,
                "bottlenecks": ["persona_overconfidence"],
                "sycophancy_blocked": False,
                "confidence": 0.55,
                "assumptions": ["legacy entry"],
            }
            (telemetry_dir / "arbiter_state.json").write_text(
                json.dumps(legacy_state, indent=2) + "\n",
                encoding="utf-8",
            )
            legacy_entry = {
                "ts": "2026-12-01T10:00:00Z",
                "mode": "analytical",
                "override": False,
                "bottlenecks": ["persona_overconfidence"],
                "sycophancy_blocked": False,
                "confidence": 0.55,
                "assumptions": ["legacy entry"],
            }
            (telemetry_dir / "arbiter_history.jsonl").write_text(
                json.dumps(legacy_entry, separators=(",", ":")) + "\n",
                encoding="utf-8",
            )
            audit = run_cli(["--strict", "--json"], work)
            self.assertEqual(audit.returncode, 0, audit.stderr)
            payload = json.loads(audit.stdout)
            self.assertTrue(payload["state_valid"])
            self.assertEqual(payload["total"], 1)
            self.assertEqual(payload["biases"], {})
            self.assertEqual(payload["reach_gaps"], {})

    def test_block_gate_priority_includes_bias_finding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            handoff = work / "rsi-handoff.json"
            proc = run_cli(
                [
                    "--record",
                    "--mode",
                    "deterministic",
                    "--override",
                    "true",
                    "--bottlenecks",
                    "sycophancy_risk",
                    "--biases",
                    "confirmation_bias",
                    "--sycophancy-blocked",
                    "true",
                    "--confidence",
                    "0.95",
                    "--handoff-out",
                    str(handoff),
                ],
                work,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            sidecar = json.loads(handoff.read_text(encoding="utf-8"))
            self.assertEqual(sidecar["gate"], "BLOCK")
            self.assertEqual(sidecar["outcome"], "SYCOPHANCY_BLOCKED")
            refs = {f["ref"] for f in sidecar["handoff"]["findings"]}
            self.assertIn("arbiter:sycophancy_risk", refs)
            self.assertIn("arbiter:bias:confirmation_bias", refs)


if __name__ == "__main__":
    unittest.main()
