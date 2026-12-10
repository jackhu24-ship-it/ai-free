# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 08 Audit Receipt Test Suite
Validates WORM (Write Once Read Many) audit receipt schema, hash seal, and invariants.
"""
import os
import json
import re
import unittest

class TestAuditReceipt(unittest.TestCase):
    def setUp(self):
        self.receipt_dir = os.path.dirname(os.path.abspath(__file__))
        self.receipt_path = os.path.join(self.receipt_dir, "audit_receipt.json")

    def test_receipt_exists_and_valid_json(self):
        self.assertTrue(os.path.exists(self.receipt_path), "audit_receipt.json does not exist")
        with open(self.receipt_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertIn("receipt_id", data)
        self.assertTrue(data["receipt_id"].startswith("PG-RECEIPT-0x"))

    def test_invariants_conformity(self):
        with open(self.receipt_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        inv = data.get("invariants", {})
        self.assertTrue(inv.get("rule_65_tri_standard_verified"), "Rule 65 tri-standard not verified")
        self.assertEqual(inv.get("vram_fuse_limit_gb"), 50.0, "VRAM fuse limit must be 50.0 GB")
        self.assertEqual(inv.get("zdr_residual_mb"), 0.00, "ZDR residual must be 0.00 MB")
        self.assertTrue(inv.get("all_drawer_tests_passed"), "all_drawer_tests_passed must be True")

    def test_worm_seal_hash(self):
        with open(self.receipt_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        seal_hash = data.get("worm_seal_hash", "")
        self.assertTrue(re.match(r'^[a-f0-9]{64}$', seal_hash), "WORM seal hash must be a 64-char hex string")

if __name__ == "__main__":
    unittest.main()
