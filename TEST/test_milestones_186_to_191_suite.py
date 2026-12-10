# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from tag_and_release_v0_3_0 import execute_git_tag_and_release
from social_broadcast_distributor import SocialBroadcastDistributor
from multi_region_failover_chaos_engine import MultiRegionFailoverChaosEngine
from starchain_multi_chain_bridge import StarchainMultiChainBridge


class TestMilestones186To191Suite(unittest.TestCase):
    def test_m186_tag_and_release(self):
        rel = execute_git_tag_and_release()
        self.assertEqual(rel["status"], "GITHUB_RELEASE_PUBLISHED")
        self.assertEqual(rel["tag"], "v0.3.0")
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'charts', 'customer-demo-scheduler', 'index.yaml')))

    def test_m187_social_broadcast(self):
        dist = SocialBroadcastDistributor()
        res = dist.generate_all_channel_broadcasts()
        self.assertEqual(res["status"], "SOCIAL_BROADCAST_READY")
        self.assertEqual(len(res["channels"]), 3)

    def test_m188_oem_spec_exists(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'partnerships', '20260914_AWS_GCP_AZURE_OEM_JOINT_SPEC.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_m189_values_override_and_cron(self):
        val_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'charts', 'customer-demo-scheduler', 'values-override.yaml'))
        self.assertTrue(os.path.exists(val_path))
        cron_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.github', 'workflows', 'continuous_monthly_audit_and_finance_cron.yml'))
        self.assertTrue(os.path.exists(cron_path))

    def test_m190_7day_chaos_drill_and_slack(self):
        engine = MultiRegionFailoverChaosEngine()
        drill = engine.execute_7_day_chaos_drill()
        self.assertEqual(drill["drill_status"], "7_DAY_DRILL_COMPLETED_SUCCESS")
        self.assertEqual(len(drill["daily_logs"]), 7)
        self.assertEqual(drill["lossless_guarantee"], "0.0000%_ZERO_LOSS")

    def test_m191_interstellar_multi_chain_bridge(self):
        bridge = StarchainMultiChainBridge()
        for chain in ["cosmos_hub", "solana_mainnet", "bsc_mainnet"]:
            res = bridge.execute_multi_chain_pqc_transfer(chain)
            self.assertEqual(res["status"], "MULTI_CHAIN_PQC_BRIDGE_SUCCESS")
            self.assertTrue(res["atomic_settlement"])


if __name__ == '__main__':
    unittest.main()
