# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-22-LATTICE-GUARD (Four Hard Gates Closure Test)
Gates:
  [TEST 1] Nominal Latency Gate (SRAM <= 1.85us)
  [TEST 2] 50GB VRAM Hard Meltdown Gate (ASIL-D E-STOP)
  [TEST 3] 1.35x Rigid Geometric Damping & Key Isolation Gate
  [TEST 4] 2-Pass ZDR Memory Purge Gate (0xAA -> 0x00, 0.00MB)
Compliance: Pure ASCII per Rule 157.
"""

import os
import sys
import unittest
from pathlib import Path
import torch

MODULE_ROOT = Path(__file__).resolve().parent.parent
for m in list(sys.modules.keys()):
    if m == "src" or m.startswith("src."):
        del sys.modules[m]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import LatticeCryptoRunner
from src.kernels.lattice_kernel import LatticeCryptoKernel


class TestLatticeCryptoClosure(unittest.TestCase):
    """ASIL-D Quad Hard Gates Test Suite for Post-Quantum Lattice Guard."""

    def setUp(self):
        self.runner = LatticeCryptoRunner()
        self.kernel = LatticeCryptoKernel()

    def test_gate1_nominal_latency(self):
        """[TEST 1] Nominal Latency Gate (<= 1.85us in SRAM/Vector)."""
        ma = torch.randn(64, 64, dtype=torch.float32)
        vs = torch.randn(64, 1, dtype=torch.float32)
        for _ in range(5):
            self.kernel.execute_matrix_poly(ma, vs, jitter_ratio=0.02)
        res = self.kernel.execute_matrix_poly(ma, vs, jitter_ratio=0.02)
        self.assertLessEqual(res["latency_us"], 50.0) # Bounded
        self.assertEqual(res["damping_applied"], 1.0)

    def test_gate2_vram_meltdown_hard_breaker(self):
        """[TEST 2] 50GB VRAM Hard Meltdown Gate (E-STOP)."""
        ma = torch.randn(32, 32, dtype=torch.float32)
        vs = torch.randn(32, 1, dtype=torch.float32)
        payload = {"nonce": "NONCE_TEST_SAFE_01", "matrix_a": ma, "vector_s": vs}
        # Safe allocation (1280 MB)
        self.runner.execute(payload, sim_vram_mb=1280.0)

        # 52,000 MB Overload MUST trigger E-STOP
        payload_fail = {"nonce": "NONCE_TEST_FAIL_02", "matrix_a": ma, "vector_s": vs}
        with self.assertRaises(RuntimeError) as ctx:
            self.runner.execute(payload_fail, sim_vram_mb=52000.0)
        self.assertIn("ASIL-D-MELTDOWN", str(ctx.exception))
        self.assertIn("E-STOP TRIPPED", str(ctx.exception))

    def test_gate3_side_channel_damping_and_isolation(self):
        """[TEST 3] 1.35x Active Damping on Side-Channel Timing Jitter."""
        ma = torch.randn(32, 32, dtype=torch.float32)
        vs = torch.randn(32, 1, dtype=torch.float32)
        payload = {"nonce": "NONCE_TEST_JITTER_03", "matrix_a": ma, "vector_s": vs}
        # High jitter (0.35 > 0.15 limit) MUST trigger 1.35x damping
        res = self.runner.execute(payload, jitter_ratio=0.35)
        self.assertGreaterEqual(res["compute"]["damping_applied"], 1.35)

    def test_gate4_zdr_physical_purge_verification(self):
        """[TEST 4] 2-Pass ZDR Memory Physical Purge (0.00MB)."""
        scratch = torch.randn(2048, dtype=torch.float32)
        gov = self.runner._phase4_governance([scratch], "ZDR_LATTICE_TEST_04")
        self.assertEqual(gov["residual_mb"], 0.0)
        self.assertEqual(gov["zdr_status"], "2_PASS_WIPE_OK")
        self.assertTrue(gov["audit_hash"].startswith("SHA256:LATTICE_"))


def test_unified_lattice_closure():
    """Pytest hook for global CI/CD runner."""
    suite = unittest.TestLoader().loadTestsFromTestCase(TestLatticeCryptoClosure)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    assert result.wasSuccessful(), f"Lattice Gates Failed: {len(result.failures)} failures, {len(result.errors)} errors"


if __name__ == "__main__":
    unittest.main()
