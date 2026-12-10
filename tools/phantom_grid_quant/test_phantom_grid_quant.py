#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: TITANIUM QUANTUM SENTINEL
Unit Test Suite  —  test_phantom_grid_quant.py
Standard: PG-ARCH-QUANT-HFT-2026
Target: WEEX AI Wars II ($200,000 USD / DoraHacks)
"""

import io
import json
import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

# Ensure module is importable
_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

import phantom_grid_quant as pgq


class TestQuantBannerAndMetadata(unittest.TestCase):
    def test_banner_content(self):
        self.assertIn("PHANTOM GRID", pgq.BANNER)
        self.assertIn("TITANIUM QUANTUM", pgq.BANNER)
        self.assertIn("Jack Hu", pgq.BANNER)
        self.assertEqual(pgq.VERSION, "1.0.0-PROD")
        self.assertEqual(pgq.STANDARD, "PG-ARCH-QUANT-HFT-2026")
        self.assertIn("WEEX", pgq.TARGET_HACKATHON)

    def test_print_banner_no_error(self):
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            pgq._print_banner()
        self.assertIn("TITANIUM QUANTUM", buf.getvalue())


class TestOrderAndOrderBook(unittest.TestCase):
    def setUp(self):
        self.ob = pgq.OrderBook("BTC/USDT")

    def test_order_properties(self):
        o = pgq.Order("O1", "BTC/USDT", "BUY", "LIMIT", 65000.0, 1.5, 1000)
        self.assertEqual(o.remaining_qty, 1.5)
        self.assertFalse(o.is_filled)
        o.filled_qty = 1.5
        self.assertTrue(o.is_filled)
        self.assertEqual(o.remaining_qty, 0.0)

    def test_add_passive_orders(self):
        self.ob.add_order(pgq.Order("B1", "BTC/USDT", "BUY", "LIMIT", 64900.0, 1.0, 1000))
        self.ob.add_order(pgq.Order("A1", "BTC/USDT", "SELL", "LIMIT", 65100.0, 1.0, 1001))

        self.assertEqual(self.ob.get_best_bid(), 64900.0)
        self.assertEqual(self.ob.get_best_ask(), 65100.0)
        self.assertEqual(self.ob.get_mid_price(), 65000.0)

    def test_matching_price_time_fifo(self):
        # Two ask orders at same price
        self.ob.add_order(pgq.Order("A1", "BTC/USDT", "SELL", "LIMIT", 65000.0, 0.5, 1000))
        self.ob.add_order(pgq.Order("A2", "BTC/USDT", "SELL", "LIMIT", 65000.0, 0.5, 1001))

        # Incoming crossing buy order
        trades = self.ob.add_order(pgq.Order("B1", "BTC/USDT", "BUY", "LIMIT", 65000.0, 0.8, 1002))
        self.assertEqual(len(trades), 2)
        # First trade against A1 (FIFO)
        self.assertEqual(trades[0].maker_order_id, "A1")
        self.assertEqual(trades[0].quantity, 0.5)
        # Second trade against A2
        self.assertEqual(trades[1].maker_order_id, "A2")
        self.assertAlmostEqual(trades[1].quantity, 0.3)

    def test_cancel_order(self):
        self.ob.add_order(pgq.Order("B1", "BTC/USDT", "BUY", "LIMIT", 64800.0, 2.0, 1000))
        self.assertTrue(self.ob.cancel_order("B1"))
        self.assertIsNone(self.ob.get_best_bid())
        self.assertFalse(self.ob.cancel_order("NON_EXISTENT"))

    def test_depth_snapshot(self):
        for i in range(1, 6):
            self.ob.add_order(pgq.Order(f"B{i}", "BTC/USDT", "BUY", "LIMIT", 64000.0 + i * 10, 0.5, 1000 + i))
            self.ob.add_order(pgq.Order(f"A{i}", "BTC/USDT", "SELL", "LIMIT", 65000.0 + i * 10, 0.5, 1000 + i))

        depth = self.ob.get_depth_snapshot(3)
        self.assertEqual(len(depth["bids"]), 3)
        self.assertEqual(len(depth["asks"]), 3)
        self.assertGreater(depth["bids"][0][0], depth["bids"][1][0])
        self.assertLess(depth["asks"][0][0], depth["asks"][1][0])


class TestAntiMevSentinel(unittest.TestCase):
    def setUp(self):
        self.sentinel = pgq.AntiMevSentinel(gas_spike_threshold_gwei=80.0)

    def test_normal_mempool_submission(self):
        assessment = self.sentinel.inspect_pending_bundle(
            target_order_size=0.1,
            current_mempool_gas_price=45.0,
            pool_liquidity=100.0,
        )
        self.assertFalse(assessment.is_threat_detected)
        self.assertEqual(assessment.recommended_action, "DIRECT_SUBMIT")

    def test_sandwich_attack_detection(self):
        # Warm up mempool with normal gas
        for _ in range(10):
            self.sentinel.inspect_pending_bundle(0.1, 40.0, 100.0)

        # Huge order size + huge gas spike
        assessment = self.sentinel.inspect_pending_bundle(
            target_order_size=3.0,
            current_mempool_gas_price=120.0,
            pool_liquidity=50.0,
        )
        self.assertTrue(assessment.is_threat_detected)
        self.assertEqual(assessment.threat_type, "SANDWICH_ATTACK")
        self.assertEqual(assessment.recommended_action, "ROUTE_PRIVATE_MEMPOOL")
        self.assertLessEqual(assessment.max_slippage_allowed_pct, 0.20)

    def test_flash_loan_imbalance(self):
        assessment = self.sentinel.inspect_pending_bundle(
            target_order_size=10.0,
            current_mempool_gas_price=45.0,
            pool_liquidity=50.0,  # 20% impact
        )
        self.assertTrue(assessment.is_threat_detected)
        self.assertEqual(assessment.threat_type, "FLASH_LOAN_IMBALANCE")
        self.assertEqual(assessment.recommended_action, "ABORT")


class TestAvellanedaStoikovModel(unittest.TestCase):
    def setUp(self):
        self.mm = pgq.AvellanedaStoikovMarketMaker(gamma=0.1, sigma=0.02, T=1.0)

    def test_neutral_inventory_quotes(self):
        self.mm.inventory_q = 0.0
        res_p, bid_p, ask_p = self.mm.compute_quotes(65000.0, 0.5)
        self.assertEqual(res_p, 65000.0)
        self.assertLess(bid_p, 65000.0)
        self.assertGreater(ask_p, 65000.0)
        self.assertAlmostEqual((bid_p + ask_p) / 2.0, 65000.0, delta=1.0)

    def test_long_inventory_skew(self):
        # When holding long inventory (q > 0), reservation price drops to attract sellers/buyers
        self.mm.inventory_q = 5.0
        res_p, bid_p, ask_p = self.mm.compute_quotes(65000.0, 0.5)
        self.assertLess(res_p, 65000.0)
        self.assertLess(bid_p, 65000.0)

    def test_short_inventory_skew(self):
        # When short inventory (q < 0), reservation price increases
        self.mm.inventory_q = -5.0
        res_p, bid_p, ask_p = self.mm.compute_quotes(65000.0, 0.5)
        self.assertGreater(res_p, 65000.0)


class TestBacktestEngine(unittest.TestCase):
    def test_run_simulation(self):
        metrics = pgq.run_high_frequency_backtest(
            num_ticks=100,
            initial_capital=50000.0,
            symbol="BTC/USDT",
        )
        self.assertEqual(metrics.total_ticks, 100)
        self.assertGreater(metrics.total_trades, 0)
        self.assertGreater(metrics.final_equity_usdt, 0)
        self.assertIsInstance(metrics.sharpe_ratio, float)
        self.assertGreaterEqual(metrics.max_drawdown_pct, 0.0)
        self.assertGreaterEqual(metrics.win_rate_pct, 0.0)
        self.assertLessEqual(metrics.win_rate_pct, 100.0)
        self.assertGreater(len(metrics.equity_curve), 0)


class TestSvgDepthGenerator(unittest.TestCase):
    def test_svg_generation_validity(self):
        metrics = pgq.run_high_frequency_backtest(num_ticks=50)
        ob = pgq.OrderBook("BTC/USDT")
        for i in range(1, 10):
            ob.add_order(pgq.Order(f"B{i}", "BTC/USDT", "BUY", "LIMIT", 65000.0 - i * 10, 0.5, 1000 + i))
            ob.add_order(pgq.Order(f"A{i}", "BTC/USDT", "SELL", "LIMIT", 65000.0 + i * 10, 0.5, 1000 + i))
        depth = ob.get_depth_snapshot(8)

        with tempfile.TemporaryDirectory() as tmpdir:
            svg_path = Path(tmpdir) / "depth.svg"
            pgq.generate_pnl_depth_svg(metrics, depth, svg_path)
            self.assertTrue(svg_path.exists())
            content = svg_path.read_text(encoding="utf-8")

            # Check valid XML and required tags
            self.assertIn("<svg", content)
            self.assertIn("viewBox=\"0 0 1000 650\"", content)
            self.assertIn("PHANTOM GRID", content)
            self.assertIn("WEEX AI WARS II", content)
            self.assertIn("</svg>", content)

            root = ET.fromstring(content)
            self.assertEqual(root.tag.split("}")[-1], "svg")


class TestCliInterface(unittest.TestCase):
    def test_cli_info(self):
        buf = io.StringIO()
        with patch("sys.stdout", buf), patch("sys.argv", ["pg-quant", "info"]):
            pgq.main()
        self.assertIn("1.0.0-PROD", buf.getvalue())
        self.assertIn("PG-ARCH-QUANT-HFT-2026", buf.getvalue())

    def test_cli_orderbook(self):
        buf = io.StringIO()
        with patch("sys.stdout", buf), patch("sys.argv", ["pg-quant", "orderbook", "--depth", "5"]):
            pgq.main()
        self.assertIn("L3 訂單簿深度快照", buf.getvalue())

    def test_cli_simulate(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_json = str(Path(tmpdir) / "sim.json")
            with patch("sys.argv", ["pg-quant", "simulate", "--ticks", "50", "--out-json", out_json]):
                pgq.main()
            self.assertTrue(os.path.exists(out_json))
            with open(out_json, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertIn("sharpe_ratio", data)

    def test_cli_chart(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_svg = str(Path(tmpdir) / "chart.svg")
            with patch("sys.argv", ["pg-quant", "chart", "--out-svg", out_svg]):
                pgq.main()
            self.assertTrue(os.path.exists(out_svg))

    def test_cli_report(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_json = str(Path(tmpdir) / "report.json")
            with patch("sys.argv", ["pg-quant", "report", "--out-json", out_json]):
                pgq.main()
            self.assertTrue(os.path.exists(out_json))
            with open(out_json, "r", encoding="utf-8") as f:
                rep = json.load(f)
            self.assertIn("performance_metrics", rep)
            self.assertIn("audit_signature", rep)


if __name__ == "__main__":
    unittest.main()
