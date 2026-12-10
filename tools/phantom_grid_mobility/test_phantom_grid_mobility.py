#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: TITANIUM MOBILITY & MAAS DISPATCH BRAIN
Unit Test Suite  —  test_phantom_grid_mobility.py
Standard: PG-ARCH-MAAS-ROUTING-2026
Target: Hotai AI Hackathon 2026 (和泰集團 ✕ Google Cloud)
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

import phantom_grid_mobility as pgm


class TestMobilityBannerAndConstants(unittest.TestCase):
    def test_banner_content(self):
        self.assertIn("PHANTOM GRID", pgm.BANNER)
        self.assertIn("TITANIUM MOBILITY", pgm.BANNER)
        self.assertIn("Jack Hu", pgm.BANNER)
        self.assertEqual(pgm.VERSION, "1.0.0-PROD")
        self.assertEqual(pgm.STANDARD, "PG-ARCH-MAAS-ROUTING-2026")
        self.assertIn("和泰", pgm.TARGET_HACKATHON)

    def test_print_banner_no_error(self):
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            pgm._print_banner()
        self.assertIn("TITANIUM MOBILITY", buf.getvalue())

    def test_emission_factors_sanity(self):
        # Baseline ICE car must be higher than all sustainable modes
        base_ice = pgm.EMISSION_FACTORS["BASE_ICE_CAR"]
        self.assertGreater(base_ice, pgm.EMISSION_FACTORS["YOXI_HYBRID_TAXI"])
        self.assertGreater(base_ice, pgm.EMISSION_FACTORS["IRENT_CAR_EV"])
        self.assertGreater(base_ice, pgm.EMISSION_FACTORS["MRT_SUBWAY"])
        self.assertGreater(base_ice, pgm.EMISSION_FACTORS["HSR_TRAIN"])
        self.assertEqual(pgm.EMISSION_FACTORS["WALK_YOUBIKE"], 0.0)


class TestGraphTopology(unittest.TestCase):
    def setUp(self):
        self.nodes, self.edges = pgm.build_taiwan_mobility_graph()

    def test_nodes_exist(self):
        self.assertIn("TPE_MAIN", self.nodes)
        self.assertIn("HC_SCIENCE_PARK", self.nodes)
        self.assertIn("KHH_ZOUYING", self.nodes)
        self.assertGreaterEqual(len(self.nodes), 10)

    def test_edges_exist_and_connected(self):
        self.assertGreater(len(self.edges), 15)
        for e in self.edges:
            self.assertIn(e.source_id, self.nodes)
            self.assertIn(e.target_id, self.nodes)
            self.assertGreater(e.distance_km, 0)
            self.assertGreater(e.base_time_min, 0)


class TestPeakMultiplier(unittest.TestCase):
    def test_morning_peak(self):
        self.assertAlmostEqual(pgm.get_peak_multiplier("08:30"), 1.45)
        self.assertAlmostEqual(pgm.get_peak_multiplier("07:45"), 1.45)

    def test_evening_peak(self):
        self.assertAlmostEqual(pgm.get_peak_multiplier("18:15"), 1.55)

    def test_offpeak_night(self):
        self.assertAlmostEqual(pgm.get_peak_multiplier("23:30"), 0.85)
        self.assertAlmostEqual(pgm.get_peak_multiplier("03:00"), 0.85)

    def test_normal_hours(self):
        self.assertAlmostEqual(pgm.get_peak_multiplier("14:00"), 1.05)

    def test_invalid_string_fallback(self):
        # Fallback to default
        self.assertIsInstance(pgm.get_peak_multiplier("invalid_time"), float)


