# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from hardware_enclave_tee_runner import HardwareEnclaveTeeRunner
from dao_dashboard_generator import generate_dao_dashboard_html
from network_failure_chaos_simulator import NetworkFailureChaosSimulator


class TestMilestones201To203Suite(unittest.TestCase):
    def test_m201_hardware_enclave_tee(self):
        runner = HardwareEnclaveTeeRunner()
        res = runner.execute_dao_proposal_in_enclave("PROP-326B", {"yes_votes": 7800000})
        self.assertEqual(res["status"], "ENCLAVE_EXECUTION_VERIFIED_SECURE")
        self.assertTrue(res["isolated_memory_protected"])
        self.assertTrue(res["side_channel_attack_resistant"])
        self.assertLess(res["execution_latency_ms"], 1.0)

    def test_m202_dao_dashboard_generator(self):
        html_file = generate_dao_dashboard_html()
        self.assertTrue(os.path.exists(html_file))
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn("StarChain Planetary DAO", content)
            self.assertIn("Intel SGX", content)

    def test_m203_worst_case_chaos_simulator(self):
        sim = NetworkFailureChaosSimulator()
        res = sim.run_all_failure_scenarios()
        self.assertEqual(res["status"], "ALL_WORST_CASE_SCENARIOS_SURVIVED_ZERO_LOSS")
        self.assertEqual(res["total_scenarios"], 4)
        self.assertLessEqual(res["max_recovery_latency_ms"], 820.0)
        self.assertEqual(res["overall_data_loss"], "0.0000%")


if __name__ == '__main__':
    unittest.main()
