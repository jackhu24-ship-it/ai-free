# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from survey_automation_bot import SurveyAutomationBot
from dev_portal_live_dash import build_dev_portal_dashboard
from planetary_demo_pipeline import PlanetaryDemoPipeline


class TestAllFiveOptionsSuite(unittest.TestCase):
    def test_option_2_dev_portal(self):
        portal_path = build_dev_portal_dashboard()
        self.assertTrue(os.path.exists(portal_path))

    def test_option_4_survey_bot_and_db(self):
        bot = SurveyAutomationBot()
        disp = bot.dispatch_slack_notification("DEMO-TEST", "NASA_JPL")
        self.assertEqual(disp["status"], "DISPATCH_SUCCESS")
        rec = bot.record_survey_response("DEMO-TEST", "NASA_JPL", 10, "Great PQC demo")
        self.assertEqual(rec["status"], "RESPONSE_STORED")
        self.assertTrue(rec["tx_hash"].startswith("0x"))

    def test_option_5_planetary_link(self):
        pipeline = PlanetaryDemoPipeline()
        res = pipeline.execute_planetary_telemetry_transfer()
        self.assertEqual(res["status"], "PLANETARY_LINK_SUCCESS")
        self.assertEqual(res["entanglement_fidelity"], 0.9988)
        self.assertEqual(res["doppler_jitter_ps"], 0.38)


if __name__ == '__main__':
    unittest.main()