class TestRouterAlgorithm(unittest.TestCase):
    def setUp(self):
        self.nodes, self.edges = pgm.build_taiwan_mobility_graph()
        self.router = pgm.MultiModalRouter(self.nodes, self.edges)

    def test_route_taipei_to_hsinchu_science_park_balanced(self):
        itin = self.router.find_route("TPE_MAIN", "HC_SCIENCE_PARK", "08:30", "balanced")
        self.assertIsNotNone(itin)
        self.assertEqual(itin.origin_id, "TPE_MAIN")
        self.assertEqual(itin.destination_id, "HC_SCIENCE_PARK")
        self.assertGreater(itin.total_distance_km, 30.0)
        self.assertGreater(itin.total_time_min, 20.0)
        self.assertGreater(itin.total_cost_ntd, 50.0)
        self.assertGreater(itin.saved_carbon_g, 0.0)
        self.assertGreaterEqual(itin.green_karma_points, 10)
        self.assertGreater(len(itin.segments), 0)

    def test_route_preferences_variations(self):
        for pref in ["fast", "cheap", "eco", "balanced"]:
            itin = self.router.find_route("TPE_MAIN", "HC_SCIENCE_PARK", "12:00", pref)
            self.assertIsNotNone(itin)
            self.assertEqual(itin.preference, pref)

    def test_non_existent_nodes(self):
        itin = self.router.find_route("UNKNOWN_NODE", "TPE_MAIN")
        self.assertIsNone(itin)
        itin2 = self.router.find_route("TPE_MAIN", "UNKNOWN_DEST")
        self.assertIsNone(itin2)

    def test_heuristic_calculation(self):
        h = self.router.heuristic("TPE_MAIN", "KHH_ZOUYING")
        self.assertGreater(h, 50.0)  # > 50 mins at 200 km/h for ~300km


class TestFleetRebalancing(unittest.TestCase):
    def setUp(self):
        self.nodes, _ = pgm.build_taiwan_mobility_graph()

    def test_rebalancing_actions_generated(self):
        actions = pgm.run_fleet_rebalancing(self.nodes)
        self.assertEqual(len(actions), len(self.nodes))
        statuses = {a.status for a in actions}
        self.assertTrue(statuses.issubset({"SURPLUS", "DEFICIT", "BALANCED"}))

        for a in actions:
            self.assertIn(a.station_id, self.nodes)
            self.assertIsInstance(a.incentive_karma, int)
            self.assertGreater(len(a.recommended_action), 5)


