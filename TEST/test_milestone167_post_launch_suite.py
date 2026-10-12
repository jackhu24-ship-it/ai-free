# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from dev_portal_live_dash import build_dev_portal_dashboard
from customer_demo_scheduler import CustomerDemoScheduler
from survey_automation_bot import SurveyAutomationBot


class TestMilestone167PostLaunchSuite(unittest.TestCase):
    def test_01_grafana_dashboard_template_exists(self):
        tpl_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'charts', 'customer-demo-scheduler', 'templates', 'grafana-dashboard.yaml'))
        self.assertTrue(os.path.exists(tpl_path))

    def test_02_post_launch_review_doc_exists(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'reviews', '20260902_POST_LAUNCH_REVIEW_AND_STAKEHOLDER_REPORT.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_03_customer_nps_survey_flow(self):
        bot = SurveyAutomationBot()
        rec = bot.record_survey_response("STAKEHOLDER-01", "ESA_NASA", 10, "Flawless Post-Launch Metrics")
        self.assertEqual(rec["status"], "RESPONSE_STORED")
        self.assertEqual(rec["nps_score"], 10)


if __name__ == '__main__':
    unittest.main()
