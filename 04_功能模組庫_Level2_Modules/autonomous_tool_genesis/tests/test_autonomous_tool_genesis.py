"""
PHANToM Grid - PG-MOD-66-AUTONOMOUS-TOOL-GENESIS
End-to-End Autonomous Genesis & Hot-Mount Test Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import unittest
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.engine.gap_detector import CapabilityGapDetector
from src.engine.tool_synthesizer import ToolSynthesizer
from src.engine.sandbox_verifier import SandboxVerifier
from src.engine.dynamic_hot_mounter import DynamicHotMounter

class TestAutonomousToolGenesis(unittest.TestCase):
    def setUp(self):
        self.gap_detector = CapabilityGapDetector()
        self.synthesizer = ToolSynthesizer()
        self.verifier = SandboxVerifier()
        self.mounter = DynamicHotMounter()

    def test_01_gap_detection(self):
        # 1. Nominal active capability
        res1 = self.gap_detector.detect_gap({"required_capability": "harness_routing"})
        self.assertFalse(res1["gap_detected"])

        # 2. Missing novel capability
        res2 = self.gap_detector.detect_gap({"required_capability": "can_fd_crc_calculator"})
        self.assertTrue(res2["gap_detected"])
        self.assertEqual(res2["missing_capability"], "can_fd_crc_calculator")

    def test_02_ast_safety_audit(self):
        # Safe code
        safe_code = "x = 42\ny = x * 2"
        is_safe, msg = self.synthesizer.audit_ast_safety(safe_code)
        self.assertTrue(is_safe)

        # Dangerous code
        danger_code = "import os\nos.system('rm -rf /')"
        is_safe_danger, msg_danger = self.synthesizer.audit_ast_safety(danger_code)
        self.assertFalse(is_safe_danger)
        self.assertIn("SECURITY_VIOLATION", msg_danger)

    def test_03_end_to_end_synthesis_verify_and_hot_mount(self):
        missing_cap = "can_fd_crc_calculator"
        
        # 1. Synthesize tool code
        code = self.synthesizer.synthesize_tool_code(missing_cap, "Computes 17-bit CAN-FD CRC checksum")
        self.assertTrue(code.isascii())

        # 2. Safety Audit
        is_safe, msg = self.synthesizer.audit_ast_safety(code)
        self.assertTrue(is_safe)

        # 3. Sandbox Verification (4 Gates)
        class_name = "CanFdCrcCalculatorOperator"
        v_ok, v_report = self.verifier.verify_tool(code, class_name)
        self.assertTrue(v_ok)
        self.assertEqual(v_report["test_output"]["status"], "TOOL_EXECUTION_SUCCESS")
        self.assertEqual(v_report["test_output"]["zdr_residual_mb"], 0.00)

        # 4. Dynamic Hot Mount
        mount_res = self.mounter.hot_mount(missing_cap, code, class_name)
        self.assertEqual(mount_res["status"], "HOT_MOUNTED_SUCCESSFULLY")
        self.assertIn("WORM-MOUNT-", mount_res["receipt"])

        # 5. Live Execution on newly mounted tool
        live_res = self.mounter.execute_live(missing_cap, {"input_data": 128})
        self.assertEqual(live_res["status"], "TOOL_EXECUTION_SUCCESS")
        self.assertEqual(live_res["damping_scalar"], 1.35)
        self.assertLessEqual(live_res["latency_us"], 1.85)

        # 6. Update capability registry
        self.gap_detector.register_capability(missing_cap)
        post_gap = self.gap_detector.detect_gap({"required_capability": missing_cap})
        self.assertFalse(post_gap["gap_detected"])

if __name__ == "__main__":
    unittest.main()
