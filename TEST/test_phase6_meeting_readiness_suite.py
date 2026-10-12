# -*- coding: utf-8 -*-
import unittest
import json
import os


class TestPhase6MeetingReadinessSuite(unittest.TestCase):
    def test_meeting_minutes_exist(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'meetings', '20260830_PHASE6_REQUIREMENT_EVALUATION_MEETING_MINUTES.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_resource_allocation_manifest(self):
        json_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'meetings', 'phase6_resource_allocation_manifest.json'))
        self.assertTrue(os.path.exists(json_path))
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data["status"], "PHASE_6_MEETING_CHARTER_APPROVED")
        self.assertEqual(data["resource_allocation"]["helper_a03"]["allocated_hours"], 120)
        self.assertEqual(data["resource_allocation"]["architect_kai"]["allocated_hours"], 150)
        self.assertEqual(data["resource_allocation"]["ai_shen"]["allocated_gpu_hours"], 600)
        self.assertEqual(data["resource_allocation"]["astronomy_ma"]["allocated_storage_rate_tb_per_month"], 1.0)
        self.assertEqual(data["resource_allocation"]["security_o"]["allocated_audit_hours"], 200)
        self.assertLessEqual(data["kpis"]["security_audit_max_cvss"], 4.0)


if __name__ == '__main__':
    unittest.main()
