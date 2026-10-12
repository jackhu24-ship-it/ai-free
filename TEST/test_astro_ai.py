# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from astro_ai_risk import AstroAiRiskEngine


class TestAstroAi(unittest.TestCase):
    def setUp(self):
        self.engine = AstroAiRiskEngine()

    def test_volatility_control(self):
        res = self.engine.evaluate_portfolio_hedging()
        self.assertLessEqual(res["portfolio_volatility_pct"], 1.20)

    def test_drawdown_control(self):
        res = self.engine.evaluate_portfolio_hedging()
        self.assertLessEqual(res["max_drawdown_pct"], 4.00)

    def test_sharpe_ratio_high(self):
        res = self.engine.evaluate_portfolio_hedging()
        self.assertGreaterEqual(res["sharpe_ratio"], 3.0)

    def test_status_passed(self):
        res = self.engine.evaluate_portfolio_hedging()
        self.assertEqual(res["status"], "ASTRO_AI_HEDGING_PASSED")


if __name__ == '__main__':
    unittest.main()
