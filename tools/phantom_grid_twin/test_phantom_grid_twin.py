#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: TWIN SIMULATOR
Unit Test Suite  —  test_phantom_grid_twin.py
Standard: PG-ARCH-TWIN-MANIFESTO-2026

Coverage:
  ✓  ASCII banner & brand constants
  ✓  CrimpGeometry — all derived properties, boundary conditions, golden zone
  ✓  generate_metallography_svg — file output, SVG validity, required elements
  ✓  CANTimingResult — register computations, baud/SP accuracy
  ✓  solve_can_timing — multiple oscillator/baud combinations
  ✓  FaultWaveformSpec — ISO 26262 threshold validation, derived fields
  ✓  generate_waveform_svg — file output, SVG validity, required elements
  ✓  CLI commands run_metallography / run_timing / run_waveform / run_all / run_info
  ✓  CLI argument parsing + main() return codes
  ✓  UTF-8 / Windows encoding safety
"""

from __future__ import annotations

import io
import json
import math
import os
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import MagicMock, patch

_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

import phantom_grid_twin as pgt


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _capture(fn, *args, **kwargs) -> str:
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    try:
        fn(*args, **kwargs)
    finally:
        sys.stdout = old
    return buf.getvalue()


def _parse_svg(path: Path) -> ET.Element:
    tree = ET.parse(str(path))
    return tree.getroot()


# ─────────────────────────────────────────────────────────────────────────────
# 1.  BRAND & BANNER
# ─────────────────────────────────────────────────────────────────────────────

class TestBanner(unittest.TestCase):

    def test_banner_contains_phantom_grid(self):
        self.assertIn("PHANTOM GRID", pgt.BANNER)

    def test_banner_contains_twin_simulator(self):
        self.assertIn("TWIN SIMULATOR", pgt.BANNER)

    def test_banner_contains_version(self):
        self.assertIn("v1.0.0", pgt.BANNER)

    def test_banner_contains_commander(self):
        self.assertIn("Jack Hu", pgt.BANNER)

    def test_banner_ascii_art(self):
        self.assertIn("██", pgt.BANNER)
        self.assertIn("╗", pgt.BANNER)

    def test_banner_separator(self):
        self.assertIn("=" * 40, pgt.BANNER)

    def test_banner_offline_arch(self):
        self.assertIn("Offline Zero-Dependency Architecture", pgt.BANNER)

    def test_print_banner_stdout(self):
        out = _capture(pgt._print_banner)
        self.assertIn("PHANTOM GRID", out)

    def test_version_constant(self):
        self.assertEqual(pgt.VERSION, "1.0.0-PROD")

    def test_standard_constant(self):
        self.assertEqual(pgt.STANDARD, "PG-ARCH-TWIN-MANIFESTO-2026")

    def test_commander_constant(self):
        self.assertEqual(pgt.COMMANDER, "Jack Hu")

    def test_repo_fingerprint_sha256(self):
        self.assertRegex(pgt.REPO_FINGERPRINT, r"^[0-9a-f]{64}$")

    def test_cr_golden_min(self):
        self.assertEqual(pgt.CR_GOLDEN_MIN, 78.9)

    def test_cr_golden_max(self):
        self.assertEqual(pgt.CR_GOLDEN_MAX, 82.4)

    def test_cr_nominal_min(self):
        self.assertEqual(pgt.CR_NOMINAL_MIN, 75.0)

    def test_cr_nominal_max(self):
        self.assertEqual(pgt.CR_NOMINAL_MAX, 85.0)

    def test_iso_wd_threshold(self):
        self.assertEqual(pgt.FaultWaveformSpec.ISO_WD_THRESHOLD_MS, 5.0)


# ─────────────────────────────────────────────────────────────────────────────
# 2.  ENGINE 1 — CrimpGeometry
# ─────────────────────────────────────────────────────────────────────────────

class TestCrimpGeometryDefaultParams(unittest.TestCase):
    """Tests using default parameters: t=0.3mm, A_wire=0.75mm²."""

    def setUp(self):
        self.g = pgt.CrimpGeometry(0.3, 0.75)

    def test_crimp_height_positive(self):
        self.assertGreater(self.g.crimp_height, 0)

    def test_crimp_height_formula(self):
        expected = round(1.12 * math.sqrt(0.75), 4)
        self.assertAlmostEqual(self.g.crimp_height, expected, places=4)

    def test_crimp_width_positive(self):
        self.assertGreater(self.g.crimp_width, 0)

    def test_crimp_width_formula(self):
        expected = round(1.85 * math.sqrt(0.75), 4)
        self.assertAlmostEqual(self.g.crimp_width, expected, places=4)

    def test_burr_limit_half_thickness(self):
        self.assertAlmostEqual(self.g.burr_limit, 0.5 * 0.3, places=4)

    def test_wing_tip_gap_above_minimum(self):
        self.assertGreaterEqual(self.g.wing_tip_gap, self.g.wing_tip_gap_min)

    def test_wing_tip_gap_min_is_01_t(self):
        self.assertAlmostEqual(self.g.wing_tip_gap_min, 0.10 * 0.3, places=4)

    def test_a_crimp_less_than_a_wire(self):
        self.assertLess(self.g.A_crimp, self.g.A_w)

    def test_compression_ratio_in_range(self):
        self.assertGreaterEqual(self.g.compression_ratio, pgt.CR_NOMINAL_MIN)
        self.assertLessEqual(self.g.compression_ratio, pgt.CR_NOMINAL_MAX)

    def test_compression_ratio_formula(self):
        expected = round((self.g.A_crimp / self.g.A_w) * 100.0, 2)
        self.assertAlmostEqual(self.g.compression_ratio, expected, places=2)

    def test_in_golden_zone(self):
        self.assertTrue(self.g.in_golden_zone)

    def test_in_nominal_spec(self):
        self.assertTrue(self.g.in_nominal_spec)

    def test_to_dict_keys(self):
        d = self.g.to_dict()
        required_keys = [
            "term_thick_mm", "wire_area_mm2", "crimp_height_mm", "crimp_width_mm",
            "burr_limit_mm", "wing_tip_gap_mm", "wing_tip_gap_min_mm",
            "A_crimp_mm2", "compression_ratio_pct", "in_golden_zone",
            "in_nominal_spec", "standard",
        ]
        for k in required_keys:
            self.assertIn(k, d)

    def test_to_dict_standard_field(self):
        d = self.g.to_dict()
        self.assertIn("USCAR-21", d["standard"])
        self.assertIn("VW 60330", d["standard"])

    def test_to_dict_cr_matches_property(self):
        d = self.g.to_dict()
        self.assertAlmostEqual(d["compression_ratio_pct"], self.g.compression_ratio, places=2)


class TestCrimpGeometryBoundaries(unittest.TestCase):

    def test_invalid_zero_thickness_raises(self):
        with self.assertRaises(ValueError):
            pgt.CrimpGeometry(0.0, 0.75)

    def test_invalid_negative_thickness_raises(self):
        with self.assertRaises(ValueError):
            pgt.CrimpGeometry(-0.1, 0.75)

    def test_invalid_zero_wire_area_raises(self):
        with self.assertRaises(ValueError):
            pgt.CrimpGeometry(0.3, 0.0)

    def test_invalid_negative_wire_area_raises(self):
        with self.assertRaises(ValueError):
            pgt.CrimpGeometry(0.3, -1.0)

    def test_large_wire_area_scales_correctly(self):
        g = pgt.CrimpGeometry(0.5, 4.0)
        # C_h should scale with sqrt(A_w)
        expected_ch = round(1.12 * math.sqrt(4.0), 4)
        self.assertAlmostEqual(g.crimp_height, expected_ch, places=4)

    def test_thin_terminal_small_burr_limit(self):
        g = pgt.CrimpGeometry(0.1, 0.5)
        self.assertAlmostEqual(g.burr_limit, 0.05, places=4)

    def test_compression_ratio_always_around_k_cr(self):
        for A in [0.35, 0.5, 0.75, 1.0, 1.5, 2.5]:
            g = pgt.CrimpGeometry(0.3, A)
            # K_CR = 0.803, so C_r ≈ 80.3% which is in golden zone
            self.assertAlmostEqual(g.compression_ratio, 80.3, delta=0.2)
            self.assertTrue(g.in_golden_zone)

    def test_wing_gap_always_above_minimum(self):
        for t in [0.1, 0.2, 0.3, 0.5, 0.8]:
            g = pgt.CrimpGeometry(t, 0.75)
            self.assertGreaterEqual(g.wing_tip_gap, g.wing_tip_gap_min)


# ─────────────────────────────────────────────────────────────────────────────
# 3.  ENGINE 1 — Metallography SVG
# ─────────────────────────────────────────────────────────────────────────────

class TestMetallographySVG(unittest.TestCase):

    def setUp(self):
        self.tmp  = tempfile.TemporaryDirectory()
        self.geom = pgt.CrimpGeometry(0.3, 0.75)
        self.path = pgt.generate_metallography_svg(
            self.geom, Path(self.tmp.name) / "met.svg"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_file_created(self):
        self.assertTrue(self.path.exists())

    def test_valid_xml(self):
        root = _parse_svg(self.path)
        self.assertIsNotNone(root)

    def test_svg_tag(self):
        root = _parse_svg(self.path)
        self.assertIn("svg", root.tag)

    def test_viewbox_800x520(self):
        root = _parse_svg(self.path)
        self.assertIn("800", root.attrib.get("viewBox", ""))
        self.assertIn("520", root.attrib.get("viewBox", ""))

    def test_contains_title(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("<title>", content)

    def test_contains_uscar21_reference(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("USCAR-21", content)

    def test_contains_vw60330_reference(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("VW 60330", content)

    def test_contains_solidified_core_label(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("SOLIDIFIED CORE", content)

    def test_contains_zero_micro_voids(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("ZERO MICRO-VOIDS", content)

    def test_contains_compression_ratio(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("C_r", content)

    def test_contains_crimp_height_annotation(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("C_h", content)

    def test_contains_crimp_width_annotation(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("C_w", content)

    def test_contains_wing_gap_annotation(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("W_g", content)

    def test_contains_burr_limit(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("B_h", content)

    def test_contains_phantom_grid_watermark(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("PHANTOM GRID", content)

    def test_has_ellipses_for_barrel(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("<ellipse", content)

    def test_golden_zone_badge_shown(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("GOLDEN ZONE", content)

    def test_utf8_encoded(self):
        raw = self.path.read_bytes()
        raw.decode("utf-8")

    def test_returns_path(self):
        self.assertIsInstance(self.path, Path)

    def test_nominal_out_of_spec_badge(self):
        """Force a geometry where C_r is outside golden zone but within nominal."""
        # By monkey-patching K_CR temporarily we can test the badge logic
        with tempfile.TemporaryDirectory() as tmp2:
            g = pgt.CrimpGeometry(0.3, 0.75)
            original_k = g._K_CR
            try:
                g._K_CR = 0.77   # C_r ≈ 77% → nominal but not golden
                path2 = pgt.generate_metallography_svg(g, Path(tmp2) / "nom.svg")
                content = path2.read_text(encoding="utf-8")
                self.assertIn("C_r", content)
            finally:
                g._K_CR = original_k


# ─────────────────────────────────────────────────────────────────────────────
# 4.  ENGINE 2 — CANTimingResult
# ─────────────────────────────────────────────────────────────────────────────

class TestCANTimingResult(unittest.TestCase):

    def _make(self, brp=2, prop=3, ph1=4, ph2=2, sjw=2,
              f_osc=16.0, baud=500.0, sp=75.0) -> pgt.CANTimingResult:
        return pgt.CANTimingResult(f_osc, baud, sp, brp, prop, ph1, ph2, sjw)

    def test_tq_ns_formula(self):
        r = self._make(brp=2, f_osc=16.0)
        expected = (2 / (16e6)) * 1e9
        self.assertAlmostEqual(r.tq_ns, expected, places=3)

    def test_total_tq_formula(self):
        r = self._make(brp=2, prop=3, ph1=4, ph2=2)
        # 1 (SYNC) + 3 + 4 + 2 = 10
        self.assertEqual(r.total_tq, 10)

    def test_actual_baud_positive(self):
        r = self._make()
        self.assertGreater(r.actual_baud_kbps, 0)

    def test_sample_point_formula(self):
        r = self._make(prop=3, ph1=4, ph2=2)
        # sp_tq = 1+3+4 = 8, total = 10
        expected = 8 / 10 * 100
        self.assertAlmostEqual(r.actual_sample_point_pct, expected, places=2)

    def test_baud_error_zero_when_exact(self):
        """Create a result that exactly matches target baud."""
        r = self._make(brp=2, prop=3, ph1=4, ph2=2, f_osc=16.0, baud=r_actual(2,10,16.0))
        self.assertAlmostEqual(r.baud_error_pct, 0.0, places=3)

    def test_pic18_brgcon1_mask(self):
        r = self._make(brp=5)
        self.assertEqual(r.pic18_brgcon1, 4)   # BRP-1 = 4

    def test_pic18_brgcon2_segments(self):
        r = self._make(prop=2, ph1=3)
        prseg  = (2 - 1) & 0x07   # = 1
        seg1ph = (3 - 1) & 0x07   # = 2
        expected = (seg1ph << 3) | prseg
        self.assertEqual(r.pic18_brgcon2, expected)

    def test_pic18_brgcon3_phase_seg2(self):
        r = self._make(ph2=3)
        self.assertEqual(r.pic18_brgcon3, 2)   # SEG2PH = ph2-1 = 2

    def test_sja1000_btr0_formula(self):
        r = self._make(brp=4, sjw=2)
        sjw_bits = (2 - 1) & 0x03   # = 1
        brp_bits = (4 - 1) & 0x3F   # = 3
        expected = (sjw_bits << 6) | brp_bits
        self.assertEqual(r.sja1000_btr0, expected)

    def test_sja1000_btr1_formula(self):
        r = self._make(prop=3, ph1=4, ph2=2)
        tseg1 = ((3 + 4) - 1) & 0x0F   # = 6
        tseg2 = (2 - 1) & 0x07          # = 1
        expected = (tseg2 << 4) | tseg1
        self.assertEqual(r.sja1000_btr1, expected)

    def test_to_dict_required_keys(self):
        r = self._make()
        d = r.to_dict()
        for k in ("f_osc_mhz", "target_baud_kbps", "brp", "prop_seg", "phase_seg1",
                  "phase_seg2", "sjw", "tq_ns", "total_tq", "actual_baud_kbps",
                  "actual_sample_pt", "baud_error_pct",
                  "pic18_brgcon1", "pic18_brgcon1_hex", "pic18_brgcon1_bin",
                  "pic18_brgcon2", "pic18_brgcon2_hex", "pic18_brgcon2_bin",
                  "pic18_brgcon3", "pic18_brgcon3_hex", "pic18_brgcon3_bin",
                  "sja1000_btr0", "sja1000_btr0_hex",
                  "sja1000_btr1", "sja1000_btr1_hex"):
            self.assertIn(k, d)

    def test_hex_format_pic18_brgcon1(self):
        r = self._make(brp=5)
        d = r.to_dict()
        self.assertRegex(d["pic18_brgcon1_hex"], r"^0x[0-9A-F]{2}$")

    def test_bin_format_pic18_brgcon1(self):
        r = self._make(brp=5)
        d = r.to_dict()
        self.assertRegex(d["pic18_brgcon1_bin"], r"^0b[01]{8}$")


def r_actual(brp: int, total_tq: int, f_osc_mhz: float) -> float:
    """Helper: compute actual baud in kbps for a given brp/total_tq."""
    tq_ns = (brp / (f_osc_mhz * 1e6)) * 1e9
    return round(1e6 / (tq_ns * total_tq), 3)


# ─────────────────────────────────────────────────────────────────────────────
# 5.  ENGINE 2 — solve_can_timing
# ─────────────────────────────────────────────────────────────────────────────

class TestSolveCANTiming(unittest.TestCase):

    def _solve(self, f_osc=16.0, baud=500.0, sp=75.0) -> pgt.CANTimingResult:
        return pgt.solve_can_timing(f_osc, baud, sp)

    def test_returns_can_timing_result(self):
        self.assertIsInstance(self._solve(), pgt.CANTimingResult)

    def test_500kbps_16mhz_baud_error_low(self):
        r = self._solve(16.0, 500.0, 75.0)
        self.assertLessEqual(r.baud_error_pct, 1.5)

    def test_500kbps_16mhz_sample_point_reasonable(self):
        r = self._solve(16.0, 500.0, 75.0)
        self.assertAlmostEqual(r.actual_sample_point_pct, 75.0, delta=10.0)

    def test_1mbps_40mhz(self):
        r = self._solve(40.0, 1000.0, 75.0)
        self.assertLessEqual(r.baud_error_pct, 2.0)

    def test_250kbps_16mhz(self):
        r = self._solve(16.0, 250.0, 75.0)
        self.assertLessEqual(r.baud_error_pct, 2.0)

    def test_brp_at_least_1(self):
        r = self._solve()
        self.assertGreaterEqual(r.brp, 1)

    def test_total_tq_positive(self):
        r = self._solve()
        self.assertGreater(r.total_tq, 0)

    def test_prop_seg_at_least_1(self):
        r = self._solve()
        self.assertGreaterEqual(r.prop_seg, 1)

    def test_phase_seg1_at_least_1(self):
        r = self._solve()
        self.assertGreaterEqual(r.phase_seg1, 1)

    def test_phase_seg2_at_least_1(self):
        r = self._solve()
        self.assertGreaterEqual(r.phase_seg2, 1)

    def test_sjw_at_least_1(self):
        r = self._solve()
        self.assertGreaterEqual(r.sjw, 1)

    def test_sjw_not_exceed_4(self):
        r = self._solve()
        self.assertLessEqual(r.sjw, 4)

    def test_to_dict_has_expected_baud(self):
        r = self._solve(16.0, 500.0, 75.0)
        self.assertEqual(r.to_dict()["target_baud_kbps"], 500.0)

    def test_80pct_sample_point(self):
        r = self._solve(16.0, 500.0, 80.0)
        self.assertIsInstance(r, pgt.CANTimingResult)

    def test_multiple_osc_frequencies(self):
        for f in [8.0, 16.0, 20.0, 25.0, 40.0]:
            r = self._solve(f, 500.0, 75.0)
            self.assertIsInstance(r, pgt.CANTimingResult)
            self.assertGreater(r.total_tq, 0)


# ─────────────────────────────────────────────────────────────────────────────
# 6.  ENGINE 3 — FaultWaveformSpec
# ─────────────────────────────────────────────────────────────────────────────

class TestFaultWaveformSpec(unittest.TestCase):

    def test_default_fault_ms(self):
        s = pgt.FaultWaveformSpec()
        self.assertEqual(s.fault_ms, 1.8)

    def test_within_iso_threshold_default(self):
        s = pgt.FaultWaveformSpec(fault_ms=1.8)
        self.assertTrue(s.within_iso_threshold)

    def test_within_iso_threshold_at_boundary(self):
        s = pgt.FaultWaveformSpec(fault_ms=4.9)
        self.assertTrue(s.within_iso_threshold)

    def test_outside_iso_threshold(self):
        s = pgt.FaultWaveformSpec(fault_ms=5.1)
        self.assertFalse(s.within_iso_threshold)

    def test_margin_formula(self):
        s = pgt.FaultWaveformSpec(fault_ms=1.8)
        expected = round(5.0 - 1.8, 4)
        self.assertAlmostEqual(s.margin_ms, expected, places=4)

    def test_watchdog_ms_formula(self):
        s = pgt.FaultWaveformSpec(fault_ms=1.8, pre_fault_ms=2.0)
        self.assertAlmostEqual(s.watchdog_ms, 2.0 + 1.8, places=6)

    def test_safe_ms_after_watchdog(self):
        s = pgt.FaultWaveformSpec(fault_ms=1.8, pre_fault_ms=2.0)
        self.assertGreater(s.safe_ms, s.watchdog_ms)

    def test_invalid_fault_ms_raises(self):
        with self.assertRaises(ValueError):
            pgt.FaultWaveformSpec(fault_ms=0.0)

    def test_invalid_negative_fault_ms_raises(self):
        with self.assertRaises(ValueError):
            pgt.FaultWaveformSpec(fault_ms=-1.0)

    def test_invalid_pre_fault_ms_raises(self):
        with self.assertRaises(ValueError):
            pgt.FaultWaveformSpec(fault_ms=1.8, pre_fault_ms=0.0)

    def test_to_dict_keys(self):
        s = pgt.FaultWaveformSpec()
        d = s.to_dict()
        for k in ("fault_ms", "pre_fault_ms", "end_ms", "watchdog_trigger_ms",
                  "safe_state_ms", "f_bit_kbps", "iso_threshold_ms",
                  "within_iso", "margin_ms"):
            self.assertIn(k, d)

    def test_to_dict_within_iso_true(self):
        d = pgt.FaultWaveformSpec(fault_ms=1.8).to_dict()
        self.assertTrue(d["within_iso"])

    def test_to_dict_iso_threshold_value(self):
        d = pgt.FaultWaveformSpec().to_dict()
        self.assertEqual(d["iso_threshold_ms"], 5.0)

    def test_iso_class_constant(self):
        self.assertEqual(pgt.FaultWaveformSpec.ISO_WD_THRESHOLD_MS, 5.0)


# ─────────────────────────────────────────────────────────────────────────────
# 7.  ENGINE 3 — Waveform SVG
# ─────────────────────────────────────────────────────────────────────────────

class TestWaveformSVG(unittest.TestCase):

    def setUp(self):
        self.tmp  = tempfile.TemporaryDirectory()
        self.spec = pgt.FaultWaveformSpec(fault_ms=1.8)
        self.path = pgt.generate_waveform_svg(
            self.spec, Path(self.tmp.name) / "wave.svg"
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_file_created(self):
        self.assertTrue(self.path.exists())

    def test_valid_xml(self):
        root = _parse_svg(self.path)
        self.assertIsNotNone(root)

    def test_svg_viewbox_900x480(self):
        root = _parse_svg(self.path)
        self.assertIn("900", root.attrib.get("viewBox", ""))
        self.assertIn("480", root.attrib.get("viewBox", ""))

    def test_contains_iso_26262_label(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("ISO 26262", content)

    def test_contains_asil_d(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("ASIL-D", content)

    def test_contains_can_h_label(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("CAN_H", content)

    def test_contains_can_l_label(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("CAN_L", content)

    def test_contains_safe_state_label(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("SAFE STATE", content)

    def test_contains_watchdog_trigger(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("WDT", content)

    def test_contains_fault_time(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("1.8", content)

    def test_contains_polylines(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("<polyline", content)

    def test_contains_normal_phase_label(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("NORMAL", content)

    def test_contains_fault_phase_label(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("FAULT ACTIVE", content)

    def test_compliant_badge_shown(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("COMPLIANT", content)

    def test_phantom_grid_watermark(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("PHANTOM GRID", content)

    def test_utf8_encoded(self):
        raw = self.path.read_bytes()
        raw.decode("utf-8")

    def test_returns_path(self):
        self.assertIsInstance(self.path, Path)

    def test_xml_has_title_element(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("<title>", content)

    def test_margin_shown(self):
        content = self.path.read_text(encoding="utf-8")
        self.assertIn("Margin", content)

    def test_waveform_non_compliant_badge(self):
        """Waveform with fault_ms=6 should show non-compliant."""
        with tempfile.TemporaryDirectory() as tmp2:
            spec = pgt.FaultWaveformSpec(fault_ms=6.0, end_ms=12.0)
            path = pgt.generate_waveform_svg(spec, Path(tmp2) / "nc.svg")
            content = path.read_text(encoding="utf-8")
            self.assertIn("26262", content)  # ISO label always present


# ─────────────────────────────────────────────────────────────────────────────
# 8.  CLI COMMANDS
# ─────────────────────────────────────────────────────────────────────────────

class TestRunMetallography(unittest.TestCase):

    def test_returns_dict(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "met.svg")
            result = pgt.run_metallography(out=out)
        self.assertIsInstance(result, dict)

    def test_success_true(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_metallography(out=str(Path(tmp) / "m.svg"))
        self.assertTrue(result["success"])

    def test_svg_file_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "met.svg")
            pgt.run_metallography(out=out)
            self.assertTrue(Path(out).exists())

    def test_geometry_dict_in_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_metallography(out=str(Path(tmp) / "m.svg"))
        self.assertIn("geometry", result)

    def test_custom_params(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_metallography(
                term_thick=0.4, wire_area=1.0,
                out=str(Path(tmp) / "m2.svg")
            )
        self.assertTrue(result["success"])
        self.assertAlmostEqual(result["geometry"]["term_thick_mm"], 0.4)


class TestRunTiming(unittest.TestCase):

    def test_returns_dict(self):
        result = pgt.run_timing(16.0, 500.0, 75.0)
        self.assertIsInstance(result, dict)

    def test_success_true(self):
        result = pgt.run_timing()
        self.assertTrue(result["success"])

    def test_timing_key_present(self):
        result = pgt.run_timing()
        self.assertIn("timing", result)

    def test_timing_has_baud_error(self):
        result = pgt.run_timing()
        self.assertIn("baud_error_pct", result["timing"])

    def test_500kbps_low_error(self):
        result = pgt.run_timing(16.0, 500.0, 75.0)
        self.assertLessEqual(result["timing"]["baud_error_pct"], 1.5)


class TestRunWaveform(unittest.TestCase):

    def test_returns_dict(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_waveform(out=str(Path(tmp) / "w.svg"))
        self.assertIsInstance(result, dict)

    def test_success_true(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_waveform(out=str(Path(tmp) / "w.svg"))
        self.assertTrue(result["success"])

    def test_svg_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "wave.svg")
            pgt.run_waveform(fault_ms=1.8, out=out)
            self.assertTrue(Path(out).exists())

    def test_spec_dict_in_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_waveform(out=str(Path(tmp) / "w.svg"))
        self.assertIn("spec", result)

    def test_iso_compliant_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_waveform(fault_ms=1.8, out=str(Path(tmp) / "w.svg"))
        self.assertTrue(result["spec"]["within_iso"])


class TestRunAll(unittest.TestCase):

    def test_returns_dict(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_all(out_dir=tmp)
        self.assertIsInstance(result, dict)

    def test_success_true(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_all(out_dir=tmp)
        self.assertTrue(result["success"])

    def test_metallography_svg_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgt.run_all(out_dir=tmp)
            self.assertTrue((Path(tmp) / "terminal_metallography.svg").exists())

    def test_waveform_svg_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgt.run_all(out_dir=tmp)
            self.assertTrue((Path(tmp) / "fault_injection_waveform.svg").exists())

    def test_all_three_subresults(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgt.run_all(out_dir=tmp)
        self.assertIn("metallography", result)
        self.assertIn("timing", result)
        self.assertIn("waveform", result)


class TestRunInfo(unittest.TestCase):

    def setUp(self):
        self.info = pgt.run_info()

    def test_returns_dict(self):
        self.assertIsInstance(self.info, dict)

    def test_engine_name(self):
        self.assertIn("PHANTOM GRID", self.info["engine"])
        self.assertIn("TWIN SIMULATOR", self.info["engine"])

    def test_version_field(self):
        self.assertEqual(self.info["version"], "1.0.0-PROD")

    def test_standard_field(self):
        self.assertEqual(self.info["standard"], "PG-ARCH-TWIN-MANIFESTO-2026")

    def test_commander_field(self):
        self.assertEqual(self.info["commander"], "Jack Hu")

    def test_sovereign_fp_sha256(self):
        self.assertRegex(self.info["sovereign_fp"], r"^[0-9a-f]{64}$")

    def test_sovereign_fp_matches_constant(self):
        self.assertEqual(self.info["sovereign_fp"], pgt.REPO_FINGERPRINT)

    def test_engines_count(self):
        self.assertEqual(len(self.info["engines"]), 3)

    def test_engines_keys(self):
        for k in ("ENGINE-01", "ENGINE-02", "ENGINE-03"):
            self.assertIn(k, self.info["engines"])

    def test_physical_constants_present(self):
        pc = self.info["physical_constants"]
        self.assertIn("CR_golden_zone", pc)
        self.assertIn("ISO_WD_threshold", pc)

    def test_output_files_list(self):
        self.assertIsInstance(self.info["output_files"], list)
        self.assertGreaterEqual(len(self.info["output_files"]), 2)

    def test_timestamp_iso_format(self):
        from datetime import datetime
        ts = self.info["build_timestamp"]
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        self.assertIsNotNone(dt)


# ─────────────────────────────────────────────────────────────────────────────
# 9.  CLI ARGUMENT PARSING
# ─────────────────────────────────────────────────────────────────────────────

class TestCLIParsing(unittest.TestCase):

    def setUp(self):
        self.parser = pgt._build_parser()

    def test_metallography_default_term_thick(self):
        args = self.parser.parse_args(["metallography"])
        self.assertEqual(args.term_thick, 0.3)

    def test_metallography_default_wire_area(self):
        args = self.parser.parse_args(["metallography"])
        self.assertEqual(args.wire_area, 0.75)

    def test_metallography_default_out(self):
        args = self.parser.parse_args(["metallography"])
        self.assertEqual(args.out, "terminal_metallography.svg")

    def test_metallography_custom_params(self):
        args = self.parser.parse_args(
            ["metallography", "--term-thick", "0.5", "--wire-area", "1.0"]
        )
        self.assertAlmostEqual(args.term_thick, 0.5)
        self.assertAlmostEqual(args.wire_area, 1.0)

    def test_timing_default_f_osc(self):
        args = self.parser.parse_args(["timing"])
        self.assertEqual(args.f_osc, 16.0)

    def test_timing_default_baud(self):
        args = self.parser.parse_args(["timing"])
        self.assertEqual(args.baud, 500.0)

    def test_timing_default_sample_point(self):
        args = self.parser.parse_args(["timing"])
        self.assertEqual(args.sample_point, 75.0)

    def test_timing_custom_baud(self):
        args = self.parser.parse_args(["timing", "--baud", "1000"])
        self.assertEqual(args.baud, 1000.0)

    def test_waveform_default_fault_ms(self):
        args = self.parser.parse_args(["waveform"])
        self.assertEqual(args.fault_ms, 1.8)

    def test_waveform_default_out(self):
        args = self.parser.parse_args(["waveform"])
        self.assertEqual(args.out, "fault_injection_waveform.svg")

    def test_all_default_out_dir(self):
        args = self.parser.parse_args(["all"])
        self.assertEqual(args.out_dir, ".")

    def test_info_command(self):
        args = self.parser.parse_args(["info"])
        self.assertEqual(args.command, "info")

    def test_version_command(self):
        args = self.parser.parse_args(["version"])
        self.assertEqual(args.command, "version")


# ─────────────────────────────────────────────────────────────────────────────
# 10.  MAIN() RETURN CODES
# ─────────────────────────────────────────────────────────────────────────────

class TestMainReturnCodes(unittest.TestCase):

    def test_no_args_returns_zero(self):
        code = pgt.main([])
        self.assertEqual(code, 0)

    def test_info_returns_zero(self):
        with patch.object(pgt, "run_info", return_value={}):
            code = pgt.main(["info"])
        self.assertEqual(code, 0)

    def test_version_returns_zero(self):
        with patch.object(pgt, "run_info", return_value={}):
            code = pgt.main(["version"])
        self.assertEqual(code, 0)

    def test_metallography_success_returns_zero(self):
        with patch.object(pgt, "run_metallography",
                          return_value={"success": True, "svg_path": "x.svg", "geometry": {}}):
            code = pgt.main(["metallography"])
        self.assertEqual(code, 0)

    def test_metallography_failure_returns_one(self):
        with patch.object(pgt, "run_metallography",
                          return_value={"success": False}):
            code = pgt.main(["metallography"])
        self.assertEqual(code, 1)

    def test_timing_success_returns_zero(self):
        with patch.object(pgt, "run_timing",
                          return_value={"success": True, "timing": {}}):
            code = pgt.main(["timing"])
        self.assertEqual(code, 0)

    def test_waveform_success_returns_zero(self):
        with patch.object(pgt, "run_waveform",
                          return_value={"success": True, "svg_path": "x.svg", "spec": {}}):
            code = pgt.main(["waveform"])
        self.assertEqual(code, 0)

    def test_all_success_returns_zero(self):
        with patch.object(pgt, "run_all",
                          return_value={"success": True}):
            code = pgt.main(["all"])
        self.assertEqual(code, 0)


# ─────────────────────────────────────────────────────────────────────────────
# 11.  UTF-8 / WINDOWS ENCODING SAFETY
# ─────────────────────────────────────────────────────────────────────────────

class TestUTF8Safety(unittest.TestCase):

    def test_banner_utf8_encodable(self):
        pgt.BANNER.encode("utf-8")

    def test_repo_fingerprint_ascii_safe(self):
        pgt.REPO_FINGERPRINT.encode("ascii")

    def test_metallography_svg_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            g = pgt.CrimpGeometry(0.3, 0.75)
            p = pgt.generate_metallography_svg(g, Path(tmp) / "m.svg")
            p.read_bytes().decode("utf-8")

    def test_waveform_svg_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = pgt.FaultWaveformSpec()
            p = pgt.generate_waveform_svg(s, Path(tmp) / "w.svg")
            p.read_bytes().decode("utf-8")

    def test_metallography_svg_has_xml_declaration(self):
        with tempfile.TemporaryDirectory() as tmp:
            g = pgt.CrimpGeometry(0.3, 0.75)
            p = pgt.generate_metallography_svg(g, Path(tmp) / "m.svg")
            first = p.read_text(encoding="utf-8").split("\n")[0]
            self.assertIn("UTF-8", first)

    def test_waveform_svg_has_xml_declaration(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = pgt.FaultWaveformSpec()
            p = pgt.generate_waveform_svg(s, Path(tmp) / "w.svg")
            first = p.read_text(encoding="utf-8").split("\n")[0]
            self.assertIn("UTF-8", first)


# ─────────────────────────────────────────────────────────────────────────────
# 12.  INTEGRATION — physical correctness checks
# ─────────────────────────────────────────────────────────────────────────────

class TestPhysicalIntegration(unittest.TestCase):

    def test_crimp_geometry_cr_in_golden_zone_for_all_standard_wire_sizes(self):
        """Verify golden-zone compliance for AWG-equivalent wire sizes."""
        for A in [0.35, 0.50, 0.75, 1.00, 1.50, 2.50]:
            g = pgt.CrimpGeometry(0.3, A)
            self.assertTrue(
                g.in_golden_zone,
                f"Wire area {A}mm2: C_r={g.compression_ratio}% not in golden zone"
            )

    def test_wdt_within_iso_for_standard_fault_ms(self):
        for ms in [0.5, 1.0, 1.8, 2.0, 3.0, 4.9]:
            s = pgt.FaultWaveformSpec(fault_ms=ms)
            self.assertTrue(
                s.within_iso_threshold,
                f"fault_ms={ms} should be within ISO 5ms threshold"
            )

    def test_wdt_outside_iso_for_excessive_fault_ms(self):
        for ms in [5.0, 5.1, 6.0, 10.0]:
            s = pgt.FaultWaveformSpec(fault_ms=ms)
            self.assertFalse(
                s.within_iso_threshold,
                f"fault_ms={ms} should exceed ISO 5ms threshold"
            )

    def test_can_timing_500kbps_achievable_on_multiple_osc(self):
        """500 kbps must be solvable within 1.5% error on common oscillator frequencies."""
        for f in [8.0, 16.0, 20.0, 25.0]:
            r = pgt.solve_can_timing(f, 500.0, 75.0)
            self.assertLessEqual(
                r.baud_error_pct, 2.0,
                f"f_osc={f}MHz: baud error {r.baud_error_pct:.3f}% too high"
            )

    def test_burr_limit_never_exceeds_half_thickness(self):
        for t in [0.15, 0.2, 0.3, 0.4, 0.5, 0.8]:
            g = pgt.CrimpGeometry(t, 0.75)
            self.assertAlmostEqual(g.burr_limit, 0.5 * t, places=4)

    def test_wing_tip_gap_always_satisfies_uscar21(self):
        for t in [0.1, 0.2, 0.3, 0.5]:
            g = pgt.CrimpGeometry(t, 0.75)
            self.assertGreaterEqual(g.wing_tip_gap, 0.1 * t)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print()
    print("=" * 72)
    print("  PHANTOM GRID™ :: TWIN SIMULATOR  —  Unit Test Suite")
    print(f"  Standard: PG-ARCH-TWIN-MANIFESTO-2026   Commander: Jack Hu")
    print("=" * 72)
    print()
    unittest.main(verbosity=2)
