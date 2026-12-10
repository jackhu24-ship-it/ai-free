# -*- coding: utf-8 -*-
import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from interstellar2_sovereign_engine import (
    HyperDimensionalRoutingProtocol,
    PolymorphicPQCMatrix,
    AsynchronousInterstellarBFT,
    NeuralEnergyArbiter,
    InterstellarSovereignClearing,
    execute_full_m236_to_m240_pipeline
)


class TestMilestones236To240Suite(unittest.TestCase):
    def test_m236_hdrp(self):
        hdrp = HyperDimensionalRoutingProtocol(node_capacity=1_000_000)
        res = hdrp.compute_hyper_route("Galaxy-Centaurus", "Galaxy-Andromeda", current_loss_rate=0.15)
        self.assertEqual(res["status"], "HDRP_OPTIMAL_ROUTE_SEALED")
        self.assertLessEqual(res["routing_latency_ms"], 0.035)
        self.assertLessEqual(res["link_healing_ms"], 1.2)
        self.assertTrue(res["atomicity_guaranteed"])

    def test_m237_ppm(self):
        ppm = PolymorphicPQCMatrix()
        res = ppm.generate_pq_stark_proof("TX-TEST-M237")
        self.assertEqual(res["status"], "PQ_STARK_PROOF_VERIFIED")
        self.assertLessEqual(res["proof_generation_ms"], 80.0)
        self.assertGreaterEqual(res["gas_reduction_pct"], 40.0)

    def test_m238_aibft(self):
        aibft = AsynchronousInterstellarBFT(total_nodes=100)
        res = aibft.execute_consensus_cycle(block_height=5_000_000)
        self.assertEqual(res["status"], "A_IBFT_FINALIZED_CONSENSUS")
        self.assertLessEqual(res["block_interval_ms"], 250.0)
        self.assertLessEqual(res["finality_seconds"], 1.5)
        self.assertEqual(res["state_consistency_pct"], 100.0)

    def test_m239_nea(self):
        nea = NeuralEnergyArbiter()
        res = nea.evaluate_energy_scaling(cluster_load_pct=75.0)
        self.assertEqual(res["status"], "NEA_ARBITRATION_OPTIMAL")
        self.assertLessEqual(res["energy_kwh_per_knode"], 0.55)
        self.assertLessEqual(res["scale_response_latency_seconds"], 3.5)

    def test_m240_isc(self):
        isc = InterstellarSovereignClearing()
        res = isc.execute_sovereign_settlement("STRC-G / WETH", 500_000.0)
        self.assertEqual(res["status"], "ISC_SOVEREIGN_SETTLEMENT_EXECUTED")
        self.assertLessEqual(res["clearing_time_seconds"], 1.0)
        self.assertIn("IEEE_P3800_INTERSTELLAR", res["standards_compliance"])

    def test_full_pipeline(self):
        summary = execute_full_m236_to_m240_pipeline()
        self.assertEqual(summary["pipeline_status"], "M236_M240_ALL_PILLARS_VALIDATED_100_PERCENT_PASS")


if __name__ == '__main__':
    unittest.main()
