# -*- coding: utf-8 -*-
import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))

from phase6_opt_compliance_tracker import Phase6ComplianceTracker


class TestPhase6OptComplianceSuite(unittest.TestCase):
    def test_tracker_execution(self):
        tracker = Phase6ComplianceTracker()
        report = tracker.audit_phase6_readiness()
        self.assertEqual(report["overall_status"], "PHASE_6_EXECUTION_AND_COMPLIANCE_ON_TRACK")
        self.assertTrue(report["all_kpis_met"])
        self.assertEqual(report["target_version"], "v0.5.0-opt")
        self.assertLessEqual(report["milestones"]["embodied_agent_retraining"]["inference_latency_ms"], 150.0)
        self.assertGreaterEqual(report["milestones"]["embodied_agent_retraining"]["grasp_label_success_rate_pct"], 85.0)
        self.assertLess(report["milestones"]["security_penetration_audit"]["max_cvss"], 4.0)

    def test_kickoff_minutes_exist(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'meetings', '20260901_PHASE6_KICKOFF_MEETING_MINUTES.md'))
        self.assertTrue(os.path.exists(doc_path))


if __name__ == '__main__':
    unittest.main()
