# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from coverage_and_quality_gate import run_security_and_coverage_gate
from package_helm_release import package_helm_chart
from cost_report_mailer import CostReportMailer
from datalake_lakehouse_bridge import DatalakeLakehouseBridge


class TestMilestones171To175Suite(unittest.TestCase):
    def test_m171_demo_docs_and_broadcast(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'demo-2026-09-01.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_m172_security_and_coverage_gate(self):
        gate = run_security_and_coverage_gate()
        self.assertEqual(gate["status"], "SECURITY_AND_COVERAGE_GATE_PASSED")
        self.assertGreaterEqual(gate["coverage_pct"], 95.0)

    def test_m173_oss_packaging(self):
        pkg = package_helm_chart()
        self.assertTrue(os.path.exists(pkg))
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'SECURITY.md')))
        self.assertTrue(os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'LICENSE')))

    def test_m174_cost_report_mailer(self):
        mailer = CostReportMailer()
        digest = mailer.generate_periodic_financial_digest()
        self.assertEqual(digest["discount_achieved_pct"], 68.4)
        self.assertEqual(digest["spot_preemption_failures"], 0)

    def test_m175_lakehouse_bridge_and_whitepaper(self):
        bridge = DatalakeLakehouseBridge()
        res = bridge.stream_telemetry_to_lakehouse(3)
        self.assertEqual(res["status"], "DATALAKE_INGESTION_SUCCESS")
        self.assertEqual(res["total_records_ingested"], 3)
        wp_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'whitepaper', '20260905_STARCHAIN_ENTERPRISE_PQC_L2_WHITEPAPER.md'))
        self.assertTrue(os.path.exists(wp_path))


if __name__ == '__main__':
    unittest.main()
