# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from quantum_sync_crosschain_engine import QuantumSyncCrosschainEngine
from zk_privacy_layer import ZkPrivacyLayer
from onchain_ai_inference_engine import OnchainAiInferenceEngine
from nft_meta_staking_pool import NftMetaStakingPool


class TestMilestones216To220Suite(unittest.TestCase):
    def test_m216_quantum_sync(self):
        engine = QuantumSyncCrosschainEngine()
        res = engine.synchronize_quantum_state()
        self.assertEqual(res["status"], "QUANTUM_STATE_SYNCHRONIZED")
        self.assertLessEqual(res["quantum_clock_drift_ps"], 0.12)
        self.assertGreaterEqual(res["state_fidelity_pct"], 99.99)

    def test_m217_zk_privacy(self):
        zk = ZkPrivacyLayer()
        res = zk.generate_zk_shielded_transaction()
        self.assertEqual(res["status"], "ZK_SHIELDED_TRANSACTION_GENERATED")
        self.assertFalse(res["private_metadata_leaked"])
        self.assertLessEqual(res["proof_verification_ms"], 1.0)

    def test_m218_onchain_ai_inference(self):
        ai = OnchainAiInferenceEngine()
        out = ai.run_edge_astronomical_inference()
        self.assertEqual(out["status"], "ONCHAIN_AI_INFERENCE_SUCCESS")
        self.assertTrue(out["deterministic_execution"])
        self.assertLessEqual(out["inference_latency_ms"], 0.10)

    def test_m219_nft_meta_staking(self):
        pool = NftMetaStakingPool()
        res = pool.stake_observation_nft(nft_tier="tier_3_exoplanet")
        self.assertEqual(res["status"], "NFT_META_STAKED_ACTIVE")
        self.assertEqual(res["effective_apy_pct"], 40.7)

    def test_m220_portal_and_release(self):
        portal = r"G:\我的雲端硬碟\AI產出成品總庫\00_🚀_一鍵工具站\20261028_StarChain_Global_21Region_Telemetry_Portal.html"
        rel = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'releases', 'release-v0.7.0-GA.md'))
        self.assertTrue(os.path.exists(portal))
        self.assertTrue(os.path.exists(rel))


if __name__ == '__main__':
    unittest.main()
