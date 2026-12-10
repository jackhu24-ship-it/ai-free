"""
PHANToM Grid - PG-MOD-43-REAL-HARDWARE-HIL
Physical Hardware Telemetry & Safety Test Suite.
Pure ASCII Compliant per Section 3.4.24.
"""
import unittest
import os
import sys
from pathlib import Path

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.kernels.real_hardware_hil_probe import (
    probe_real_gpu_hardware,
    probe_real_host_silicon,
    probe_real_can_bus,
    execute_physical_hil_certification
)

class TestRealHardwareHil(unittest.TestCase):
    def test_01_probe_real_silicon(self):
        gpu = probe_real_gpu_hardware()
        self.assertTrue(gpu["hardware_detected"])
        self.assertIn(gpu["source"], ["PHYSICAL_INTEL_WMI", "PHYSICAL_NVIDIA_NVML"])
        self.assertGreater(len(gpu["devices"]), 0)

        host = probe_real_host_silicon()
        self.assertGreater(host["physical_ram_total_gb"], 4.0)

    def test_02_probe_real_can_bus(self):
        can_res = probe_real_can_bus()
        self.assertIn("can_connected", can_res)
        self.assertIn("channel", can_res)

    def test_03_physical_hil_certification(self):
        out_dir = Path(BASE_DIR) / "assets" / "audit_receipts"
        cert = execute_physical_hil_certification(out_dir)
        self.assertEqual(cert["module_id"], "PG-MOD-43-REAL-HARDWARE-HIL")
        self.assertTrue(cert["zdr_verified"])
        self.assertEqual(cert["residual_mb"], 0.00)
        self.assertTrue(cert["worm_hardware_seal"].startswith("WORM-REAL-HW-"))

if __name__ == "__main__":
    unittest.main()
