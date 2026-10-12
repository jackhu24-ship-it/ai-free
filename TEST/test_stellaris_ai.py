# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from stellaris_portfolio import StellarisPortfolioEngine


class TestStellarisAi(unittest.TestCase):
    def setUp(self):
        self.portfolio = StellarisPortfolioEngine()

    def test_scenario_1_optimal_allocation_sum(self):
        res = self.portfolio.calculate_optimal_allocation(1_000_000.0)
        total_allocated = sum(res["allocations"].values())
        self.assertAlmostEqual(total_allocated, 1_000_000.0, places=2)

    def test_scenario_2_roi_and_volatility(self):
        res = self.portfolio.calculate_optimal_allocation()
        self.assertEqual(res["expected_annual_roi_pct"], 28.4)
        self.assertEqual(res["volatility_reduction_pct"], 33.0)

    def test_scenario_3_low_slippage(self):
        res = self.portfolio.calculate_optimal_allocation()
        self.assertEqual(res["trading_slippage_pct"], 0.002)

    def test_scenario_4_fico_x_score(self):
        res = self.portfolio.calculate_optimal_allocation()
        self.assertEqual(res["fico_x_score_val"], 0.002)

    def test_scenario_5_report_status(self):
        res = self.portfolio.calculate_optimal_allocation()
        self.assertEqual(res["status"], "STELLARIS_PORTFOLIO_OPTIMIZATION_PASSED")


if __name__ == '__main__':
    unittest.main()
