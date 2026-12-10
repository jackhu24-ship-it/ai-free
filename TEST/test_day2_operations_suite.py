# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))

from check_prod_health import check_prod_health
from gather_metrics import gather_prod_metrics
from backup_prod_snapshot import backup_prod_snapshot
from generate_postmortem import generate_postmortem
from schedule_compliance_checker import run_scheduled_compliance
from terminal_auto_close import audit_zero_desktop_hygiene


class TestDay2OperationsSuite(unittest.TestCase):
    def test_obj1_prod_health_and_metrics(self):
        health = check_prod_health()
        self.assertEqual(health["overall_status"], "HEALTHY_100_PERCENT_UPTIME")
        self.assertEqual(health["error_rate_pct"], 0.0)
        self.assertGreaterEqual(health["uptime_pct"], 99.0)
        
        metrics = gather_prod_metrics()
        self.assertEqual(metrics["status"], "METRICS_SNAPSHOT_CAPTURED")

    def test_obj2_backup_snapshot_and_rollback(self):
        plan = backup_prod_snapshot()
        self.assertEqual(plan["status"], "SNAPSHOT_AND_ROLLBACK_PLAN_READY")
        self.assertLess(plan["size_mb"], 500.0)
        self.assertTrue(len(plan["snapshot_sha256"]) == 64)

    def test_obj3_postmortem_generation(self):
        pm_path = generate_postmortem()
        self.assertTrue(os.path.exists(pm_path))

    def test_obj4_compliance_and_terminal_hygiene(self):
        comp = run_scheduled_compliance()
        self.assertEqual(comp["status"], "COMPLIANCE_CROSS_CHECK_PASSED")
        
        hygiene = audit_zero_desktop_hygiene()
        self.assertEqual(hygiene["compliance"], "100%_PASS")

    def test_obj5_roadmap_exists(self):
        roadmap_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'roadmap.md'))
        self.assertTrue(os.path.exists(roadmap_path))


if __name__ == '__main__':
    unittest.main()
