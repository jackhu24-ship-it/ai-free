#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 08 Audit Receipt Verification Test (Rule 65 WORM Gate)
Asserts:
1. audit_receipt.json exists and is valid JSON.
2. Contains receipt_id with 'PG-RECEIPT-' prefix.
3. Tournament ID == '18'.
4. Hardware invariants adhere strictly to <= 50.0 GB VRAM limit and 0.00 MB ZDR residual.
5. All 18 candidate frontier models are verified.
6. All 10 drawers report 'PASS'.
7. Dual signatories Jack Hu and Xiaomi are present.
"""

import os
import json
import unittest

class TestAuditReceipt(unittest.TestCase):
    def setUp(self):
        self.receipts_dir = os.path.dirname(os.path.abspath(__file__))
        self.receipt_path = os.path.join(self.receipts_dir, "audit_receipt.json")

    def test_receipt_file_exists(self):
        self.assertTrue(os.path.exists(self.receipt_path), "audit_receipt.json must exist.")

    def test_json_validity_and_receipt_id(self):
        with open(self.receipt_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(data.get("tournament_id"), "18")
        self.assertTrue(data.get("receipt_id", "").startswith("PG-RECEIPT-"))

    def test_hardware_invariants(self):
        with open(self.receipt_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        hw = data.get("hardware_invariants", {})
        self.assertLessEqual(hw.get("peak_vram_recorded_gb", 999.0), 50.0)
        self.assertEqual(hw.get("zdr_residual_memory_mb"), 0.00)
        self.assertEqual(hw.get("zdr_wipe_passes"), 2)

    def test_candidate_models_and_drawers(self):
        with open(self.receipt_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        models = data.get("candidate_models_verified", [])
        self.assertEqual(len(models), 18)

        drawers = data.get("drawers_compliance", {})
        self.assertEqual(len(drawers), 10)
        for d_name, status in drawers.items():
            self.assertEqual(status, "PASS", f"Drawer {d_name} must be PASS")

    def test_dual_signatories(self):
        with open(self.receipt_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        sig = data.get("signatories", {})
        self.assertIn("Jack Hu", sig.get("supreme_commander", ""))
        self.assertIn("Xiaomi", sig.get("chief_of_staff_commander", ""))

if __name__ == "__main__":
    unittest.main()
