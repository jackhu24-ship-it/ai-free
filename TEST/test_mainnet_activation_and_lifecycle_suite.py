# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'examples', 'quick-start-demo')))

from mainnet_consensus_authorizer import MainnetConsensusAuthorizer
from dao_voting_engine import DaoVotingEngine
from demo_app import main as run_demo_app
from mainnet_lifecycle_manager import MainnetLifecycleManager


class TestMainnetActivationAndLifecycleSuite(unittest.TestCase):
    def test_stream_1_mainnet_acp_ticket(self):
        auth = MainnetConsensusAuthorizer()
        res = auth.authorize_mainnet_genesis()
        self.assertEqual(res["status"], "MAINNET_GENESIS_AUTHORIZED")
        self.assertIn("ACP-GENESIS", res["acp_ticket_id"])
        self.assertTrue(res["quorum_achieved"])

    def test_stream_2_dao_round_1_vote(self):
        dao = DaoVotingEngine()
        res = dao.run_first_governance_round()
        self.assertEqual(res["status"], "PROPOSAL_326B_PASSED_UNANIMOUS")
        self.assertGreaterEqual(res["proposal"]["quorum_pct"], 66.7)

    def test_stream_3_sdk_10k_demo(self):
        out = run_demo_app()
        self.assertEqual(out["status"], "DEMO_10K_TX_SUCCESS")
        self.assertEqual(out["tx_count"], 10000)
        self.assertLess(out["avg_latency_us"], 1000.0)

    def test_stream_4_docshub_exists(self):
        doc = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'docshub', '20261004_SDK_4_SLIDE_DOCSHUB.md'))
        self.assertTrue(os.path.exists(doc))

    def test_stream_5_release_artifacts_exist(self):
        ymr = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ci', 'ymr_build.yml'))
        iron = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'ci', 'make_ironclad_report.sh'))
        self.assertTrue(os.path.exists(ymr))
        self.assertTrue(os.path.exists(iron))

    def test_stream_6_ml_certificate_exists(self):
        cert = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'certifications', '20261005_ML_DRILL_ZERO_LOSS_CERTIFICATE.md'))
        self.assertTrue(os.path.exists(cert))

    def test_stream_7_mainnet_lifecycle(self):
        mgr = MainnetLifecycleManager()
        health = mgr.evaluate_lifecycle_health()
        self.assertEqual(health["status"], "MAINNET_LIFECYCLE_OPTIMAL")
        self.assertIn("99.9999%", health["uptime"])
        self.assertEqual(health["plasma_state_channels"], 128)


if __name__ == '__main__':
    unittest.main()
