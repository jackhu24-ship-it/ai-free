#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: STUDIO CINEMA FORGE
Unit Test Suite  —  test_phantom_grid_cinema.py
Standard: PG-ARCH-CINEMA-MANIFESTO-2026

Coverage:
  ✓  ASCII banner & brand constants
  ✓  BoundingBox geometry & collision detection
  ✓  NoOverlapLayoutEngine — zero-overlap guarantee, layer separation
  ✓  SubtitleBar — geometry, SVG fragment, dict serialisation
  ✓  ActivePointer — timeline, active_at, SVG rendering
  ✓  SRT generation — timestamp format, sequencing, UTF-8
  ✓  CapCut JSON — schema, sovereign fingerprint, segment integrity
  ✓  Build pipeline — frame output, manifest, 0 overlap
  ✓  Storyboard command — JSON & SRT files written
  ✓  Info command — all metadata fields
  ✓  CLI parsing + main() return codes
  ✓  UTF-8 / Windows encoding safety
"""

from __future__ import annotations

import io
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

_HERE = Path(__file__).parent
sys.path.insert(0, str(_HERE))

import phantom_grid_cinema as pgc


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


# ─────────────────────────────────────────────────────────────────────────────
# 1.  BRAND & BANNER
# ─────────────────────────────────────────────────────────────────────────────

class TestBanner(unittest.TestCase):

    def test_banner_contains_phantom_grid(self):
        self.assertIn("PHANTOM GRID", pgc.BANNER)

    def test_banner_contains_cinema_forge(self):
        self.assertIn("CINEMA FORGE", pgc.BANNER)

    def test_banner_contains_version(self):
        self.assertIn("v1.0.0", pgc.BANNER)

    def test_banner_contains_commander(self):
        self.assertIn("Jack Hu", pgc.BANNER)

    def test_banner_ascii_art(self):
        self.assertIn("██", pgc.BANNER)
        self.assertIn("╗", pgc.BANNER)

    def test_banner_separator(self):
        self.assertIn("=" * 40, pgc.BANNER)

    def test_banner_offline_architecture(self):
        self.assertIn("Offline Zero-Dependency Architecture", pgc.BANNER)

    def test_print_banner_writes_to_stdout(self):
        out = _capture(pgc._print_banner)
        self.assertIn("PHANTOM GRID", out)

    def test_version_constant(self):
        self.assertEqual(pgc.VERSION, "1.0.0-PROD")

    def test_standard_constant(self):
        self.assertEqual(pgc.STANDARD, "PG-ARCH-CINEMA-MANIFESTO-2026")

    def test_commander_constant(self):
        self.assertEqual(pgc.COMMANDER, "Jack Hu")

    def test_repo_fingerprint_sha256(self):
        self.assertRegex(pgc.REPO_FINGERPRINT, r"^[0-9a-f]{64}$")

    def test_subtitle_bar_rect_constant(self):
        self.assertEqual(pgc.SUBTITLE_BAR_1080P, (40, 940, 1880, 1050))

    def test_resolutions_have_1080p(self):
        self.assertIn("1080p", pgc.RESOLUTIONS)
        self.assertEqual(pgc.RESOLUTIONS["1080p"], (1920, 1080))

    def test_color_tech_blue(self):
        r, g, b = pgc.COLOR_TECH_BLUE
        self.assertEqual((r, g, b), (0, 87, 168))


# ─────────────────────────────────────────────────────────────────────────────
# 2.  BOUNDING BOX
# ─────────────────────────────────────────────────────────────────────────────

class TestBoundingBox(unittest.TestCase):

    def _box(self, x=0, y=0, w=100, h=50) -> pgc.BoundingBox:
        return pgc.BoundingBox(x, y, w, h)

    def test_x2_property(self):
        b = self._box(10, 20, 100, 50)
        self.assertEqual(b.x2, 110)

    def test_y2_property(self):
        b = self._box(10, 20, 100, 50)
        self.assertEqual(b.y2, 70)

    def test_as_tuple(self):
        b = self._box(5, 10, 80, 40)
        self.assertEqual(b.as_tuple(), (5, 10, 80, 40))

    def test_intersects_overlap(self):
        a = self._box(0, 0, 100, 100)
        b = self._box(50, 50, 100, 100)
        self.assertTrue(a.intersects(b))

    def test_intersects_adjacent_no_overlap(self):
        a = self._box(0, 0, 100, 100)
        b = self._box(100, 0, 100, 100)   # touching at x=100, not overlapping
        self.assertFalse(a.intersects(b))

    def test_intersects_completely_separated(self):
        a = self._box(0, 0, 50, 50)
        b = self._box(200, 200, 50, 50)
        self.assertFalse(a.intersects(b))

    def test_intersects_contained(self):
        outer = self._box(0, 0, 200, 200)
        inner = self._box(50, 50, 50, 50)
        self.assertTrue(outer.intersects(inner))

    def test_intersects_symmetric(self):
        a = self._box(0, 0, 100, 100)
        b = self._box(50, 50, 100, 100)
        self.assertEqual(a.intersects(b), b.intersects(a))

    def test_repr_contains_coords(self):
        b = self._box(5, 10, 80, 40)
        self.assertIn("5", repr(b))
        self.assertIn("80", repr(b))

    def test_zero_size_box(self):
        b = pgc.BoundingBox(0, 0, 0, 0)
        self.assertEqual(b.x2, 0)
        self.assertEqual(b.y2, 0)


# ─────────────────────────────────────────────────────────────────────────────
# 3.  NO-OVERLAP LAYOUT ENGINE
# ─────────────────────────────────────────────────────────────────────────────

class TestNoOverlapLayoutEngine(unittest.TestCase):

    def setUp(self):
        self.engine = pgc.NoOverlapLayoutEngine(1920, 1080)

    def test_place_returns_bounding_box(self):
        self.engine.begin_frame()
        b = self.engine.place(100, 100, 200, 50)
        self.assertIsInstance(b, pgc.BoundingBox)

    def test_place_single_element_no_collision(self):
        self.engine.begin_frame()
        self.engine.place(100, 100, 200, 50)
        collisions = self.engine.check_no_overlaps()
        self.assertEqual(collisions, [])

    def test_place_two_separated_elements_no_collision(self):
        self.engine.begin_frame()
        self.engine.place(100, 100, 200, 50)
        self.engine.place(800, 600, 200, 50)
        collisions = self.engine.check_no_overlaps()
        self.assertEqual(collisions, [])

    def test_place_bumps_colliding_element(self):
        """Place two elements at same position — second must be bumped."""
        self.engine.begin_frame()
        b1 = self.engine.place(100, 100, 200, 50)
        b2 = self.engine.place(100, 100, 200, 50)   # same request
        # After bump, b2 must not overlap b1
        self.assertFalse(b1.intersects(b2))

    def test_zero_overlaps_after_ten_placements(self):
        """Ten elements placed at the same x,y must all be overlap-free."""
        self.engine.begin_frame()
        for _ in range(10):
            self.engine.place(50, 50, 300, 40)
        collisions = self.engine.check_no_overlaps()
        self.assertEqual(collisions, [])

    def test_register_static_boxes(self):
        static = pgc.BoundingBox(0, 940, 1920, 140)
        self.engine.register_static(static)
        self.assertIn(static, self.engine._static_boxes)

    def test_static_box_prevents_overlap(self):
        """Dynamic elements must not overlap registered static boxes."""
        static = pgc.BoundingBox(0, 940, 1920, 140)
        self.engine.register_static(static)
        self.engine.begin_frame()
        placed = self.engine.place(100, 940, 200, 50)
        self.assertFalse(placed.intersects(static))

    def test_begin_frame_clears_dynamic_boxes(self):
        self.engine.begin_frame()
        self.engine.place(100, 100, 200, 50)
        self.assertEqual(len(self.engine._dynamic_boxes), 1)
        self.engine.begin_frame()
        self.assertEqual(len(self.engine._dynamic_boxes), 0)

    def test_clear_static(self):
        self.engine.register_static(pgc.BoundingBox(0, 0, 100, 100))
        self.engine.clear_static()
        self.assertEqual(len(self.engine._static_boxes), 0)

    def test_all_boxes_property(self):
        self.engine.register_static(pgc.BoundingBox(0, 0, 100, 100))
        self.engine.begin_frame()
        self.engine.place(500, 500, 100, 50)
        self.assertEqual(len(self.engine.all_boxes), 2)

    def test_clamp_to_canvas(self):
        """Placed box must not exceed canvas boundaries."""
        self.engine.begin_frame()
        b = self.engine.place(1900, 1060, 200, 50)
        self.assertGreaterEqual(b.x, 0)
        self.assertGreaterEqual(b.y, 0)

    def test_many_placements_all_overlap_free(self):
        """Place 50 elements at x=0, y=0 and verify no overlaps at all."""
        self.engine.begin_frame()
        for _ in range(50):
            self.engine.place(0, 0, 100, 20)
        collisions = self.engine.check_no_overlaps()
        self.assertEqual(len(collisions), 0)


# ─────────────────────────────────────────────────────────────────────────────
# 4.  SUBTITLE BAR
# ─────────────────────────────────────────────────────────────────────────────

class TestSubtitleBar(unittest.TestCase):

    def setUp(self):
        self.bar = pgc.SubtitleBar()

    def test_default_rect(self):
        self.assertEqual(
            (self.bar.x1, self.bar.y1, self.bar.x2, self.bar.y2),
            (40, 940, 1880, 1050),
        )

    def test_width_correct(self):
        self.assertEqual(self.bar.w, 1840)

    def test_height_correct(self):
        self.assertEqual(self.bar.h, 110)

    def test_bounding_box_type(self):
        self.assertIsInstance(self.bar.bounding_box, pgc.BoundingBox)

    def test_bounding_box_coords(self):
        b = self.bar.bounding_box
        self.assertEqual(b.x, 40)
        self.assertEqual(b.y, 940)
        self.assertEqual(b.w, 1840)
        self.assertEqual(b.h, 110)

    def test_svg_fragment_contains_rect(self):
        svg = self.bar.render_svg_fragment("Hello world", 0)
        self.assertIn("<rect", svg)

    def test_svg_fragment_contains_text(self):
        svg = self.bar.render_svg_fragment("Hello world", 0)
        self.assertIn("Hello world", svg)

    def test_svg_fragment_contains_narrator_label(self):
        svg = self.bar.render_svg_fragment("Test narration", 1)
        self.assertIn("AI NARRATOR", svg)

    def test_svg_fragment_escapes_ampersand(self):
        svg = self.bar.render_svg_fragment("A & B", 0)
        self.assertIn("&amp;", svg)
        self.assertNotIn(" & ", svg)

    def test_svg_fragment_escapes_angle_brackets(self):
        svg = self.bar.render_svg_fragment("<tag>", 0)
        self.assertIn("&lt;", svg)
        self.assertIn("&gt;", svg)

    def test_svg_contains_glass_dark_color(self):
        svg = self.bar.render_svg_fragment("text", 5)
        r, g, b = pgc.COLOR_GLASS_DARK
        self.assertIn(str(r), svg)

    def test_to_dict_keys(self):
        d = self.bar.to_dict()
        for k in ("rect", "font_size", "label", "glass_color",
                  "text_color", "label_color", "border_color"):
            self.assertIn(k, d)

    def test_to_dict_rect_values(self):
        d = self.bar.to_dict()
        self.assertEqual(d["rect"], [40, 940, 1880, 1050])

    def test_custom_rect(self):
        bar = pgc.SubtitleBar(rect=(0, 800, 1920, 900))
        self.assertEqual(bar.x1, 0)
        self.assertEqual(bar.x2, 1920)

    def test_font_size_default(self):
        self.assertEqual(self.bar.font_size_pt, 20)

    def test_svg_fragment_frame_idx_in_comment(self):
        svg = self.bar.render_svg_fragment("test", 42)
        self.assertIn("42", svg)


# ─────────────────────────────────────────────────────────────────────────────
# 5.  ACTIVE POINTER TRACKER
# ─────────────────────────────────────────────────────────────────────────────

class TestActivePointer(unittest.TestCase):

    def setUp(self):
        self.ptr = pgc.ActivePointer(1920, 1080)

    def test_add_event_increases_count(self):
        self.ptr.add_event(0, 1000, "REGION_A", (100, 100, 200, 50))
        self.assertEqual(self.ptr.event_count, 1)

    def test_active_at_returns_matching_events(self):
        self.ptr.add_event(0, 5000, "REGION_A", (100, 100, 200, 50))
        active = self.ptr.active_at(2500)
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0]["name"], "REGION_A")

    def test_active_at_respects_start_boundary(self):
        self.ptr.add_event(1000, 5000, "REGION_B", (200, 200, 100, 50))
        self.assertEqual(len(self.ptr.active_at(999)),  0)
        self.assertEqual(len(self.ptr.active_at(1000)), 1)

    def test_active_at_respects_end_boundary(self):
        self.ptr.add_event(0, 3000, "REGION_C", (50, 50, 100, 50))
        self.assertEqual(len(self.ptr.active_at(2999)), 1)
        self.assertEqual(len(self.ptr.active_at(3000)), 0)   # end is exclusive

    def test_active_at_multiple_simultaneous_events(self):
        self.ptr.add_event(0, 5000, "A", (100, 100, 200, 50))
        self.ptr.add_event(0, 5000, "B", (400, 200, 200, 50))
        active = self.ptr.active_at(2000)
        self.assertEqual(len(active), 2)

    def test_invalid_event_raises(self):
        with self.assertRaises(ValueError):
            self.ptr.add_event(5000, 1000, "BAD", (0, 0, 100, 50))

    def test_svg_fragment_empty_when_no_active(self):
        self.ptr.add_event(1000, 5000, "REGION_D", (100, 100, 200, 50))
        layout = pgc.NoOverlapLayoutEngine(1920, 1080)
        layout.begin_frame()
        svg = self.ptr.render_svg_fragment(0, layout)
        self.assertEqual(svg, "")

    def test_svg_fragment_contains_active_label(self):
        self.ptr.add_event(0, 5000, "MY_REGION", (100, 100, 200, 50))
        layout = pgc.NoOverlapLayoutEngine(1920, 1080)
        layout.begin_frame()
        svg = self.ptr.render_svg_fragment(2500, layout)
        self.assertIn("MY_REGION", svg)
        self.assertIn("ACTIVE", svg)

    def test_svg_fragment_contains_neon_rect(self):
        self.ptr.add_event(0, 5000, "NEON_BOX", (200, 200, 300, 100))
        layout = pgc.NoOverlapLayoutEngine(1920, 1080)
        layout.begin_frame()
        svg = self.ptr.render_svg_fragment(100, layout)
        self.assertIn("<rect", svg)
        self.assertIn("<polygon", svg)

    def test_svg_no_overlaps_after_render(self):
        """Active pointer rendering must not produce overlapping labels."""
        for i in range(4):
            self.ptr.add_event(0, 9999, f"REGION_{i}", (100 + i * 50, 100, 200, 50))
        layout = pgc.NoOverlapLayoutEngine(1920, 1080)
        layout.begin_frame()
        self.ptr.render_svg_fragment(100, layout)
        collisions = layout.check_no_overlaps()
        self.assertEqual(len(collisions), 0)

    def test_to_list_returns_events(self):
        self.ptr.add_event(0, 1000, "X", (0, 0, 100, 50))
        self.ptr.add_event(1000, 2000, "Y", (100, 100, 100, 50))
        lst = self.ptr.to_list()
        self.assertEqual(len(lst), 2)
        self.assertEqual(lst[0]["name"], "X")
        self.assertEqual(lst[1]["start_ms"], 1000)

    def test_to_list_entry_keys(self):
        self.ptr.add_event(0, 500, "Z", (0, 0, 50, 50))
        entry = self.ptr.to_list()[0]
        for k in ("start_ms", "end_ms", "name", "bbox"):
            self.assertIn(k, entry)


# ─────────────────────────────────────────────────────────────────────────────
# 6.  SRT GENERATION
# ─────────────────────────────────────────────────────────────────────────────

class TestSRTGeneration(unittest.TestCase):

    def _single_scene(self, narration: str, duration_s: float = 5.0):
        return [{"id": "SCN-01", "narration": narration, "duration_s": duration_s}]

    def test_srt_is_string(self):
        srt = pgc.generate_srt(self._single_scene("Hello world test."))
        self.assertIsInstance(srt, str)

    def test_srt_starts_with_1(self):
        srt = pgc.generate_srt(self._single_scene("One two three four five six seven."))
        self.assertTrue(srt.strip().startswith("1"))

    def test_srt_timestamp_format(self):
        srt = pgc.generate_srt(self._single_scene("Test narration here for timing check."))
        # Should contain HH:MM:SS,mmm --> HH:MM:SS,mmm
        self.assertRegex(srt, r"\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}")

    def test_seconds_to_srt_time_zero(self):
        self.assertEqual(pgc._seconds_to_srt_time(0.0), "00:00:00,000")

    def test_seconds_to_srt_time_one_hour(self):
        self.assertEqual(pgc._seconds_to_srt_time(3600.0), "01:00:00,000")

    def test_seconds_to_srt_time_fractional(self):
        self.assertEqual(pgc._seconds_to_srt_time(1.5), "00:00:01,500")

    def test_seconds_to_srt_time_complex(self):
        ts = pgc._seconds_to_srt_time(3661.123)
        self.assertEqual(ts[:8], "01:01:01")

    def test_srt_contains_narration_words(self):
        srt = pgc.generate_srt(self._single_scene("PHANTOM GRID cinema test"))
        self.assertIn("PHANTOM", srt)

    def test_srt_empty_narration_no_crash(self):
        scenes = [{"id": "S1", "narration": "", "duration_s": 3.0}]
        srt = pgc.generate_srt(scenes)
        self.assertIsInstance(srt, str)

    def test_srt_multiple_scenes_sequential_numbers(self):
        scenes = [
            {"id": "S1", "narration": "First scene text here.", "duration_s": 4.0},
            {"id": "S2", "narration": "Second scene text here.", "duration_s": 4.0},
        ]
        srt = pgc.generate_srt(scenes)
        numbers = re.findall(r"^(\d+)$", srt, re.MULTILINE)
        num_list = [int(n) for n in numbers]
        self.assertEqual(num_list, list(range(1, len(num_list) + 1)))

    def test_srt_utf8_encodable(self):
        srt = pgc.generate_srt(pgc._default_storyboard())
        srt.encode("utf-8")

    def test_srt_timestamps_non_overlapping(self):
        """Each subtitle start must be >= previous subtitle end."""
        srt = pgc.generate_srt(pgc._default_storyboard())
        ts_pairs = re.findall(
            r"(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})",
            srt,
        )
        for i in range(1, len(ts_pairs)):
            prev_end  = ts_pairs[i - 1][1]
            curr_start = ts_pairs[i][0]
            self.assertGreaterEqual(
                curr_start, prev_end,
                msg=f"Overlap at subtitle {i + 1}: {prev_end} > {curr_start}",
            )


# ─────────────────────────────────────────────────────────────────────────────
# 7.  CAPCUT JSON
# ─────────────────────────────────────────────────────────────────────────────

class TestCapCutJSON(unittest.TestCase):

    def setUp(self):
        self.scenes = pgc._default_storyboard()
        self.data   = pgc.build_capcut_json(self.scenes)

    def test_returns_dict(self):
        self.assertIsInstance(self.data, dict)

    def test_pg_format_field(self):
        self.assertEqual(self.data["pg_format"], "PHANTOM_GRID_CAPCUT_BRIDGE_v1")

    def test_standard_field(self):
        self.assertEqual(self.data["standard"], pgc.STANDARD)

    def test_meta_present(self):
        self.assertIn("meta", self.data)

    def test_meta_sovereign_fp(self):
        self.assertEqual(self.data["meta"]["sovereign_fp"], pgc.REPO_FINGERPRINT)

    def test_meta_content_hash_sha256(self):
        self.assertRegex(self.data["meta"]["content_hash"], r"^[0-9a-f]{64}$")

    def test_segments_count_matches_scenes(self):
        self.assertEqual(len(self.data["segments"]), len(self.scenes))

    def test_segments_have_required_keys(self):
        for seg in self.data["segments"]:
            for k in ("id", "title", "duration_us", "start_time_us",
                      "end_time_us", "narration", "active_clips", "fps"):
                self.assertIn(k, seg, f"Key '{k}' missing from segment {seg.get('id')}")

    def test_segments_duration_positive(self):
        for seg in self.data["segments"]:
            self.assertGreater(seg["duration_us"], 0)

    def test_segments_start_end_consistent(self):
        for seg in self.data["segments"]:
            self.assertEqual(
                seg["end_time_us"] - seg["start_time_us"],
                seg["duration_us"],
            )

    def test_segments_continuous_timeline(self):
        segs = self.data["segments"]
        for i in range(1, len(segs)):
            self.assertEqual(
                segs[i]["start_time_us"],
                segs[i - 1]["end_time_us"],
                f"Gap between segments {i - 1} and {i}",
            )

    def test_subtitle_bar_in_json(self):
        self.assertIn("subtitle_bar", self.data)
        d = self.data["subtitle_bar"]
        self.assertEqual(d["rect"], [40, 940, 1880, 1050])

    def test_pointer_timeline_present(self):
        self.assertIn("pointer_timeline", self.data)
        self.assertIsInstance(self.data["pointer_timeline"], list)

    def test_json_serialisable(self):
        """The whole structure must round-trip through JSON."""
        s = json.dumps(self.data, ensure_ascii=False)
        self.assertIsInstance(s, str)
        back = json.loads(s)
        self.assertEqual(back["pg_format"], self.data["pg_format"])

    def test_total_duration_correct(self):
        expected_s = sum(s["duration_s"] for s in self.scenes)
        self.assertAlmostEqual(
            self.data["meta"]["total_duration_s"], expected_s, places=3
        )

    def test_custom_resolution(self):
        data = pgc.build_capcut_json(self.scenes, resolution=(1280, 720), fps=30)
        self.assertEqual(data["meta"]["resolution"]["w"], 1280)
        self.assertEqual(data["segments"][0]["resolution"]["w"], 1280)

    def test_fps_stored_in_segments(self):
        data = pgc.build_capcut_json(self.scenes, fps=30)
        for seg in data["segments"]:
            self.assertEqual(seg["fps"], 30)


# ─────────────────────────────────────────────────────────────────────────────
# 8.  DEFAULT STORYBOARD
# ─────────────────────────────────────────────────────────────────────────────

class TestDefaultStoryboard(unittest.TestCase):

    def setUp(self):
        self.scenes = pgc._default_storyboard()

    def test_returns_list(self):
        self.assertIsInstance(self.scenes, list)

    def test_scene_count(self):
        self.assertGreaterEqual(len(self.scenes), 5)

    def test_all_scenes_have_id(self):
        for s in self.scenes:
            self.assertIn("id", s)
            self.assertTrue(s["id"].startswith("SCN-"))

    def test_all_scenes_have_title(self):
        for s in self.scenes:
            self.assertIn("title", s)
            self.assertGreater(len(s["title"]), 0)

    def test_all_scenes_have_duration(self):
        for s in self.scenes:
            self.assertIn("duration_s", s)
            self.assertGreater(s["duration_s"], 0)

    def test_all_scenes_have_narration(self):
        for s in self.scenes:
            self.assertIn("narration", s)

    def test_all_scenes_have_active_regions(self):
        for s in self.scenes:
            self.assertIn("active_regions", s)
            self.assertIsInstance(s["active_regions"], list)

    def test_active_regions_have_bbox(self):
        for s in self.scenes:
            for r in s["active_regions"]:
                self.assertIn("bbox", r)
                self.assertEqual(len(r["bbox"]), 4)

    def test_total_duration_positive(self):
        total = sum(s["duration_s"] for s in self.scenes)
        self.assertGreater(total, 0)


# ─────────────────────────────────────────────────────────────────────────────
# 9.  BUILD COMMAND
# ─────────────────────────────────────────────────────────────────────────────

class TestRunBuild(unittest.TestCase):

    def test_returns_dict(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(out_dir=tmp)
        self.assertIsInstance(result, dict)

    def test_success_true(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(out_dir=tmp)
        self.assertTrue(result["success"])

    def test_svg_files_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_build(out_dir=tmp)
            svgs = list(Path(tmp).glob("frame_*.svg"))
        self.assertGreater(len(svgs), 0)

    def test_manifest_json_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_build(out_dir=tmp)
            self.assertTrue((Path(tmp) / "manifest.json").exists())

    def test_manifest_json_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_build(out_dir=tmp)
            data = json.loads(
                (Path(tmp) / "manifest.json").read_text(encoding="utf-8")
            )
        self.assertEqual(data["pg_format"], "PHANTOM_GRID_CINEMA_MANIFEST_v1")

    def test_zero_overlaps_in_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(out_dir=tmp)
        self.assertEqual(result["total_overlaps"], 0)

    def test_svg_valid_xml(self):
        """All rendered SVG files must be well-formed XML."""
        import xml.etree.ElementTree as ET
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_build(out_dir=tmp)
            for svg_file in Path(tmp).glob("frame_*.svg"):
                try:
                    ET.parse(str(svg_file))
                except ET.ParseError as e:
                    self.fail(f"Invalid XML in {svg_file.name}: {e}")

    def test_svg_contains_subtitle_bar(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_build(out_dir=tmp)
            first_svg = sorted(Path(tmp).glob("frame_*.svg"))[0]
            content = first_svg.read_text(encoding="utf-8")
        self.assertIn("AI NARRATOR", content)

    def test_svg_contains_phantom_grid_watermark(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_build(out_dir=tmp)
            first_svg = sorted(Path(tmp).glob("frame_*.svg"))[0]
            content = first_svg.read_text(encoding="utf-8")
        self.assertIn("PHANTOM GRID", content)

    def test_resolution_stored_in_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(resolution="720p", out_dir=tmp)
        self.assertEqual(result["resolution"], "720p")

    def test_fps_stored_in_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(fps=30, out_dir=tmp)
        self.assertEqual(result["fps"], 30)

    def test_frame_manifest_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(out_dir=tmp)
        for entry in result["frame_manifest"]:
            for k in ("frame_idx", "scene_id", "timestamp_ms", "svg_file",
                      "overlap_count"):
                self.assertIn(k, entry)

    def test_rendered_frames_equals_svg_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(out_dir=tmp)
            svg_count = len(list(Path(tmp).glob("frame_*.svg")))
        self.assertEqual(result["rendered_frames"], svg_count)


# ─────────────────────────────────────────────────────────────────────────────
# 10.  STORYBOARD COMMAND
# ─────────────────────────────────────────────────────────────────────────────

class TestRunStoryboard(unittest.TestCase):

    def test_returns_dict(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_storyboard(out_dir=tmp)
        self.assertIsInstance(result, dict)

    def test_success_true(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_storyboard(out_dir=tmp)
        self.assertTrue(result["success"])

    def test_storyboard_json_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_storyboard(out_dir=tmp)
            self.assertTrue((Path(tmp) / "storyboard.json").exists())

    def test_subtitles_srt_created(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_storyboard(out_dir=tmp)
            self.assertTrue((Path(tmp) / "subtitles.srt").exists())

    def test_storyboard_json_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_storyboard(out_dir=tmp)
            data = json.loads(
                (Path(tmp) / "storyboard.json").read_text(encoding="utf-8")
            )
        self.assertEqual(data["pg_format"], "PHANTOM_GRID_CAPCUT_BRIDGE_v1")

    def test_srt_has_sequential_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_storyboard(out_dir=tmp)
            srt = (Path(tmp) / "subtitles.srt").read_text(encoding="utf-8")
        numbers = [int(n) for n in re.findall(r"^(\d+)$", srt, re.MULTILINE)]
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))

    def test_srt_utf8_safe(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_storyboard(out_dir=tmp)
            raw = (Path(tmp) / "subtitles.srt").read_bytes()
        raw.decode("utf-8")

    def test_json_sovereign_fp_in_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            pgc.run_storyboard(out_dir=tmp)
            content = (Path(tmp) / "storyboard.json").read_text(encoding="utf-8")
        self.assertIn(pgc.REPO_FINGERPRINT, content)

    def test_result_has_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_storyboard(out_dir=tmp)
        self.assertIn("json_path", result)
        self.assertIn("srt_path", result)

    def test_result_scene_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_storyboard(out_dir=tmp)
        self.assertGreaterEqual(result["scene_count"], 5)


# ─────────────────────────────────────────────────────────────────────────────
# 11.  INFO COMMAND
# ─────────────────────────────────────────────────────────────────────────────

class TestRunInfo(unittest.TestCase):

    def setUp(self):
        self.info = pgc.run_info()

    def test_returns_dict(self):
        self.assertIsInstance(self.info, dict)

    def test_engine_name(self):
        self.assertIn("PHANTOM GRID", self.info["engine"])
        self.assertIn("CINEMA FORGE", self.info["engine"])

    def test_version_field(self):
        self.assertEqual(self.info["version"], "1.0.0-PROD")

    def test_standard_field(self):
        self.assertEqual(self.info["standard"], "PG-ARCH-CINEMA-MANIFESTO-2026")

    def test_commander_field(self):
        self.assertEqual(self.info["commander"], "Jack Hu")

    def test_sovereign_fp_sha256(self):
        self.assertRegex(self.info["sovereign_fp"], r"^[0-9a-f]{64}$")

    def test_sovereign_fp_matches_constant(self):
        self.assertEqual(self.info["sovereign_fp"], pgc.REPO_FINGERPRINT)

    def test_golden_standards_count(self):
        self.assertEqual(len(self.info["golden_standards"]), 3)

    def test_golden_standards_keys(self):
        for k in ("STD-01", "STD-02", "STD-03"):
            self.assertIn(k, self.info["golden_standards"])

    def test_subtitle_bar_rect_in_info(self):
        self.assertEqual(self.info["subtitle_bar_rect"], [40, 940, 1880, 1050])

    def test_resolutions_present(self):
        self.assertIn("1080p", self.info["resolutions"])

    def test_default_storyboard_scene_count(self):
        self.assertGreaterEqual(
            self.info["default_storyboard"]["scene_count"], 5
        )

    def test_capcut_bridge_info(self):
        cb = self.info["capcut_bridge"]
        self.assertIn("storyboard_file", cb)
        self.assertIn("subtitle_file", cb)

    def test_build_timestamp_iso(self):
        from datetime import datetime
        dt = datetime.fromisoformat(
            self.info["build_timestamp"].replace("Z", "+00:00")
        )
        self.assertIsNotNone(dt)


# ─────────────────────────────────────────────────────────────────────────────
# 12.  CLI ARGUMENT PARSING
# ─────────────────────────────────────────────────────────────────────────────

class TestCLIParsing(unittest.TestCase):

    def setUp(self):
        self.parser = pgc._build_parser()

    def test_build_default_resolution(self):
        args = self.parser.parse_args(["build"])
        self.assertEqual(args.resolution, "1080p")

    def test_build_default_fps(self):
        args = self.parser.parse_args(["build"])
        self.assertEqual(args.fps, 60)

    def test_build_default_out_dir(self):
        args = self.parser.parse_args(["build"])
        self.assertEqual(args.out_dir, "out")

    def test_build_custom_resolution(self):
        args = self.parser.parse_args(["build", "--resolution", "720p"])
        self.assertEqual(args.resolution, "720p")

    def test_build_custom_fps(self):
        args = self.parser.parse_args(["build", "--fps", "30"])
        self.assertEqual(args.fps, 30)

    def test_build_custom_out_dir(self):
        args = self.parser.parse_args(["build", "--out-dir", "/tmp/cinema"])
        self.assertEqual(args.out_dir, "/tmp/cinema")

    def test_storyboard_default_out_dir(self):
        args = self.parser.parse_args(["storyboard"])
        self.assertEqual(args.out_dir, ".")

    def test_storyboard_custom_out_dir(self):
        args = self.parser.parse_args(["storyboard", "--out-dir", "exports"])
        self.assertEqual(args.out_dir, "exports")

    def test_invalid_resolution_rejected(self):
        with self.assertRaises(SystemExit):
            self.parser.parse_args(["build", "--resolution", "8k"])

    def test_info_command(self):
        args = self.parser.parse_args(["info"])
        self.assertEqual(args.command, "info")

    def test_version_command(self):
        args = self.parser.parse_args(["version"])
        self.assertEqual(args.command, "version")


# ─────────────────────────────────────────────────────────────────────────────
# 13.  MAIN() RETURN CODES
# ─────────────────────────────────────────────────────────────────────────────

class TestMainReturnCodes(unittest.TestCase):

    def test_info_returns_zero(self):
        with patch.object(pgc, "run_info", return_value={}):
            code = pgc.main(["info"])
        self.assertEqual(code, 0)

    def test_version_returns_zero(self):
        with patch.object(pgc, "run_info", return_value={}):
            code = pgc.main(["version"])
        self.assertEqual(code, 0)

    def test_no_args_returns_zero(self):
        code = pgc.main([])
        self.assertEqual(code, 0)

    def test_build_success_returns_zero(self):
        with patch.object(pgc, "run_build", return_value={"success": True}):
            code = pgc.main(["build"])
        self.assertEqual(code, 0)

    def test_build_failure_returns_one(self):
        with patch.object(pgc, "run_build", return_value={"success": False}):
            code = pgc.main(["build"])
        self.assertEqual(code, 1)

    def test_storyboard_success_returns_zero(self):
        with patch.object(pgc, "run_storyboard", return_value={"success": True}):
            code = pgc.main(["storyboard"])
        self.assertEqual(code, 0)

    def test_storyboard_failure_returns_one(self):
        with patch.object(pgc, "run_storyboard", return_value={"success": False}):
            code = pgc.main(["storyboard"])
        self.assertEqual(code, 1)


# ─────────────────────────────────────────────────────────────────────────────
# 14.  UTF-8 / WINDOWS ENCODING SAFETY
# ─────────────────────────────────────────────────────────────────────────────

class TestUTF8Safety(unittest.TestCase):

    def test_banner_utf8_encodable(self):
        pgc.BANNER.encode("utf-8")

    def test_repo_fingerprint_ascii_safe(self):
        pgc.REPO_FINGERPRINT.encode("ascii")

    def test_svg_frame_utf8(self):
        scenes   = pgc._default_storyboard()
        layout   = pgc.NoOverlapLayoutEngine(1920, 1080)
        sub_bar  = pgc.SubtitleBar()
        pointer  = pgc.ActivePointer(1920, 1080)
        layout.register_static(sub_bar.bounding_box)
        layout.begin_frame()
        svg = pgc._render_frame_svg(
            scenes[0], 0, 0, (1920, 1080), layout, sub_bar, pointer
        )
        svg.encode("utf-8")

    def test_srt_utf8(self):
        srt = pgc.generate_srt(pgc._default_storyboard())
        srt.encode("utf-8")

    def test_capcut_json_utf8(self):
        data = pgc.build_capcut_json(pgc._default_storyboard())
        json.dumps(data, ensure_ascii=False).encode("utf-8")

    def test_subtitle_bar_svg_utf8(self):
        bar = pgc.SubtitleBar()
        svg = bar.render_svg_fragment("Test text with unicode: OK", 0)
        svg.encode("utf-8")


# ─────────────────────────────────────────────────────────────────────────────
# 15.  INTEGRATION: NO-OVERLAP + SUBTITLE + POINTER COMBINATION
# ─────────────────────────────────────────────────────────────────────────────

class TestIntegration(unittest.TestCase):

    def test_full_frame_pipeline_zero_overlaps(self):
        """
        Run a realistic single-frame pipeline:
        - Register subtitle bar as static.
        - Place 8 dynamic elements at the same position.
        - Fire active pointer events.
        - Verify ZERO overlaps.
        """
        layout  = pgc.NoOverlapLayoutEngine(1920, 1080)
        sub_bar = pgc.SubtitleBar()
        pointer = pgc.ActivePointer(1920, 1080)

        layout.register_static(sub_bar.bounding_box)
        for i in range(5):
            pointer.add_event(0, 9999, f"REGION_{i}",
                              (200 + i * 10, 100 + i * 5, 300, 60))

        layout.begin_frame()
        # Simulate placing 8 text elements at the same origin
        for _ in range(8):
            layout.place(60, 40, 500, 40)

        pointer.render_svg_fragment(500, layout)

        collisions = layout.check_no_overlaps()
        self.assertEqual(len(collisions), 0)

    def test_build_produces_zero_overlap_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = pgc.run_build(out_dir=tmp)
        self.assertEqual(result["total_overlaps"], 0)

    def test_storyboard_json_segment_ids_unique(self):
        scenes = pgc._default_storyboard()
        data   = pgc.build_capcut_json(scenes)
        ids    = [seg["id"] for seg in data["segments"]]
        self.assertEqual(len(ids), len(set(ids)))

    def test_subtitle_bar_registered_as_static_blocks_dynamic(self):
        """
        A dynamic element placed at the same location as the subtitle bar
        must be bumped out of the way.
        """
        layout  = pgc.NoOverlapLayoutEngine(1920, 1080)
        sub_bar = pgc.SubtitleBar()
        layout.register_static(sub_bar.bounding_box)

        layout.begin_frame()
        # Try to place at subtitle bar origin (40, 940)
        placed = layout.place(40, 940, 500, 80)

        # Must not intersect the static subtitle bar box
        self.assertFalse(placed.intersects(sub_bar.bounding_box))

    def test_active_pointer_labels_do_not_overlap_subtitle_bar(self):
        """Active pointer labels must not fall inside the subtitle bar."""
        layout  = pgc.NoOverlapLayoutEngine(1920, 1080)
        sub_bar = pgc.SubtitleBar()
        pointer = pgc.ActivePointer(1920, 1080)

        layout.register_static(sub_bar.bounding_box)
        pointer.add_event(0, 9999, "CRITICAL_REGION", (200, 900, 400, 80))

        layout.begin_frame()
        pointer.render_svg_fragment(500, layout)

        collisions = layout.check_no_overlaps()
        self.assertEqual(len(collisions), 0)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print()
    print("=" * 72)
    print("  PHANTOM GRID™ :: STUDIO CINEMA FORGE  —  Unit Test Suite")
    print(f"  Standard: PG-ARCH-CINEMA-MANIFESTO-2026   Commander: Jack Hu")
    print("=" * 72)
    print()
    unittest.main(verbosity=2)
