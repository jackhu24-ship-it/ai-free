"""Real Cross-Module Sandbox Closure Test: PG-MOD-36 (real ezdxf) -> PG-MOD-32 (real SReportRunner 12p HTML)."""
import tempfile
import unittest
from pathlib import Path

from src.engine.cad_to_report_bridge import BridgeCircuitBreakerError, CADToReportBridge
from src.runner import AutoCADDocVaultRunner
from tests.test_closure import make_sample_dxf


class TestCADToPitchClosure(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cad_pitch_"))
        self.raw = make_sample_dxf(self.tmp / "panel_911976.dxf")
        self.bridge = CADToReportBridge()

    def test1_real_ezdxf_to_real_mod32_12p_deck(self):
        runner = AutoCADDocVaultRunner(self.tmp / "vault", self.tmp / "scratch", self.tmp / "audit")
        spec = {
            "title_block": {"project_code": "911976", "drawing_no": "CAB-01", "author": "JackHu"},
            "parts": [
                {"block": "CONN_23P", "part_no": "TE-23P", "x": 50, "y": 50},
                {"block": "CONN_23P", "part_no": "TE-23P", "x": 150, "y": 50},
            ],
        }
        vault_res = runner.run_pipeline([self.raw], spec, self.tmp / "out")
        deck_html = self.tmp / "out" / "pitch_12p.html"
        res = self.bridge.build_pitch_deck("911976 Harness Automation Proposal", vault_res, deck_html, skin="swiss_minimal")

        self.assertEqual(res["status"], "PITCH_DECK_GENERATED")
        self.assertEqual(res["slide_count"], 12)
        self.assertEqual(res["cost_metric"], "[TBD_FROM_VAULT]")
        self.assertTrue(deck_html.exists())
        html = deck_html.read_text(encoding="utf-8")
        self.assertEqual(html.count('class="slide"'), 12)
        self.assertIn("CONN_23P", html)
        self.assertIn("[TBD_FROM_VAULT]", html)
        self.assertIn("WORM-CERT-", html)

    def test2_unverified_vault_trips_breaker(self):
        with self.assertRaises(BridgeCircuitBreakerError):
            self.bridge.build_pitch_deck("Bad", {"zdr": {"status": "ZDR_FAILED", "residual_bytes": 10}}, self.tmp / "x.html")


if __name__ == "__main__":
    unittest.main(verbosity=2)
