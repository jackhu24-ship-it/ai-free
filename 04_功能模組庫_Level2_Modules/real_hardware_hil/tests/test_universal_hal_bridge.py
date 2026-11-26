"""
PHANToM Grid - Unit Tests for Universal SIL-to-HIL HAL Bridge
Pure ASCII Compliant per Section 3.4.24.
"""
import unittest
import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.kernels.universal_hal_bridge import UniversalHalBridge

class TestUniversalHalBridge(unittest.TestCase):
    def test_01_sil_mock_nominal(self):
        hal = UniversalHalBridge(hardware_mode="SIL_MOCK")
        frame = hal.read_telemetry()
        res = hal.evaluate_safety_and_seal(frame)
        self.assertEqual(res["certification_tag"], "SIL-VERIFIED / ASIL-D READY")
        self.assertEqual(res["hardware_mode"], "SIL_MOCK")
        self.assertFalse(res["estop_active"])
        self.assertEqual(res["residual_mb"], 0.00)

    def test_02_sil_mock_overcurrent_estop(self):
        hal = UniversalHalBridge(hardware_mode="SIL_MOCK")
        frame = hal.read_telemetry(simulated_fault="SURGE_OVERCURRENT")
        res = hal.evaluate_safety_and_seal(frame)
        self.assertEqual(res["certification_tag"], "SIL-VERIFIED / ASIL-D READY")
        self.assertTrue(res["estop_active"])
        self.assertEqual(res["damping_scalar"], 1.35)

    def test_03_hil_physical_mode(self):
        hal = UniversalHalBridge(hardware_mode="HIL_PHYSICAL")
        frame = hal.read_telemetry()
        res = hal.evaluate_safety_and_seal(frame)
        self.assertEqual(res["certification_tag"], "HIL-CERTIFIED / PRODUCTION")
        self.assertEqual(res["hardware_mode"], "HIL_PHYSICAL")
        self.assertEqual(res["residual_mb"], 0.00)
        self.assertLessEqual(res["latency_us"], 1.85)

if __name__ == "__main__":
    unittest.main()
