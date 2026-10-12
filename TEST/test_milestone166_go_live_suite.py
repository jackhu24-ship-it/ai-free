# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from prod_helm_go_live import execute_production_helm_go_live
from survey_automation_bot import SurveyAutomationBot
from planetary_demo_pipeline import PlanetaryDemoPipeline


class TestMilestone166GoLiveSuite(unittest.TestCase):
    def test_01_helm_go_live_execution(self):
        res = execute_production_helm_go_live()
        self.assertEqual(res["status"], "PRODUCTION_GO_LIVE_100_PERCENT_SUCCESS")
        self.assertTrue(os.path.exists(res["log_path"]))

    def test_02_survey_bot_alert_thresholds(self):
        bot = SurveyAutomationBot()
        # Normal
        norm = bot.evaluate_live_kpi_and_trigger_alerts(0.999, 120.0)
        self.assertEqual(norm["severity"], "NORMAL_NOMINAL")
        self.assertFalse(norm["is_breach"])
        # Breach
        breach = bot.evaluate_live_kpi_and_trigger_alerts(0.910, 220.0)
        self.assertEqual(breach["severity"], "CRITICAL_DANGER_ALARM")
        self.assertTrue(breach["is_breach"])
        self.assertEqual(breach["target_ops"], "Agent_Domain_小馬")

    def test_03_planetary_l2_lossless(self):
        pipeline = PlanetaryDemoPipeline()
        res = pipeline.execute_planetary_telemetry_transfer()
        self.assertEqual(res["status"], "PLANETARY_LINK_SUCCESS")
        self.assertGreaterEqual(res["entanglement_fidelity"], 0.9980)
        self.assertLessEqual(res["doppler_jitter_ps"], 0.50)


if __name__ == '__main__':
    unittest.main()
