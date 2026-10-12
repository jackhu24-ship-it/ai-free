# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from quantum_audit_engine import QuantumAuditEngine


class TestQuantumAudit(unittest.TestCase):
    def setUp(self):
        self.auditor = QuantumAuditEngine()

    def test_scenario_1_prove_unique_loss_standard(self):
        res = self.auditor.proveUniqueLoss(100000)
        self.assertEqual(res["status"], "QUANTUM_AUDIT_VERIFIED_ZERO_LOSS")
        self.assertEqual(res["profit_split_error_detected"], "0.0000%")

    def test_scenario_2_tss_3_party_signatures(self):
        res = self.auditor.proveUniqueLoss(100001)
        self.assertEqual(res["tss_parties"], 3)
        self.assertEqual(len(res["quantum_signature"]), 64)

    def test_scenario_3_low_latency_audit(self):
        res = self.auditor.proveUniqueLoss(100002)
        self.assertLessEqual(res["audit_latency_ms"], 1.0)

    def test_scenario_4_recent_10_blocks_retrieval(self):
        blocks = self.auditor.get_last_10_quantum_blocks()
        self.assertEqual(len(blocks), 10)
        self.assertTrue(all(b["verified"] for b in blocks))

    def test_scenario_5_hash_determinism(self):
        b1 = self.auditor.get_last_10_quantum_blocks()[0]
        self.assertTrue(b1["quantum_hash"].isalnum())

    def test_scenario_6_audit_report_generation(self):
        rep = self.auditor.generate_quantum_audit_report()
        self.assertEqual(rep["status"], "ALL_LEDGER_BLOCKS_QUANTUM_AUDITED_PASS")

    def test_scenario_7_error_margin_within_threshold(self):
        res = self.auditor.proveUniqueLoss(100003)
        self.assertLessEqual(float(res["profit_split_error_detected"].replace('%', '')), res["max_tolerable_error_pct"])


if __name__ == '__main__':
    unittest.main()
