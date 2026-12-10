# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from customer_demo_scheduler import CustomerDemoScheduler


class TestCustomerDemoScheduler(unittest.TestCase):
    def setUp(self):
        self.scheduler = CustomerDemoScheduler()

    def test_customer_demo_lifecycle(self):
        sess = self.scheduler.create_customer_session(customer_org="ESA_Science_Team")
        self.assertTrue(sess["session_id"].startswith("DEMO-"))
        self.assertEqual(sess["status"], "LIVE_ACTIVE")

        step_res = self.scheduler.execute_live_demo_step(sess["session_id"], "Crab_Nebula_Customer_View")
        self.assertEqual(step_res["execution_status"], "CUSTOMER_DEMO_TRIAL_SUCCESS")
        self.assertTrue(step_res["trial_details"]["source_tx_hash"].startswith("0x"))
        self.assertLessEqual(step_res["trial_details"]["e2e_latency_ms"], 300.0)

        closed = self.scheduler.close_customer_session(sess["session_id"])
        self.assertEqual(closed["status"], "COMPLETED_SEALED")
        self.assertEqual(closed["trials_run"], 1)


if __name__ == '__main__':
    unittest.main()
