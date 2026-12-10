# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from mainnet_consensus_authorizer import MainnetConsensusAuthorizer
from dao_voting_engine import DaoVotingEngine
from starchain_multi_chain_bridge import StarchainMultiChainBridge
from run_pbf_performance_bench import run_5k_tps_benchmark
from package_vercel_charts_v0_4_0 import package_vercel_charts_v0_4_0


class TestMilestones192To200Suite(unittest.TestCase):
    def test_m192_mainnet_consensus_authorizer(self):
        auth = MainnetConsensusAuthorizer()
        res = auth.authorize_mainnet_genesis()
        self.assertEqual(res["status"], "MAINNET_GENESIS_AUTHORIZED")
        self.assertTrue(res["quorum_achieved"])
        self.assertEqual(res["block_height"], 1)

    def test_m193_dao_governance(self):
        dao = DaoVotingEngine()
        p = dao.submit_proposal("Ecosystem Grant", "5M STAR tokens")
        v = dao.cast_vote(p["proposal_id"], 7_000_000, "YES")
        self.assertEqual(v["status"], "PASSED_TIMELOCKED")
        self.assertGreaterEqual(v["quorum_pct"], 66.7)

    def test_m194_polkadot_xcm_bridge(self):
        bridge = StarchainMultiChainBridge()
        res = bridge.execute_multi_chain_pqc_transfer("polkadot_relay")
        self.assertEqual(res["status"], "MULTI_CHAIN_PQC_BRIDGE_SUCCESS")
        self.assertIn("XCM", res["target_protocol"])

    def test_m195_sdk_reference_exists(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'sdk-reference-v1.0.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_m196_security_regulations_exists(self):
        sec_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'security_and_regulations.yml'))
        self.assertTrue(os.path.exists(sec_path))

    def test_m197_5k_tps_benchmark(self):
        bench = run_5k_tps_benchmark()
        self.assertEqual(bench["slo_compliance_status"], "SLO_5K_TPS_BENCHMARK_PASSED")
        self.assertGreaterEqual(bench["achieved_tps"], 5000)
        self.assertEqual(bench["packet_loss_rate"], "0.0000%")

    def test_m198_ml_drill_report_exists(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'infra', '20261002_ml_drill_report.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_m199_campaign_x_plan_exists(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'marketing', '20261003_CAMPAIGN_X_GLOBAL_LAUNCH_PLAN.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_m200_release_bundle_v0_4_0(self):
        zip_path = package_vercel_charts_v0_4_0()
        self.assertTrue(os.path.exists(zip_path))
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'release-automation.yaml')))


if __name__ == '__main__':
    unittest.main()
