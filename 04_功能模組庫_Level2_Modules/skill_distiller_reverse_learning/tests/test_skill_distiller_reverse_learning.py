"""
PHANToM Grid - PG-MOD-65-SKILL-DISTILLER-REVERSE-LEARNING
Comprehensive Blackbox Verification Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import unittest
import os
import sys

# Add parent path to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.engine.sanitized_skill_distiller import SanitizedSkillDistiller
from src.engine.hitl_reverse_learning_bridge import HITLReverseLearningBridge
from src.engine.sovereign_learning_orchestrator import SovereignLearningOrchestrator

class TestSkillDistillerReverseLearning(unittest.TestCase):
    def setUp(self):
        self.distiller = SanitizedSkillDistiller()
        self.hitl_bridge = HITLReverseLearningBridge()
        self.orchestrator = SovereignLearningOrchestrator()

    def test_01_sanitization_removes_sensitive_paths_and_ips(self):
        raw_text = r"Fatal at C:\Users\admin\secret.key connecting to 192.168.1.100 with password=SuperSecret!"
        cleaned = self.distiller.sanitize_raw_text(raw_text)
        self.assertNotIn("secret.key", cleaned)
        self.assertNotIn("192.168.1.100", cleaned)
        self.assertNotIn("SuperSecret!", cleaned)
        self.assertTrue(cleaned.isascii())

    def test_02_pre_zdr_distillation(self):
        trace = {
            "error_signature": r"CAN_FD_BUS_OFF at C:\Device\CAN0",
            "state_vector": {"voltage_drop": 0.62, "bus_id": "CAN0_192.168.0.1"},
            "correction_action": {"strategy": "RESET_BUS_WITH_RIGID_DAMPING"},
            "damping_applied": 1.35,
            "success": True
        }
        cartridge = self.distiller.distill_experience(trace)
        self.assertEqual(cartridge["remediation_strategy"], "RESET_BUS_WITH_RIGID_DAMPING")
        self.assertEqual(cartridge["optimal_damping"], 1.35)
        self.assertTrue(cartridge["verified_success"])
        self.assertNotIn("192.168.0.1", str(cartridge))

    def test_03_hitl_reverse_learning_adaptation(self):
        event = self.hitl_bridge.record_manual_override("damping_ratio", 1.50, "High turbulence detected")
        priors = self.hitl_bridge.get_current_priors()
        self.assertGreater(priors["damping_ratio"], 1.35)
        self.assertEqual(event["parameter"], "damping_ratio")
        self.assertGreater(event["preference_loss"], 0.0)

    def test_04_four_sovereign_gates_and_zdr_zeroing(self):
        trace = {
            "error_signature": "VRAM_SPIKE_DETECTED",
            "state_vector": {"temp_c": 74.5},
            "correction_action": {"strategy": "THROTTLE_THEN_DAMP"},
            "damping_applied": 1.35,
            "success": True
        }
        interventions = [{"param": "sampling_rate_hz", "val": 800.0, "ctx": "Thermal relief"}]
        res = self.orchestrator.execute_lifecycle(trace, interventions)
        self.assertEqual(res["status"], "SUCCESS")
        self.assertEqual(res["zdr_residual_mb"], 0.00)
        self.assertLess(res["vram_usage_gb"], 50.0)

if __name__ == "__main__":
    unittest.main()
