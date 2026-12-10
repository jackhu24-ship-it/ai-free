#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_phantom_grid_edr.py
PHANTOM GRID™ :: BLACK-BOX EVENT DATA RECORDER v1.0.0-PROD
Unit-test suite — 100 % coverage across all three EDR modules + CLI.

Run:
    python -m pytest test_phantom_grid_edr.py -v
    python test_phantom_grid_edr.py
"""

import io
import json
import math
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from phantom_grid_edr import (
    BANNER,
    POST_CRASH_S,
    PRE_CRASH_S,
    SAMPLE_RATE_HZ,
    TOTAL_SAMPLES,
    CrashWaveformSVG,
    EDRFrame,
    EDRRingBuffer,
    MerkleTree,
    _merkle_parent,
    _sha256,
    build_parser,
    cmd_dump,
    cmd_info,
    cmd_reconstruct,
    cmd_record,
    cmd_trigger,
    cmd_verify,
    generate_crash_scenario,
    main,
)


# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def _run(argv) -> str:
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        main(argv)
    return buf.getvalue()


def _make_frames(n: int = 10) -> list[EDRFrame]:
    return [
        EDRFrame(seq=i, t_ms=(i - 5) * 10,
                 speed_kmh=80.0 - i, accel_lon=-0.1 * i,
                 accel_lat=0.05 * i, brake_pct=float(i * 5),
                 steer_deg=float(i), airbag=1 if i >= 7 else 0)
        for i in range(n)
    ]


# ═══════════════════════════════════════════════════════════════════════════════
#  1. ASCII BANNER
# ═══════════════════════════════════════════════════════════════════════════════

class TestBanner(unittest.TestCase):

    def test_banner_contains_phantom_grid(self):
        self.assertIn("PHANTOM GRID", BANNER)

    def test_banner_contains_version(self):
        self.assertIn("v1.0.0", BANNER)

    def test_banner_contains_commander(self):
        self.assertIn("Jack Hu", BANNER)

    def test_banner_contains_separator(self):
        self.assertIn("=" * 60, BANNER)

    def test_banner_contains_edr(self):
        self.assertIn("EDR", BANNER)

    def test_banner_is_string(self):
        self.assertIsInstance(BANNER, str)


# ═══════════════════════════════════════════════════════════════════════════════
#  2. EDR CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestEDRConstants(unittest.TestCase):

    def test_sample_rate(self):
        self.assertEqual(SAMPLE_RATE_HZ, 100)

    def test_pre_crash_seconds(self):
        self.assertEqual(PRE_CRASH_S, 5)

    def test_post_crash_seconds(self):
        self.assertEqual(POST_CRASH_S, 5)

    def test_total_samples(self):
        self.assertEqual(TOTAL_SAMPLES, 1000)

    def test_total_samples_arithmetic(self):
        self.assertEqual(TOTAL_SAMPLES, (PRE_CRASH_S + POST_CRASH_S) * SAMPLE_RATE_HZ)


# ═══════════════════════════════════════════════════════════════════════════════
#  3. EDR FRAME
# ═══════════════════════════════════════════════════════════════════════════════

class TestEDRFrame(unittest.TestCase):

    def setUp(self):
        self.frame = EDRFrame(
            seq=0, t_ms=-500, speed_kmh=80.0,
            accel_lon=-0.5, accel_lat=0.2,
            brake_pct=30.0, steer_deg=5.0, airbag=0,
        )

    def test_to_dict_keys(self):
        d = self.frame.to_dict()
        for key in ("seq", "t_ms", "speed_kmh", "accel_lon", "accel_lat",
                    "brake_pct", "steer_deg", "airbag"):
            self.assertIn(key, d)

    def test_to_dict_values(self):
        d = self.frame.to_dict()
        self.assertEqual(d["seq"], 0)
        self.assertEqual(d["t_ms"], -500)
        self.assertAlmostEqual(d["speed_kmh"], 80.0)

    def test_canonical_bytes_is_bytes(self):
        cb = self.frame.canonical_bytes()
        self.assertIsInstance(cb, bytes)

    def test_canonical_bytes_deterministic(self):
        b1 = self.frame.canonical_bytes()
        b2 = self.frame.canonical_bytes()
        self.assertEqual(b1, b2)

    def test_canonical_bytes_differ_for_different_frames(self):
        frame2 = EDRFrame(
            seq=1, t_ms=0, speed_kmh=50.0,
            accel_lon=-5.0, accel_lat=2.0,
            brake_pct=100.0, steer_deg=30.0, airbag=1,
        )
        self.assertNotEqual(self.frame.canonical_bytes(), frame2.canonical_bytes())

    def test_canonical_bytes_contains_json(self):
        cb = self.frame.canonical_bytes()
        d = json.loads(cb.decode("utf-8"))
        self.assertEqual(d["seq"], 0)

    def test_airbag_field_stored(self):
        frame = EDRFrame(
            seq=5, t_ms=50, speed_kmh=20.0,
            accel_lon=-10.0, accel_lat=5.0,
            brake_pct=100.0, steer_deg=0.0, airbag=1,
        )
        self.assertEqual(frame.airbag, 1)


# ═══════════════════════════════════════════════════════════════════════════════
#  4. EDR RING BUFFER
# ═══════════════════════════════════════════════════════════════════════════════

class TestEDRRingBuffer(unittest.TestCase):

    def setUp(self):
        self.ring = EDRRingBuffer(capacity=20)

    def test_init_zero_frames(self):
        self.assertEqual(self.ring.frame_count(), 0)

    def test_init_capacity_zero_raises(self):
        with self.assertRaises(ValueError):
            EDRRingBuffer(capacity=0)

    def test_init_negative_raises(self):
        with self.assertRaises(ValueError):
            EDRRingBuffer(capacity=-1)

    def test_capacity_stored(self):
        self.assertEqual(self.ring.capacity, 20)

    def test_push_raw_increments_count(self):
        self.ring.push_raw(t_ms=-1000, speed_kmh=80.0,
                           accel_lon=-0.1, accel_lat=0.0,
                           brake_pct=0.0, steer_deg=0.0)
        self.assertEqual(self.ring.frame_count(), 1)

    def test_push_raw_returns_edr_frame(self):
        f = self.ring.push_raw(t_ms=0, speed_kmh=50.0,
                               accel_lon=-5.0, accel_lat=2.0,
                               brake_pct=80.0, steer_deg=10.0, airbag=1)
        self.assertIsInstance(f, EDRFrame)

    def test_push_raw_seq_increments(self):
        f1 = self.ring.push_raw(t_ms=-20, speed_kmh=80.0,
                                accel_lon=0.0, accel_lat=0.0,
                                brake_pct=0.0, steer_deg=0.0)
        f2 = self.ring.push_raw(t_ms=-10, speed_kmh=80.0,
                                accel_lon=0.0, accel_lat=0.0,
                                brake_pct=0.0, steer_deg=0.0)
        self.assertLess(f1.seq, f2.seq)

    def test_push_stores_frame(self):
        frames = _make_frames(5)
        for f in frames:
            self.ring.push(f)
        self.assertEqual(self.ring.frame_count(), 5)

    def test_ring_overflow_keeps_capacity(self):
        ring = EDRRingBuffer(capacity=5)
        for i in range(10):
            ring.push_raw(t_ms=i * 10, speed_kmh=float(i),
                          accel_lon=0.0, accel_lat=0.0,
                          brake_pct=0.0, steer_deg=0.0)
        self.assertEqual(ring.frame_count(), 5)

    def test_ring_overflow_keeps_latest(self):
        ring = EDRRingBuffer(capacity=3)
        for i in range(5):
            ring.push_raw(t_ms=i * 10, speed_kmh=float(i * 10),
                          accel_lon=0.0, accel_lat=0.0,
                          brake_pct=0.0, steer_deg=0.0)
        frames = ring.frames()
        # Last 3: i=2,3,4 → speed 20,30,40
        speeds = [f.speed_kmh for f in frames]
        self.assertIn(40.0, speeds)
        self.assertNotIn(0.0, speeds)

    def test_not_triggered_initially(self):
        self.assertFalse(self.ring.is_triggered)

    def test_trigger_sets_flag(self):
        self.ring.trigger()
        self.assertTrue(self.ring.is_triggered)

    def test_trigger_seq_none_before(self):
        self.assertIsNone(self.ring.trigger_seq)

    def test_trigger_seq_set_after_trigger(self):
        self.ring.push_raw(t_ms=0, speed_kmh=80.0,
                           accel_lon=0.0, accel_lat=0.0,
                           brake_pct=0.0, steer_deg=0.0)
        self.ring.trigger()
        self.assertIsNotNone(self.ring.trigger_seq)

    def test_frames_returns_list(self):
        self.ring.push_raw(t_ms=0, speed_kmh=80.0,
                           accel_lon=0.0, accel_lat=0.0,
                           brake_pct=0.0, steer_deg=0.0)
        self.assertIsInstance(self.ring.frames(), list)

    def test_stats_keys(self):
        frames = _make_frames(10)
        for f in frames:
            self.ring.push(f)
        s = self.ring.stats()
        for key in ("capacity", "stored_frames", "triggered",
                    "speed_kmh_max", "accel_lon_peak_g",
                    "accel_lat_peak_g", "airbag_deployed"):
            self.assertIn(key, s)

    def test_stats_empty_buffer(self):
        s = self.ring.stats()
        self.assertEqual(s["stored_frames"], 0)

    def test_stats_airbag_deployed_true(self):
        frames = _make_frames(10)
        for f in frames:
            self.ring.push(f)
        s = self.ring.stats()
        self.assertTrue(s["airbag_deployed"])

    def test_stats_airbag_deployed_false(self):
        ring = EDRRingBuffer(capacity=5)
        ring.push_raw(t_ms=-100, speed_kmh=80.0,
                      accel_lon=0.0, accel_lat=0.0,
                      brake_pct=0.0, steer_deg=0.0, airbag=0)
        self.assertFalse(ring.stats()["airbag_deployed"])

    def test_stats_peak_values(self):
        frames = _make_frames(10)
        for f in frames:
            self.ring.push(f)
        s = self.ring.stats()
        self.assertGreater(s["accel_lon_peak_g"], 0)


# ═══════════════════════════════════════════════════════════════════════════════
#  5. MERKLE TREE
# ═══════════════════════════════════════════════════════════════════════════════

class TestSHA256Helper(unittest.TestCase):

    def test_returns_64_char_hex(self):
        h = _sha256(b"test")
        self.assertEqual(len(h), 64)
        int(h, 16)

    def test_deterministic(self):
        self.assertEqual(_sha256(b"abc"), _sha256(b"abc"))

    def test_different_input_different_hash(self):
        self.assertNotEqual(_sha256(b"a"), _sha256(b"b"))


class TestMerkleParent(unittest.TestCase):

    def test_returns_64_chars(self):
        h = _merkle_parent("a" * 64, "b" * 64)
        self.assertEqual(len(h), 64)

    def test_deterministic(self):
        left, right = "0" * 64, "1" * 64
        self.assertEqual(_merkle_parent(left, right), _merkle_parent(left, right))

    def test_not_commutative(self):
        left, right = "a" * 64, "b" * 64
        self.assertNotEqual(_merkle_parent(left, right), _merkle_parent(right, left))


class TestMerkleTree(unittest.TestCase):

    def setUp(self):
        self.frames = _make_frames(8)
        self.tree   = MerkleTree(self.frames)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            MerkleTree([])

    def test_root_is_64_hex(self):
        self.assertEqual(len(self.tree.root), 64)
        int(self.tree.root, 16)

    def test_leaf_count(self):
        self.assertEqual(self.tree.leaf_count, 8)

    def test_depth_positive(self):
        self.assertGreater(self.tree.depth, 0)

    def test_single_leaf_depth(self):
        t = MerkleTree(_make_frames(1))
        self.assertEqual(t.depth, 1)

    def test_depth_grows_log2(self):
        t8  = MerkleTree(_make_frames(8))
        t16 = MerkleTree(_make_frames(16))
        self.assertGreaterEqual(t16.depth, t8.depth)

    def test_verify_clean_returns_true(self):
        self.assertTrue(self.tree.verify(self.frames))

    def test_verify_empty_list_returns_false(self):
        self.assertFalse(self.tree.verify([]))

    def test_verify_tampered_returns_false(self):
        tampered = list(self.frames)
        orig = tampered[3]
        tampered[3] = EDRFrame(
            seq=orig.seq, t_ms=orig.t_ms,
            speed_kmh=orig.speed_kmh + 1.0,
            accel_lon=orig.accel_lon, accel_lat=orig.accel_lat,
            brake_pct=orig.brake_pct, steer_deg=orig.steer_deg,
            airbag=orig.airbag,
        )
        self.assertFalse(self.tree.verify(tampered))

    def test_verify_wrong_length_returns_false(self):
        self.assertFalse(self.tree.verify(self.frames[:5]))

    def test_different_data_different_root(self):
        frames2 = _make_frames(8)
        # modify one field
        f = frames2[0]
        frames2[0] = EDRFrame(
            seq=f.seq, t_ms=f.t_ms,
            speed_kmh=f.speed_kmh + 99.0,
            accel_lon=f.accel_lon, accel_lat=f.accel_lat,
            brake_pct=f.brake_pct, steer_deg=f.steer_deg,
            airbag=f.airbag,
        )
        tree2 = MerkleTree(frames2)
        self.assertNotEqual(self.tree.root, tree2.root)

    def test_summary_keys(self):
        s = self.tree.summary()
        for key in ("root", "leaf_count", "depth", "root_short"):
            self.assertIn(key, s)

    def test_summary_root_short_ends_ellipsis(self):
        self.assertTrue(self.tree.summary()["root_short"].endswith("…"))

    def test_proof_of_inclusion_valid_index(self):
        proof = self.tree.proof_of_inclusion(0)
        self.assertIsInstance(proof, list)
        self.assertGreater(len(proof), 0)

    def test_proof_of_inclusion_invalid_index_raises(self):
        with self.assertRaises(IndexError):
            self.tree.proof_of_inclusion(999)

    def test_proof_negative_index_raises(self):
        with self.assertRaises(IndexError):
            self.tree.proof_of_inclusion(-1)

    def test_proof_contains_hash_and_direction(self):
        proof = self.tree.proof_of_inclusion(0)
        for step in proof:
            self.assertIn("hash", step)
            self.assertIn("direction", step)

    def test_odd_leaf_count_no_crash(self):
        frames = _make_frames(7)   # odd
        tree = MerkleTree(frames)
        self.assertTrue(tree.verify(frames))

    def test_single_frame_verify(self):
        frames = _make_frames(1)
        tree = MerkleTree(frames)
        self.assertTrue(tree.verify(frames))

    def test_large_tree_verify(self):
        frames = generate_crash_scenario()   # 1000 frames
        tree = MerkleTree(frames)
        self.assertTrue(tree.verify(frames))


# ═══════════════════════════════════════════════════════════════════════════════
#  6. CRASH SCENARIO GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

class TestGenerateCrashScenario(unittest.TestCase):

    def test_returns_correct_count(self):
        frames = generate_crash_scenario()
        self.assertEqual(len(frames), TOTAL_SAMPLES)

    def test_all_frames_are_edr_frame(self):
        for f in generate_crash_scenario():
            self.assertIsInstance(f, EDRFrame)

    def test_deterministic(self):
        a = generate_crash_scenario(seed=99)
        b = generate_crash_scenario(seed=99)
        self.assertEqual(a, b)

    def test_different_seeds_differ(self):
        a = generate_crash_scenario(seed=1)
        b = generate_crash_scenario(seed=2)
        self.assertNotEqual(a, b)

    def test_time_range(self):
        frames = generate_crash_scenario()
        t_min = frames[0].t_ms
        t_max = frames[-1].t_ms
        self.assertEqual(t_min, -PRE_CRASH_S * 1000)
        self.assertEqual(t_max, (POST_CRASH_S * 1000) - (1000 // SAMPLE_RATE_HZ))

    def test_sequential_seq(self):
        frames = generate_crash_scenario()
        for i, f in enumerate(frames):
            self.assertEqual(f.seq, i)

    def test_airbag_deployment_present(self):
        frames = generate_crash_scenario()
        self.assertTrue(any(f.airbag == 1 for f in frames))

    def test_speed_non_negative(self):
        for f in generate_crash_scenario():
            self.assertGreaterEqual(f.speed_kmh, 0.0)

    def test_impact_frame_has_high_decel(self):
        frames = generate_crash_scenario()
        # t_ms == 0 is the impact frame
        impact = next(f for f in frames if f.t_ms == 0)
        self.assertLess(impact.accel_lon, -10.0)

    def test_pre_crash_frames_present(self):
        frames = generate_crash_scenario()
        pre = [f for f in frames if f.t_ms < 0]
        self.assertEqual(len(pre), PRE_CRASH_S * SAMPLE_RATE_HZ)

    def test_post_crash_frames_present(self):
        frames = generate_crash_scenario()
        post = [f for f in frames if f.t_ms > 0]
        self.assertEqual(len(post), POST_CRASH_S * SAMPLE_RATE_HZ - 1)


# ═══════════════════════════════════════════════════════════════════════════════
#  7. CRASH WAVEFORM SVG
# ═══════════════════════════════════════════════════════════════════════════════

class TestCrashWaveformSVG(unittest.TestCase):

    def setUp(self):
        self.frames = generate_crash_scenario()
        tree = MerkleTree(self.frames)
        self.svg = CrashWaveformSVG(self.frames, merkle_root=tree.root)

    def test_render_returns_string(self):
        self.assertIsInstance(self.svg.render(), str)

    def test_render_valid_svg(self):
        svg = self.svg.render()
        self.assertTrue(svg.strip().startswith("<?xml"))
        self.assertIn("<svg", svg)
        self.assertIn("</svg>", svg)

    def test_render_contains_dimensions(self):
        svg = self.svg.render()
        self.assertIn(f'width="{CrashWaveformSVG.W}"', svg)
        self.assertIn(f'height="{CrashWaveformSVG.H}"', svg)

    def test_render_contains_phantom_grid(self):
        self.assertIn("PHANTOM GRID", self.svg.render())

    def test_render_contains_merkle_hash(self):
        svg = self.svg.render()
        self.assertIn("Merkle", svg)

    def test_render_contains_trigger_marker(self):
        svg = self.svg.render()
        self.assertIn("TRIGGER", svg)

    def test_render_contains_waveforms(self):
        svg = self.svg.render()
        self.assertIn("<polyline", svg)

    def test_render_contains_track_labels(self):
        svg = self.svg.render()
        for label, *_ in CrashWaveformSVG.TRACKS:
            # Track label abbreviated — check key part
            key = label.split(" ")[0]
            self.assertIn(key, svg)

    def test_render_contains_time_axis(self):
        svg = self.svg.render()
        self.assertIn("+0.0s", svg)

    def test_save_creates_file(self):
        path = "test_edr_waveform.svg"
        try:
            self.svg.save(path)
            self.assertTrue(os.path.exists(path))
            with open(path, encoding="utf-8") as fh:
                self.assertIn("<svg", fh.read())
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_empty_frames_renders_without_crash(self):
        svg = CrashWaveformSVG([], merkle_root="")
        result = svg.render()
        self.assertIn("<svg", result)

    def test_t_to_x_trigger_at_centre(self):
        # With −5000 → +4990 range, trigger at t=0 should be ~midway
        svg = self.svg
        x_min = svg._t_to_x(-5000)
        x_max = svg._t_to_x(4990)
        x_trig = svg._t_to_x(0)
        self.assertGreater(x_trig, x_min)
        self.assertLess(x_trig, x_max)

    def test_val_to_y_clamping(self):
        # Values beyond y_range should clamp, not error
        y1 = self.svg._val_to_y(9999.0, 0)
        y2 = self.svg._val_to_y(-9999.0, 0)
        self.assertGreaterEqual(y1, 0.0)
        self.assertLessEqual(y2, self.svg.H)

    def test_tracks_count(self):
        self.assertEqual(len(CrashWaveformSVG.TRACKS), 5)

    def test_merkle_root_in_hud(self):
        tree = MerkleTree(self.frames)
        svg = CrashWaveformSVG(self.frames, merkle_root=tree.root)
        self.assertIn(tree.root[:20], svg.render())


# ═══════════════════════════════════════════════════════════════════════════════
#  8. CLI — ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════════════════════

class TestCLIParser(unittest.TestCase):

    def test_record_parsed(self):
        args = build_parser().parse_args(["record"])
        self.assertEqual(args.command, "record")

    def test_record_default_frames(self):
        args = build_parser().parse_args(["record"])
        self.assertEqual(args.frames, str(TOTAL_SAMPLES))

    def test_record_custom_frames(self):
        args = build_parser().parse_args(["record", "--frames", "200"])
        self.assertEqual(args.frames, "200")

    def test_trigger_parsed(self):
        args = build_parser().parse_args(["trigger"])
        self.assertEqual(args.command, "trigger")

    def test_dump_parsed(self):
        args = build_parser().parse_args(["dump"])
        self.assertEqual(args.command, "dump")

    def test_dump_default_frames(self):
        args = build_parser().parse_args(["dump"])
        self.assertEqual(args.frames, "20")

    def test_verify_parsed(self):
        args = build_parser().parse_args(["verify"])
        self.assertEqual(args.command, "verify")

    def test_reconstruct_parsed(self):
        args = build_parser().parse_args(["reconstruct"])
        self.assertEqual(args.command, "reconstruct")

    def test_reconstruct_default_out(self):
        args = build_parser().parse_args(["reconstruct"])
        self.assertEqual(args.out, "edr_crash_reconstruction.svg")

    def test_reconstruct_custom_out(self):
        args = build_parser().parse_args(["reconstruct", "--out", "my.svg"])
        self.assertEqual(args.out, "my.svg")

    def test_info_parsed(self):
        args = build_parser().parse_args(["info"])
        self.assertEqual(args.command, "info")

    def test_missing_subcommand_raises(self):
        with self.assertRaises(SystemExit):
            build_parser().parse_args([])

    def test_record_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["record"]).func, cmd_record)

    def test_trigger_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["trigger"]).func, cmd_trigger)

    def test_dump_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["dump"]).func, cmd_dump)

    def test_verify_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["verify"]).func, cmd_verify)

    def test_reconstruct_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["reconstruct"]).func, cmd_reconstruct)

    def test_info_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["info"]).func, cmd_info)


# ═══════════════════════════════════════════════════════════════════════════════
#  9. CLI COMMAND SMOKE TESTS
# ═══════════════════════════════════════════════════════════════════════════════

class TestCLICommands(unittest.TestCase):

    def test_info_outputs_json(self):
        out = _run(["info"])
        start = out.find("{")
        self.assertGreater(start, -1)
        json.loads(out[start:])

    def test_info_contains_phantom_grid(self):
        out = _run(["info"])
        self.assertIn("PHANTOM GRID", out)

    def test_info_mentions_un_r160(self):
        out = _run(["info"])
        self.assertIn("R160", out)

    def test_record_outputs_stats(self):
        out = _run(["record", "--frames", "100"])
        self.assertIn("stored_frames", out)

    def test_record_banner_present(self):
        out = _run(["record"])
        self.assertIn("PHANTOM GRID", out)

    def test_trigger_outputs_merkle(self):
        out = _run(["trigger"])
        self.assertIn("merkle_root", out)

    def test_trigger_outputs_triggered_true(self):
        out = _run(["trigger"])
        self.assertIn('"triggered": true', out)

    def test_dump_outputs_frames(self):
        out = _run(["dump", "--frames", "5"])
        self.assertIn("dump", out)

    def test_verify_outputs_integrity(self):
        out = _run(["verify"])
        self.assertIn("integrity_clean", out)

    def test_verify_detects_tamper(self):
        out = _run(["verify"])
        self.assertIn('"tamper_detected": true', out)

    def test_verify_clean_true(self):
        out = _run(["verify"])
        self.assertIn('"integrity_clean": true', out)

    def test_reconstruct_creates_svg(self):
        path = "test_cli_edr.svg"
        try:
            _run(["reconstruct", "--out", path])
            self.assertTrue(os.path.exists(path))
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_reconstruct_prints_filename(self):
        path = "test_cli_edr2.svg"
        try:
            out = _run(["reconstruct", "--out", path])
            self.assertIn(path, out)
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_main_none_uses_sysargv(self):
        with patch("sys.argv", ["pg-edr", "info"]):
            buf = io.StringIO()
            with patch("sys.stdout", buf):
                main(None)
            self.assertIn("PHANTOM GRID", buf.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