class TestSvgHeatmapGenerator(unittest.TestCase):
    def setUp(self):
        self.nodes, self.edges = pgm.build_taiwan_mobility_graph()
        self.actions = pgm.run_fleet_rebalancing(self.nodes)

    def test_generate_svg_validity(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            svg_path = Path(tmpdir) / "test_map.svg"
            pgm.generate_mobility_heatmap_svg(self.nodes, self.edges, self.actions, svg_path)
            self.assertTrue(svg_path.exists())
            content = svg_path.read_text(encoding="utf-8")

            # Check required SVG tags and compliance
            self.assertIn("<svg", content)
            self.assertIn("viewBox=\"0 0 1000 650\"", content)
            self.assertIn("PHANTOM GRID", content)
            self.assertIn("和泰集團", content)
            self.assertIn("</svg>", content)

            # XML parse test
            root = ET.fromstring(content)
            self.assertEqual(root.tag.split("}")[-1], "svg")


class TestGreenCertificate(unittest.TestCase):
    def setUp(self):
        self.nodes, self.edges = pgm.build_taiwan_mobility_graph()
        self.router = pgm.MultiModalRouter(self.nodes, self.edges)
        self.itin = self.router.find_route("TPE_MAIN", "HC_SCIENCE_PARK", "08:30", "eco")

    def test_certificate_fields(self):
        cert = pgm.generate_green_certificate(self.itin)
        self.assertIn("certificate_id", cert)
        self.assertTrue(cert["certificate_id"].startswith("PG-HOTAI-CO2-"))
        self.assertEqual(cert["standard"], "ISO 14064-1 / GHG Protocol Scope 3 Category 7")
        self.assertGreater(cert["avoided_carbon_emissions_g_co2"], 0.0)
        self.assertIn("verifier_signature", cert)
        self.assertEqual(len(cert["verifier_signature"]), 64)


class TestCliInterface(unittest.TestCase):
    def test_cli_info(self):
        buf = io.StringIO()
        with patch("sys.stdout", buf), patch("sys.argv", ["pg-mobility", "info"]):
            pgm.main()
        self.assertIn("1.0.0-PROD", buf.getvalue())
        self.assertIn("PG-ARCH-MAAS-ROUTING-2026", buf.getvalue())

    def test_cli_route_execution(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_json = str(Path(tmpdir) / "route.json")
            with patch("sys.argv", [
                "pg-mobility", "route",
                "--origin", "TPE_MAIN",
                "--destination", "HC_SCIENCE_PARK",
                "--out-json", out_json
            ]):
                pgm.main()
            self.assertTrue(os.path.exists(out_json))
            with open(out_json, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["origin_id"], "TPE_MAIN")

    def test_cli_rebalance_execution(self):
        buf = io.StringIO()
        with patch("sys.stdout", buf), patch("sys.argv", ["pg-mobility", "rebalance"]):
            pgm.main()
        self.assertIn("和泰 iRent / yoxi", buf.getvalue())

    def test_cli_chart_execution(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_svg = str(Path(tmpdir) / "test_chart.svg")
            with patch("sys.argv", ["pg-mobility", "chart", "--out-svg", out_svg]):
                pgm.main()
            self.assertTrue(os.path.exists(out_svg))

    def test_cli_report_execution(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_json = str(Path(tmpdir) / "report.json")
            with patch("sys.argv", ["pg-mobility", "report", "--out-json", out_json]):
                pgm.main()
            self.assertTrue(os.path.exists(out_json))
            with open(out_json, "r", encoding="utf-8") as f:
                report = json.load(f)
            self.assertIn("network_nodes_count", report)
            self.assertIn("verified_green_certificate", report)


class TestStressAndTemporalCycles(unittest.TestCase):
    def setUp(self):
        self.nodes, self.edges = pgm.build_taiwan_mobility_graph()
        self.router = pgm.MultiModalRouter(self.nodes, self.edges)

    def test_24_hour_peak_variation_curve(self):
        times = [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 30)]
        for t in times:
            mult = pgm.get_peak_multiplier(t)
            self.assertGreaterEqual(mult, 0.85)
            self.assertLessEqual(mult, 1.55)

    def test_origin_equals_destination(self):
        itin = self.router.find_route("TPE_MAIN", "TPE_MAIN", "08:30")
        self.assertIsNotNone(itin)
        self.assertEqual(itin.total_distance_km, 0.0)
        self.assertEqual(itin.total_time_min, 0.0)
        self.assertEqual(len(itin.segments), 0)

    def test_all_pair_reachability_sample(self):
        targets = ["TPE_MAIN", "TPE_CITYHALL", "TY_QINGPU", "HC_SCIENCE_PARK"]
        for o in targets:
            for d in targets:
                itin = self.router.find_route(o, d, "10:00", "balanced")
                self.assertIsNotNone(itin)
                self.assertEqual(itin.origin_id, o)
                self.assertEqual(itin.destination_id, d)

    def test_rebalancing_surplus_deficit_thresholds(self):
        # Alter a node capacity to force surplus / deficit
        custom_nodes, _ = pgm.build_taiwan_mobility_graph()
        custom_nodes["TPE_MAIN"].capacity = 100
        custom_nodes["TPE_MAIN"].current_irent_cars = 90  # Huge surplus
        custom_nodes["TY_QINGPU"].capacity = 100
        custom_nodes["TY_QINGPU"].current_irent_cars = 2   # Huge deficit

        actions = pgm.run_fleet_rebalancing(custom_nodes)
        act_map = {a.station_id: a for a in actions}

        self.assertEqual(act_map["TPE_MAIN"].status, "SURPLUS")
        self.assertGreater(act_map["TPE_MAIN"].discount_rate_pct, 0.0)

        self.assertEqual(act_map["TY_QINGPU"].status, "DEFICIT")
        self.assertGreaterEqual(act_map["TY_QINGPU"].incentive_karma, 50)


if __name__ == "__main__":
    unittest.main()

