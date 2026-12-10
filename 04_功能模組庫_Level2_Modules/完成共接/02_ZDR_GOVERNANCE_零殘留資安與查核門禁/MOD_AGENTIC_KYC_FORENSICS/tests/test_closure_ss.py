import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from kyc_forensics_engine import (
    AgenticKycForensicsEngine,
    VramCircuitBreakerError,
    verify_tw_tax_id,
)


class TestAgenticKycForensicsSS(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = AgenticKycForensicsEngine()
        self.clean_doc = bytes([(i * 7 + 40) % 64 + 90 for i in range(256)])
        # High-contrast spliced tamper payload (alternating 0x00 and 0xFF blocks)
        self.tampered_doc = (b"\x00" * 32 + b"\xff" * 32) * 4

    def test_valid_certification_and_zdr(self) -> None:
        self.assertTrue(verify_tw_tax_id("04595257"))
        res = self.engine.evaluate(
            self.clean_doc, "04595257", "2024-01-01", "2027-06-01", "2026-12-03"
        )
        self.assertEqual(res.verdict, "ZKP_CERTIFIED")
        self.assertTrue(res.formal_valid)
        self.assertTrue(res.zdr_zero_verified)
        self.assertFalse(res.reverify_triggered)
        self.assertEqual(len(res.zk_commitment), 64)

    def test_date_inversion_and_bad_tax_id_rejected(self) -> None:
        res_date = self.engine.evaluate(
            self.clean_doc, "04595257", "2028-01-01", "2027-01-01", "2026-12-03"
        )
        self.assertEqual(res_date.verdict, "Z3_UNSAT_REJECT")
        self.assertEqual(res_date.reason, "Z3_UNSAT_DATE_INVERSION")
        self.assertTrue(res_date.zdr_zero_verified)

        res_tax = self.engine.evaluate(
            self.clean_doc, "12345678", "2024-01-01", "2027-06-01", "2026-12-03"
        )
        self.assertEqual(res_tax.verdict, "Z3_UNSAT_REJECT")
        self.assertEqual(res_tax.reason, "Z3_UNSAT_TAX_ID_CHECKSUM")

    def test_tamper_quarantine_and_ttl_proactive_alert(self) -> None:
        res_tamper = self.engine.evaluate(
            self.tampered_doc, "04595257", "2024-01-01", "2027-06-01", "2026-12-03"
        )
        self.assertEqual(res_tamper.verdict, "TAMPER_QUARANTINE")
        self.assertTrue(res_tamper.damping_applied)
        self.assertTrue(res_tamper.zdr_zero_verified)

        res_ttl = self.engine.evaluate(
            self.clean_doc, "04595257", "2024-01-01", "2026-12-20", "2026-12-03"
        )
        self.assertEqual(res_ttl.verdict, "ZKP_CERTIFIED")
        self.assertTrue(res_ttl.reverify_triggered)

    def test_vram_50gb_hard_fuse(self) -> None:
        with self.assertRaises(VramCircuitBreakerError):
            self.engine.evaluate(
                self.clean_doc, "04595257", "2024-01-01", "2027-06-01", "2026-12-03", current_vram_gb=50.5
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
