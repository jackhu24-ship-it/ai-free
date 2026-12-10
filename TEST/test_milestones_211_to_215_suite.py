# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from extreme_100k_scaler import Extreme100kScaler
from dao_quadratic_engine import DaoQuadraticEngine
from defi_liquidity_aggregator import DefiLiquidityAggregator
from global_cortex_recovery_engine import GlobalCortexRecoveryEngine


class TestMilestones211To215Suite(unittest.TestCase):
    def test_m211_extreme_100k_scaler(self):
        scaler = Extreme100kScaler(replicas=20, memory_gi=32)
        res = scaler.run_100k_tps_stress_benchmark()
        self.assertEqual(res["status"], "100K_TPS_EXTREME_SCALING_PASSED")
        self.assertGreaterEqual(res["achieved_tps"], 100000.0)
        self.assertLessEqual(res["p99_latency_ms"], 0.285)

    def test_m212_dao_quadratic_engine(self):
        engine = DaoQuadraticEngine()
        votes = engine.calculate_quadratic_votes(10000)
        self.assertEqual(votes, 100)
        round_res = engine.run_quadratic_vote_round()
        self.assertEqual(round_res["status"], "QUADRATIC_VOTING_ROUND_COMPLETED")
        self.assertGreaterEqual(round_res["pulse_metrics"]["monthly_pulse_nps"], 95.0)

    def test_m213_defi_liquidity_aggregator(self):
        agg = DefiLiquidityAggregator()
        swap = agg.execute_erc20_dot_ftm_swap("ERC20_STAR_TO_DOT", 50000.0)
        self.assertEqual(swap["status"], "DEFI_SWAP_ROUTED_SUCCESS")
        self.assertLessEqual(swap["slippage_pct"], 0.10)
        bench = agg.benchmark_100k_swap_day()
        self.assertEqual(bench["status"], "100K_SWAP_DAY_TEST_PASSED")

    def test_m214_global_cortex_recovery(self):
        eng = GlobalCortexRecoveryEngine(region_count=21)
        res = eng.execute_global_health_check_and_auto_drain()
        self.assertEqual(res["status"], "GLOBAL_21_REGION_MONITORING_PASSED")
        self.assertEqual(res["monitored_regions"], 21)
        self.assertLessEqual(res["hot_swap_drain_time_seconds"], 180.0)

    def test_m215_playbook_and_release_notes(self):
        play = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'playbook-dev-v3.md'))
        rel = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'releases', 'release-v0.6.0-GA.md'))
        policy = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'charts', 'auto-drain-policy.yaml'))
        self.assertTrue(os.path.exists(play))
        self.assertTrue(os.path.exists(rel))
        self.assertTrue(os.path.exists(policy))


if __name__ == '__main__':
    unittest.main()
