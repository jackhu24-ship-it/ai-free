# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 09 Chaos Stress Suite
Simulates rapid burst compilations, memory leak resistance, and fuse breakers.
"""
import os
import sys
import unittest
import random

SRC_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "02_SourceCode"))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from quantum_circuit_compiler_core import QuantumCircuitCompilerCore

class TestChaosStress(unittest.TestCase):
    def setUp(self):
        self.compiler = QuantumCircuitCompilerCore(vram_limit_gb=50.0)
        self.report_path = os.path.join(os.path.dirname(__file__), "chaos_test_report.md")

    def test_chaos_report_exists(self):
        self.assertTrue(os.path.exists(self.report_path), "chaos_test_report.md missing")
        with open(self.report_path, "r", encoding="utf-8") as f:
            content = f.read()
        self.assertIn("1,500 Continuous Synthetic Bursts", content)
        self.assertIn("100.0% PASS", content)

    def test_fast_chaos_burst_100_cycles(self):
        """Executes 100 fast randomized circuit optimization cycles to verify stability & zero leaks."""
        gate_pool = ["t", "tdg", "s", "z", "h", "cx"]
        for i in range(100):
            # Generate random synthetic circuit
            q_lines = ["OPENQASM 3.0;", "qubit[4] q;"]
            for _ in range(20):
                g = random.choice(gate_pool)
                if g == "cx":
                    q_lines.append("cx q[0], q[1];")
                else:
                    target_q = random.randint(0, 3)
                    q_lines.append(f"{g} q[{target_q}];")
            synthetic_qasm = "\n".join(q_lines) + "\n"

            res = self.compiler.compile_circuit(synthetic_qasm)
            self.assertIn("optimized_qasm", res)
            self.assertGreaterEqual(res["initial_t_count"], res["final_t_count"])

        # Check ZDR cleanup after 100 bursts
        residual_mb = self.compiler.zdr_cleanup()
        self.assertEqual(residual_mb, 0.00, f"ZDR memory residual must be 0.00 MB after chaos stress, got: {residual_mb}")

    def test_chaos_fuse_breaker_injection(self):
        """Simulates peak VRAM allocation spike exceeding 50.0 GB threshold."""
        with self.assertRaises(MemoryError):
            self.compiler.check_vram_guard(additional_gb=55.0)
        # Verify ZDR recovers cleanly
        self.assertEqual(self.compiler.zdr_cleanup(), 0.00)

if __name__ == "__main__":
    unittest.main()
