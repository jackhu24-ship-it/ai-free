# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from ai_governance_engine import AiGovernanceEngine
from quantum_audit_engine import QuantumAuditEngine
from quantum_dh_bridge import QuantumDhBridge
from stellaris_portfolio import StellarisPortfolioEngine
from geometric_expansion import GeometricExpansionController


class TestMilestones221To225Suite(unittest.TestCase):
    def test_m221_ai_governance(self):
        engine = AiGovernanceEngine()
        res = engine.predict_proposal_risk()
        self.assertEqual(res["status"], "AI_POLICY_PREDICTION_SUCCESS")
        self.assertTrue(res["latency_sla_passed"])
        self.assertLessEqual(res["inference_latency_ms"], 5.0)

    def test_m222_quantum_audit(self):
        auditor = QuantumAuditEngine()
        rep = auditor.generate_quantum_audit_report()
        self.assertEqual(rep["status"], "ALL_LEDGER_BLOCKS_QUANTUM_AUDITED_PASS")
        self.assertEqual(rep["latest_proof"]["profit_split_error_detected"], "0.0000%")

    def test_m223_quantum_dh(self):
        bridge = QuantumDhBridge()
        res = bridge.execute_8way_quantum_dh_exchange()
        self.assertEqual(res["status"], "QUANTUM_DH_8WAY_BENCHMARK_PASSED")
        self.assertGreaterEqual(res["achieved_tps"], 100000.0)
        self.assertLessEqual(res["ack_latency_ms"], 1.0)

    def test_m224_stellaris_portfolio(self):
        portfolio = StellarisPortfolioEngine()
        res = portfolio.calculate_optimal_allocation()
        self.assertEqual(res["status"], "STELLARIS_PORTFOLIO_OPTIMIZATION_PASSED")
        self.assertEqual(res["trading_slippage_pct"], 0.002)

    def test_m225_geometric_expansion(self):
        ctrl = GeometricExpansionController()
        res = ctrl.onGrpcRequest()
        self.assertEqual(res["status"], "GEOMETRIC_EXPANSION_MESH_ACTIVE")
        self.assertEqual(res["total_active_nodes"], 10000)
        self.assertLessEqual(res["service_interruption_pct"], 0.02)


if __name__ == '__main__':
    unittest.main()
