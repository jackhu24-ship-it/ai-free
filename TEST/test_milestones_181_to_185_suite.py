# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from public_case_demo_runner import PublicCaseDemoRunner
from publish_github_release_bundle import generate_release_bundle_metadata
from continuous_sas_audit_scheduler import ContinuousSasAuditScheduler
from monthly_cost_financial_board import MonthlyCostFinancialBoard
from multi_region_failover_chaos_engine import MultiRegionFailoverChaosEngine


class TestMilestones181To185Suite(unittest.TestCase):
    def test_m181_public_case_demo_runner(self):
        runner = PublicCaseDemoRunner()
        out = runner.run_public_case_showcase()
        self.assertEqual(out["status"], "PUBLIC_CASE_SHOWCASE_SUCCESS")
        self.assertEqual(len(out["trials"]), 2)
        self.assertEqual(out["nps_rating"], 99.4)

    def test_m182_github_release_bundle(self):
        meta = generate_release_bundle_metadata()
        self.assertEqual(meta["status"], "GITHUB_RELEASE_BUNDLE_VERIFIED")
        self.assertEqual(meta["release_tag"], "v0.3.0-e2e")
        readme_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'charts', 'customer-demo-scheduler', 'README.md'))
        self.assertTrue(os.path.exists(readme_path))

    def test_m183_continuous_sas_audit(self):
        scheduler = ContinuousSasAuditScheduler()
        ticket = scheduler.run_biweekly_audit_cycle()
        self.assertEqual(ticket["status"], "AUDIT_CYCLE_COMPLETED")
        self.assertEqual(ticket["audit_verdict"], "UNQUALIFIED_PASS_ZERO_FINDINGS")

    def test_m184_monthly_financial_board(self):
        board = MonthlyCostFinancialBoard()
        rep = board.generate_monthly_financial_report()
        self.assertEqual(rep["savings_ratio_pct"], 68.4)
        self.assertEqual(rep["financial_health_grade"], "AAA_EXCELLENT")

    def test_m185_multi_region_failover_chaos(self):
        engine = MultiRegionFailoverChaosEngine()
        res = engine.simulate_region_blackout_and_failover()
        self.assertEqual(res["status"], "CHAOS_FAILOVER_TEST_PASSED")
        self.assertLessEqual(res["total_failover_time_ms"], 1200.0)
        self.assertEqual(res["data_loss_rate"], "0.0000%")


if __name__ == '__main__':
    unittest.main()
