# -*- coding: utf-8 -*-
"""Step 3 Atomic 4-Gate Closure Test for MOD_72_RAPID_STRIKE.

Enforces ASIL-D Nominal Flow, 50GB Meltdown Trip, Team Configuration Damping, and 2-Pass ZDR Purge.
"""

import os
import sys
import unittest
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.strike_orchestrator import StrikeOrchestrator  # noqa: E402
from src.runner import RapidStrikeRunner  # noqa: E402


class TestRapidStrikeClosure(unittest.TestCase):
    """Test suite validating all four gates of STD-72H-RAPID-STRIKE."""

    def setUp(self):
        self.runner = RapidStrikeRunner(project_name="Aria_Titan_Hackathon", total_hours=72.0)
        self.orchestrator = StrikeOrchestrator(team_members=4)

    def test_gate1_nominal_flow(self):
        """[TEST 1] Nominal flow verification."""
        payload = {"problem_statement": "Real-time DvP settlement with AI risk agent"}
        self.assertTrue(self.runner._phase1_ingress(payload))
        self.runner._phase2_staging("T6_24_CORE_LOOP")
        success, msg = self.runner._phase3_compute(simulated_vram_usage=12.5, test_runs=50)
        self.assertTrue(success)
        receipt = self.runner._phase4_governance({})
        self.assertEqual(receipt["status"], "PRODUCTION_READY")
        self.assertTrue(receipt["receipt_id"].startswith("PG-RECEIPT-STRIKE-"))

    def test_gate2_vram_meltdown_trip(self):
        """[TEST 2] 50GB VRAM hard meltdown gate check."""
        payload = {"problem_statement": "Valid statement"}
        self.runner._phase1_ingress(payload)
        self.runner._phase2_staging("T24_48_GOLDEN_PATH")
        with self.assertRaises(SystemError):
            self.runner._phase3_compute(simulated_vram_usage=58.2)
        self.assertEqual(self.runner.current_phase, "HARD_ESTOP")

    def test_gate3_team_configuration_damping(self):
        """[TEST 3] Team composition damping defense."""
        incomplete_roles = {"ai_engineer": "Alice", "frontend_lead": "Bob"}
        self.assertFalse(self.orchestrator.allocate_team(incomplete_roles))
        complete_roles = {
            "ai_engineer": "Alice",
            "frontend_lead": "Bob",
            "domain_expert": "Carol",
            "pitch_lead": "Commander Jack",
        }
        self.assertTrue(self.orchestrator.allocate_team(complete_roles))

    def test_gate4_zdr_purge_verification(self):
        """[TEST 4] 2-Pass ZDR memory physical destruction and residual check."""
        self.runner.allocated_vram_gb = 30.0
        self.runner.golden_path_verified = True
        self.runner._trigger_zdr_meltdown()
        self.assertEqual(self.runner.allocated_vram_gb, 0.0)
        self.assertFalse(self.runner.golden_path_verified)
        self.assertEqual(self.runner.current_phase, "HARD_ESTOP")


def test_unified_cycle_pytest():
    """Pytest hook validating full unified execution cycle."""
    runner = RapidStrikeRunner()
    res = runner.execute_cycle({"residual_error": 0.08, "vram_gb": 26.0})
    assert res["latency_us"] <= 1.85
    assert res["damping"] <= 1.35
    assert res["zdr_residual_mb"] == 0.0
    assert res["status"] == "PASS"


if __name__ == "__main__":
    unittest.main()
