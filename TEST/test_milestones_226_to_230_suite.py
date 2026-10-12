# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from quantum_gateway import QuantumGatewayEngine
from wasm_ai_engine import WasmAiEngine
from green_staking_watcher import GreenStakingWatcher


class TestMilestones226To230Suite(unittest.TestCase):
    def test_m226_quantum_gateway(self):
        gw = QuantumGatewayEngine(bandwidth_gbps=70.0)
        res = gw.establish_quantum_key_exchange()
        self.assertEqual(res["status"], "QUANTUM_CHANNEL_ESTABLISHED")
        self.assertEqual(res["bandwidth_gbps"], 70.0)
        self.assertLessEqual(res["quantum_bit_error_rate"], 0.015)

    def test_m227_wasm_ai_engine(self):
        ai = WasmAiEngine()
        wasm_file = ai.generate_wasm_artifact()
        self.assertTrue(os.path.exists(wasm_file))
        res = ai.run_edge_inference()
        self.assertEqual(res["status"], "WASM_EDGE_INFERENCE_SUCCESS")
        self.assertLessEqual(res["inference_latency_microseconds"], 80.0)
        self.assertGreaterEqual(res["throughput_tx_per_sec"], 200000.0)

    def test_m228_green_staking_watcher(self):
        watcher = GreenStakingWatcher(node_count=10000)
        res = watcher.monitor_power_and_calculate_rewards()
        self.assertEqual(res["status"], "GREEN_STAKING_AUDIT_PASSED")
        self.assertLessEqual(res["power_consumption_kwh_per_1k_nodes"], 1.0)
        self.assertGreaterEqual(res["energy_reduction_pct"], 1.0)

    def test_m229_qstark_artifacts(self):
        sol = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'smart_contracts', 'qstark_engine.sol'))
        doc = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'qstark_spec.md'))
        self.assertTrue(os.path.exists(sol))
        self.assertTrue(os.path.exists(doc))

    def test_m230_3d_portal_and_release(self):
        portal = r"G:\我的雲端硬碟\AI產出成品總庫\00_🚀_一鍵工具站\20261115_CyberGalaxy_3D_Interactive_Portal.html"
        rel = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'releases', 'release-v0.9.0-GA.md'))
        nebula = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'assets', 'nebula.min.js'))
        self.assertTrue(os.path.exists(portal))
        self.assertTrue(os.path.exists(rel))
        self.assertTrue(os.path.exists(nebula))


if __name__ == '__main__':
    unittest.main()
