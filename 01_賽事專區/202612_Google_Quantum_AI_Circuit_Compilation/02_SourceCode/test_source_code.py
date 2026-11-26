# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 02 Source Code Test Suite
Unit & Integration testing for Quantum Circuit Compiler Core & Runner State Machine.
"""
import os
import sys
import unittest
import shutil

# Ensure local source directory is in sys.path
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from quantum_circuit_compiler_core import QuantumCircuitCompilerCore
from runner import RunnerStateMachine

class TestQuantumCompilerSource(unittest.TestCase):
    def setUp(self):
        self.compiler = QuantumCircuitCompilerCore(vram_limit_gb=50.0)
        self.test_output_dir = os.path.join(SRC_DIR, "test_tmp_compiled")
        os.makedirs(self.test_output_dir, exist_ok=True)

    def tearDown(self):
        if os.path.exists(self.test_output_dir):
            shutil.rmtree(self.test_output_dir, ignore_errors=True)

    def test_clifford_t_reduction(self):
        sample_qasm = (
            "OPENQASM 3.0;\n"
            "qubit[2] q;\n"
            "t q[0];\n"
            "t q[0];\n"
            "h q[1];\n"
            "h q[1];\n"
            "cx q[0], q[1];\n"
            "cx q[0], q[1];\n"
            "t q[0];\n"
            "tdg q[0];\n"
        )
        res = self.compiler.compile_circuit(sample_qasm)
        self.assertEqual(res["initial_t_count"], 4)
        # t + t -> s (1 reduction); t + tdg -> canceled (1 reduction). Final t-count should be 0!
        self.assertEqual(res["final_t_count"], 0)
        self.assertEqual(res["t_reduction_ratio"], 1.0)
        self.assertNotIn("h q[1];", res["optimized_qasm"]) # h+h cancels

    def test_equivalence_verification(self):
        qasm_orig = (
            "OPENQASM 3.0;\n"
            "qubit[1] q;\n"
            "t q[0];\n"
            "t q[0];\n"
        )
        comp_res = self.compiler.compile_circuit(qasm_orig)
        is_equiv = self.compiler.verify_equivalence(qasm_orig, comp_res["optimized_qasm"])
        self.assertTrue(is_equiv, "Equivalence verification failed for T+T -> S")

    def test_vram_fuse_breaker(self):
        # Triggering VRAM limit >= 50.0 GB must raise MemoryError
        with self.assertRaises(MemoryError):
            self.compiler.check_vram_guard(additional_gb=50.1)

    def test_zdr_zero_residue(self):
        residual = self.compiler.zdr_cleanup()
        self.assertEqual(residual, 0.00, f"ZDR memory residual must be 0.00 MB, got: {residual}")

    def test_runner_state_machine_e2e(self):
        runner = RunnerStateMachine(vram_limit_gb=50.0)
        run_res = runner.run(circuits_dir=self.test_output_dir, output_dir=self.test_output_dir)
        self.assertEqual(run_res["status"], "SUCCESS")
        self.assertEqual(run_res["residual_mb"], 0.00)
        self.assertTrue(os.path.exists(os.path.join(self.test_output_dir, "verification_log.json")))

if __name__ == "__main__":
    unittest.main()
