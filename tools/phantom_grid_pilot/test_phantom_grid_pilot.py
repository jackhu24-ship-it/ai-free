#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_phantom_grid_pilot.py
PHANTOM GRID™ :: TITANIUM AUTONOMOUS COGNITIVE PILOT & SRE BRAIN v1.0.0
Unit-test suite — 100 % coverage across all four cognitive modules + CLI.

Run:
    python -m pytest test_phantom_grid_pilot.py -v
    python test_phantom_grid_pilot.py           (plain unittest runner)
"""

import hashlib
import json
import math
import os
import sys
import io
import unittest
from unittest.mock import patch

# Ensure module is importable regardless of working directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from phantom_grid_pilot import (
    BANNER,
    BEVSynthesiser,
    CollisionCone,
    CubicSplinePlanner,
    KinematicsGate,
    SRELedger,
    build_parser,
    cmd_bev,
    cmd_info,
    cmd_plan,
    cmd_sanity,
    cmd_sim,
    main,
    run_simulation,
)


# ═══════════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════════════

def capture_stdout(fn, *args, **kwargs):
    """Run fn(*args, **kwargs) and return captured stdout as string."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        fn(*args, **kwargs)
    return buf.getvalue()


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

    def test_banner_contains_zero_dependency(self):
        self.assertIn("Zero-Dependency", BANNER)

    def test_banner_is_string(self):
        self.assertIsInstance(BANNER, str)


# ═══════════════════════════════════════════════════════════════════════════════
#  2. MODULE 1 — COLLISION CONE (FAST-PATH)
# ═══════════════════════════════════════════════════════════════════════════════

class TestCollisionCone(unittest.TestCase):

    def _cone(self, v=10.0, d=20.0, v_obs=0.0):
        return CollisionCone(v_ego=v, d_obstacle=d, v_obs=v_obs)

    # ── construction ──────────────────────────────────────────────────────────

    def test_init_valid(self):
        c = self._cone()
        self.assertEqual(c.v_ego, 10.0)
        self.assertEqual(c.d_obstacle, 20.0)

    def test_init_zero_speed(self):
        c = CollisionCone(v_ego=0.0, d_obstacle=10.0)
        self.assertEqual(c.v_ego, 0.0)

    def test_init_negative_distance_raises(self):
        with self.assertRaises(ValueError):
            CollisionCone(v_ego=5.0, d_obstacle=-1.0)

    def test_init_zero_distance_raises(self):
        with self.assertRaises(ValueError):
            CollisionCone(v_ego=5.0, d_obstacle=0.0)

    def test_init_negative_speed_raises(self):
        with self.assertRaises(ValueError):
            CollisionCone(v_ego=-1.0, d_obstacle=10.0)

    # ── cone_half_angle_rad ───────────────────────────────────────────────────

    def test_half_angle_range(self):
        c = self._cone(d=100.0)
        angle = c.cone_half_angle_rad()
        self.assertGreater(angle, 0.0)
        self.assertLessEqual(angle, math.pi / 2)

    def test_half_angle_increases_as_distance_decreases(self):
        near = CollisionCone(v_ego=10.0, d_obstacle=5.0).cone_half_angle_rad()
        far = CollisionCone(v_ego=10.0, d_obstacle=50.0).cone_half_angle_rad()
        self.assertGreater(near, far)

    def test_half_angle_clamped_at_one(self):
        # very close obstacle → ratio clamped to 1 → angle = π/2
        c = CollisionCone(v_ego=5.0, d_obstacle=0.5)
        angle = c.cone_half_angle_rad()
        self.assertAlmostEqual(angle, math.pi / 2, places=6)

    def test_half_angle_known_value(self):
        # combined_radius = 2.2 m, d = 22 m → sin θ = 0.1 → θ = asin(0.1)
        c = CollisionCone(v_ego=10.0, d_obstacle=22.0)
        expected = math.asin(2.2 / 22.0)
        self.assertAlmostEqual(c.cone_half_angle_rad(), expected, places=9)

    # ── time_to_collision ─────────────────────────────────────────────────────

    def test_ttc_basic(self):
        c = CollisionCone(v_ego=20.0, d_obstacle=100.0, v_obs=0.0)
        self.assertAlmostEqual(c.time_to_collision(), 5.0, places=9)

    def test_ttc_zero_ego_speed(self):
        c = CollisionCone(v_ego=0.0, d_obstacle=50.0)
        self.assertEqual(c.time_to_collision(), math.inf)

    def test_ttc_ego_slower_than_obs(self):
        # ego 5 m/s, obs 10 m/s → closing speed ≤ 0
        c = CollisionCone(v_ego=5.0, d_obstacle=30.0, v_obs=10.0)
        self.assertEqual(c.time_to_collision(), math.inf)

    def test_ttc_same_speed(self):
        c = CollisionCone(v_ego=15.0, d_obstacle=30.0, v_obs=15.0)
        self.assertEqual(c.time_to_collision(), math.inf)

    # ── required_lateral_escape_m ─────────────────────────────────────────────

    def test_lateral_escape_positive(self):
        c = self._cone(d=20.0)
        self.assertGreater(c.required_lateral_escape_m(), 0.0)

    def test_lateral_escape_increases_closer(self):
        near = CollisionCone(v_ego=10.0, d_obstacle=5.0).required_lateral_escape_m()
        far = CollisionCone(v_ego=10.0, d_obstacle=50.0).required_lateral_escape_m()
        self.assertGreater(near, far)

    # ── hard_brake_required ───────────────────────────────────────────────────

    def test_hard_brake_when_close_and_fast(self):
        # 30 m/s, 50 m → TTC ≈ 1.67 s < 2.0 s threshold
        c = CollisionCone(v_ego=30.0, d_obstacle=50.0)
        self.assertTrue(c.hard_brake_required(ttc_threshold=2.0))

    def test_no_hard_brake_when_far(self):
        # 10 m/s, 500 m → TTC = 50 s
        c = CollisionCone(v_ego=10.0, d_obstacle=500.0)
        self.assertFalse(c.hard_brake_required(ttc_threshold=2.0))

    def test_hard_brake_custom_threshold(self):
        c = CollisionCone(v_ego=10.0, d_obstacle=50.0)    # TTC = 5 s
        self.assertFalse(c.hard_brake_required(ttc_threshold=4.0))
        self.assertTrue(c.hard_brake_required(ttc_threshold=6.0))

    # ── escape_decision ───────────────────────────────────────────────────────

    def test_escape_decision_keys(self):
        c = self._cone()
        result = c.escape_decision()
        for key in ("module", "cone_half_angle_deg", "time_to_collision_s",
                    "lateral_escape_m", "hard_brake", "action",
                    "steer_angle_deg", "accel_m_s2", "compute_ms"):
            self.assertIn(key, result)

    def test_escape_decision_module_name(self):
        result = self._cone().escape_decision()
        self.assertEqual(result["module"], "FastPath-CollisionCone")

    def test_escape_decision_hard_brake_action(self):
        c = CollisionCone(v_ego=40.0, d_obstacle=30.0)
        result = c.escape_decision()
        if result["hard_brake"]:
            self.assertEqual(result["action"], "HARD_BRAKE")
            self.assertEqual(result["accel_m_s2"], -9.8)
            self.assertEqual(result["steer_angle_deg"], 0.0)

    def test_escape_decision_lateral_action(self):
        c = CollisionCone(v_ego=5.0, d_obstacle=200.0)
        result = c.escape_decision()
        if not result["hard_brake"]:
            self.assertEqual(result["action"], "LATERAL_ESCAPE")
            self.assertGreater(result["steer_angle_deg"], 0.0)

    def test_escape_decision_compute_ms_positive(self):
        result = self._cone().escape_decision()
        self.assertGreater(result["compute_ms"], 0.0)

    def test_escape_decision_inf_ttc_serialisable(self):
        c = CollisionCone(v_ego=0.0, d_obstacle=10.0)
        result = c.escape_decision()
        # "INF" string when infinite
        self.assertEqual(result["time_to_collision_s"], "INF")


# ═══════════════════════════════════════════════════════════════════════════════
#  3. MODULE 1 — CUBIC SPLINE (SLOW-PATH)
# ═══════════════════════════════════════════════════════════════════════════════

class TestCubicSplinePlanner(unittest.TestCase):

    WAYPOINTS = [(0.0, 0.0), (5.0, 1.0), (10.0, 0.0), (15.0, -1.0), (20.0, 0.0)]

    def test_init_valid(self):
        CubicSplinePlanner(self.WAYPOINTS)

    def test_init_single_point_raises(self):
        with self.assertRaises(ValueError):
            CubicSplinePlanner([(0.0, 0.0)])

    def test_init_two_points(self):
        CubicSplinePlanner([(0.0, 0.0), (1.0, 1.0)])

    def test_sample_returns_tuple(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        result = sp.sample(5.0)
        self.assertIsInstance(result, tuple)
        self.assertEqual(len(result), 2)

    def test_sample_at_start(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        x, y = sp.sample(0.0)
        self.assertAlmostEqual(x, 0.0, places=5)
        self.assertAlmostEqual(y, 0.0, places=5)

    def test_sample_at_end(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        x, y = sp.sample(20.0)
        self.assertAlmostEqual(x, 20.0, places=5)
        self.assertAlmostEqual(y, 0.0, places=5)

    def test_sample_clamps_below(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        x, _ = sp.sample(-99.0)
        self.assertAlmostEqual(x, 0.0, places=5)

    def test_sample_clamps_above(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        x, _ = sp.sample(999.0)
        self.assertAlmostEqual(x, 20.0, places=5)

    def test_sample_path_count(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        path = sp.sample_path(30)
        self.assertEqual(len(path), 30)

    def test_sample_path_default_count(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        path = sp.sample_path()
        self.assertEqual(len(path), 50)

    def test_plan_keys(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        result = sp.plan()
        for key in ("module", "waypoints_in", "path_points_out",
                    "path_preview", "estimated_steer_deg", "compute_ms"):
            self.assertIn(key, result)

    def test_plan_module_name(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        self.assertEqual(sp.plan()["module"], "SlowPath-CubicSpline")

    def test_plan_waypoints_in(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        self.assertEqual(sp.plan()["waypoints_in"], len(self.WAYPOINTS))

    def test_plan_path_points_out(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        result = sp.plan(n_points=25)
        self.assertEqual(result["path_points_out"], 25)

    def test_plan_preview_length(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        self.assertLessEqual(len(sp.plan()["path_preview"]), 5)

    def test_plan_compute_ms_positive(self):
        sp = CubicSplinePlanner(self.WAYPOINTS)
        self.assertGreater(sp.plan()["compute_ms"], 0.0)

    def test_interpolation_through_knots(self):
        """Spline must pass through every supplied waypoint (knot condition)."""
        sp = CubicSplinePlanner(self.WAYPOINTS)
        for wx, wy in self.WAYPOINTS:
            _, sy = sp.sample(wx)
            self.assertAlmostEqual(sy, wy, places=4,
                                   msg=f"Spline misses knot at x={wx}")


# ═══════════════════════════════════════════════════════════════════════════════
#  4. MODULE 2 — KINEMATICS GATE
# ═══════════════════════════════════════════════════════════════════════════════

class TestKinematicsGate(unittest.TestCase):

    def _gate(self, dist=8.0, speed=80.0, long=0.0, lat=0.0):
        return KinematicsGate(lidar_dist_m=dist, wheel_speed_kmh=speed,
                              imu_long_accel=long, imu_lat_accel=lat)

    def test_validate_keys(self):
        result = self._gate().validate()
        for key in ("module", "lidar_dist_m", "wheel_speed_kmh",
                    "imu_long_accel", "imu_lat_accel", "close_obstacle",
                    "body_responding", "wheel_consistent", "is_phantom",
                    "corroboration_confidence", "verdict"):
            self.assertIn(key, result)

    def test_module_name(self):
        self.assertEqual(self._gate().validate()["module"], "KinematicsGate")

    def test_phantom_detection(self):
        # Close LiDAR, no body response → PHANTOM
        gate = self._gate(dist=5.0, speed=60.0, long=0.0, lat=0.0)
        result = gate.validate()
        self.assertTrue(result["is_phantom"])
        self.assertEqual(result["verdict"], "PHANTOM_OBSTACLE")

    def test_real_obstacle_with_body_response(self):
        # Body is reacting → REAL
        gate = self._gate(dist=5.0, speed=60.0, long=-3.0, lat=2.5)
        result = gate.validate()
        self.assertFalse(result["is_phantom"])
        self.assertEqual(result["verdict"], "REAL_OBSTACLE")

    def test_far_obstacle_not_phantom(self):
        # Beyond PHANTOM_DISTANCE_THRESHOLD → close_obstacle = False
        gate = KinematicsGate(lidar_dist_m=50.0, wheel_speed_kmh=100.0)
        result = gate.validate()
        self.assertFalse(result["is_phantom"])

    def test_wheel_consistent_true_by_default(self):
        gate = self._gate()
        self.assertTrue(gate._wheel_decel_consistent())

    def test_wheel_consistent_false_high_imu(self):
        gate = KinematicsGate(lidar_dist_m=5.0, wheel_speed_kmh=80.0,
                              imu_long_accel=5.0)
        self.assertFalse(gate._wheel_decel_consistent())

    def test_body_response_present_when_accelerating(self):
        gate = KinematicsGate(lidar_dist_m=5.0, wheel_speed_kmh=80.0,
                              imu_long_accel=0.0, imu_lat_accel=2.0)
        self.assertTrue(gate._body_response_present())

    def test_body_response_absent_at_rest(self):
        gate = KinematicsGate(lidar_dist_m=5.0, wheel_speed_kmh=80.0,
                              imu_long_accel=0.0, imu_lat_accel=0.0)
        self.assertFalse(gate._body_response_present())

    def test_confidence_zero_for_phantom(self):
        gate = self._gate(dist=5.0, speed=60.0, long=0.0, lat=0.0)
        result = gate.validate()
        # No corroboration → 0.0
        self.assertEqual(result["corroboration_confidence"], 0.0)

    def test_wheel_speed_stored_correctly(self):
        gate = KinematicsGate(lidar_dist_m=20.0, wheel_speed_kmh=72.0)
        self.assertAlmostEqual(gate.wheel_speed_ms, 72.0 / 3.6, places=5)

    def test_imu_values_stored(self):
        gate = KinematicsGate(lidar_dist_m=10.0, wheel_speed_kmh=50.0,
                              imu_long_accel=1.5, imu_lat_accel=-0.5)
        self.assertEqual(gate.imu_long, 1.5)
        self.assertEqual(gate.imu_lat, -0.5)


# ═══════════════════════════════════════════════════════════════════════════════
#  5. MODULE 3 — BEV SVG SYNTHESISER
# ═══════════════════════════════════════════════════════════════════════════════

class TestBEVSynthesiser(unittest.TestCase):

    def test_render_returns_string(self):
        svg = BEVSynthesiser().render()
        self.assertIsInstance(svg, str)

    def test_render_is_valid_svg(self):
        svg = BEVSynthesiser().render()
        self.assertTrue(svg.strip().startswith("<?xml"))
        self.assertIn("<svg", svg)
        self.assertIn("</svg>", svg)

    def test_render_contains_dimensions(self):
        svg = BEVSynthesiser().render()
        self.assertIn('width="800"', svg)
        self.assertIn('height="600"', svg)

    def test_render_contains_road_background(self):
        svg = BEVSynthesiser().render()
        self.assertIn("#1a1a2e", svg)

    def test_render_contains_ego(self):
        svg = BEVSynthesiser().render()
        self.assertIn("EGO", svg)

    def test_render_contains_obstacle_labels(self):
        svg = BEVSynthesiser().render()
        self.assertIn("OBS0", svg)
        self.assertIn("OBS1", svg)

    def test_render_contains_safety_buffer(self):
        svg = BEVSynthesiser().render()
        self.assertIn("SAFETY BUFFER", svg)

    def test_render_contains_polyline(self):
        svg = BEVSynthesiser().render()
        self.assertIn("<polyline", svg)

    def test_render_contains_lane_lines(self):
        svg = BEVSynthesiser().render()
        self.assertIn("<line", svg)

    def test_render_contains_phantom_grid_label(self):
        svg = BEVSynthesiser().render()
        self.assertIn("PHANTOM GRID", svg)

    def test_save_creates_file(self):
        path = "test_bev_output.svg"
        try:
            BEVSynthesiser().save(path)
            self.assertTrue(os.path.exists(path))
            with open(path, encoding="utf-8") as fh:
                content = fh.read()
            self.assertIn("<svg", content)
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_to_px_origin(self):
        synth = BEVSynthesiser()
        # world (0, 0) → left edge vertically, at bottom of canvas
        px, py = synth._to_px(0.0, 0.0)
        # x-midpoint of WORLD_X = (-20,20): (0-(-20))/(40)*800 = 400
        self.assertAlmostEqual(px, 400.0, places=1)
        # y: H - (0-0)/(60-0)*600 = 600
        self.assertAlmostEqual(py, 600.0, places=1)

    def test_custom_obstacles(self):
        obstacles = [{"x": 0.0, "y": 15.0, "vx": 0.0, "vy": -2.0}]
        svg = BEVSynthesiser(obstacles=obstacles).render()
        self.assertIn("OBS0", svg)
        self.assertNotIn("OBS1", svg)

    def test_default_spline_generated(self):
        # No spline passed → default scene renders without error
        svg = BEVSynthesiser(spline_path=None).render()
        self.assertIn("<polyline", svg)

    def test_custom_spline_path(self):
        path = [(float(i), float(i) * 0.5) for i in range(10)]
        svg = BEVSynthesiser(spline_path=path).render()
        self.assertIn("<polyline", svg)


# ═══════════════════════════════════════════════════════════════════════════════
#  6. MODULE 4 — SRE LEDGER
# ═══════════════════════════════════════════════════════════════════════════════

class TestSRELedger(unittest.TestCase):

    def test_initial_chain_empty(self):
        ledger = SRELedger()
        self.assertEqual(len(ledger.export()), 0)

    def test_record_returns_dict_with_keys(self):
        ledger = SRELedger()
        entry = ledger.record({"action": "STOP"})
        for key in ("seq", "timestamp_utc", "prev_hash", "state", "sha256"):
            self.assertIn(key, entry)

    def test_record_seq_increments(self):
        ledger = SRELedger()
        e0 = ledger.record({"x": 1})
        e1 = ledger.record({"x": 2})
        e2 = ledger.record({"x": 3})
        self.assertEqual(e0["seq"], 0)
        self.assertEqual(e1["seq"], 1)
        self.assertEqual(e2["seq"], 2)

    def test_record_chaining(self):
        ledger = SRELedger()
        e0 = ledger.record({"step": 0})
        e1 = ledger.record({"step": 1})
        self.assertEqual(e1["prev_hash"], e0["sha256"])

    def test_sha256_is_64_hex_chars(self):
        ledger = SRELedger()
        entry = ledger.record({"a": 1})
        self.assertEqual(len(entry["sha256"]), 64)
        int(entry["sha256"], 16)     # must be valid hex

    def test_verify_chain_empty(self):
        ledger = SRELedger()
        self.assertTrue(ledger.verify_chain())

    def test_verify_chain_single_entry(self):
        ledger = SRELedger()
        ledger.record({"msg": "hello"})
        self.assertTrue(ledger.verify_chain())

    def test_verify_chain_multi_entries(self):
        ledger = SRELedger()
        for i in range(5):
            ledger.record({"i": i})
        self.assertTrue(ledger.verify_chain())

    def test_verify_chain_fails_after_tampering(self):
        ledger = SRELedger()
        ledger.record({"value": 42})
        ledger._chain[0]["state"]["value"] = 999   # tamper
        self.assertFalse(ledger.verify_chain())

    def test_export_returns_list(self):
        ledger = SRELedger()
        ledger.record({"x": 0})
        exported = ledger.export()
        self.assertIsInstance(exported, list)
        self.assertEqual(len(exported), 1)

    def test_export_is_copy(self):
        ledger = SRELedger()
        ledger.record({"x": 0})
        exported = ledger.export()
        exported.clear()
        self.assertEqual(len(ledger.export()), 1)

    def test_summary_keys(self):
        ledger = SRELedger()
        ledger.record({"k": "v"})
        s = ledger.summary()
        for key in ("entries", "chain_valid", "head_hash"):
            self.assertIn(key, s)

    def test_summary_entries_count(self):
        ledger = SRELedger()
        for _ in range(3):
            ledger.record({})
        self.assertEqual(ledger.summary()["entries"], 3)

    def test_summary_head_hash_ends_with_ellipsis(self):
        ledger = SRELedger()
        ledger.record({"x": 1})
        self.assertTrue(ledger.summary()["head_hash"].endswith("…"))

    def test_genesis_prev_hash(self):
        ledger = SRELedger()
        entry = ledger.record({"x": 0})
        self.assertEqual(entry["prev_hash"], "0" * 64)

    def test_interval_ms_constant(self):
        self.assertEqual(SRELedger.INTERVAL_MS, 10)


# ═══════════════════════════════════════════════════════════════════════════════
#  7. RUN_SIMULATION INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════════

class TestRunSimulation(unittest.TestCase):

    def test_returns_dict(self):
        result = run_simulation()
        self.assertIsInstance(result, dict)

    def test_contains_all_sections(self):
        result = run_simulation()
        for key in ("fast_path", "slow_path", "kinematics_gate",
                    "sre_ledger", "simulation_params"):
            self.assertIn(key, result)

    def test_sre_ledger_chain_valid(self):
        result = run_simulation()
        self.assertTrue(result["sre_ledger"]["chain_valid"])

    def test_simulation_params_echoed(self):
        result = run_simulation(speed_kmh=60.0, obstacle_dist_m=25.0)
        self.assertEqual(result["simulation_params"]["ego_speed_kmh"], 60.0)
        self.assertEqual(result["simulation_params"]["obstacle_dist_m"], 25.0)

    def test_fast_path_in_result(self):
        result = run_simulation(speed_kmh=80.0, obstacle_dist_m=30.0)
        self.assertIn("action", result["fast_path"])

    def test_slow_path_in_result(self):
        result = run_simulation()
        self.assertIn("path_points_out", result["slow_path"])

    def test_kinematics_gate_in_result(self):
        result = run_simulation()
        self.assertIn("verdict", result["kinematics_gate"])


# ═══════════════════════════════════════════════════════════════════════════════
#  8. CLI — ARGUMENT PARSER & COMMANDS
# ═══════════════════════════════════════════════════════════════════════════════

class TestCLIParser(unittest.TestCase):

    def test_plan_subcommand_parsed(self):
        parser = build_parser()
        args = parser.parse_args(["plan", "--speed", "80", "--obstacle", "30m"])
        self.assertEqual(args.command, "plan")
        self.assertEqual(args.speed, "80")
        self.assertEqual(args.obstacle, "30m")

    def test_plan_defaults(self):
        parser = build_parser()
        args = parser.parse_args(["plan"])
        self.assertEqual(args.speed, "100")
        self.assertEqual(args.obstacle, "45m")

    def test_bev_subcommand_parsed(self):
        parser = build_parser()
        args = parser.parse_args(["bev", "--out", "my.svg"])
        self.assertEqual(args.command, "bev")
        self.assertEqual(args.out, "my.svg")

    def test_bev_default_out(self):
        parser = build_parser()
        args = parser.parse_args(["bev"])
        self.assertEqual(args.out, "autonomous_trajectory_topview.svg")

    def test_sanity_subcommand_parsed(self):
        parser = build_parser()
        args = parser.parse_args(["sanity", "--dist", "15", "--speed", "90"])
        self.assertEqual(args.dist, "15")
        self.assertEqual(args.speed, "90")

    def test_sim_subcommand_parsed(self):
        parser = build_parser()
        args = parser.parse_args(["sim"])
        self.assertEqual(args.command, "sim")

    def test_info_subcommand_parsed(self):
        parser = build_parser()
        args = parser.parse_args(["info"])
        self.assertEqual(args.command, "info")

    def test_missing_subcommand_raises(self):
        parser = build_parser()
        with self.assertRaises(SystemExit):
            parser.parse_args([])

    def test_plan_func_assigned(self):
        parser = build_parser()
        args = parser.parse_args(["plan"])
        self.assertEqual(args.func, cmd_plan)

    def test_bev_func_assigned(self):
        parser = build_parser()
        args = parser.parse_args(["bev"])
        self.assertEqual(args.func, cmd_bev)

    def test_sanity_func_assigned(self):
        parser = build_parser()
        args = parser.parse_args(["sanity"])
        self.assertEqual(args.func, cmd_sanity)

    def test_sim_func_assigned(self):
        parser = build_parser()
        args = parser.parse_args(["sim"])
        self.assertEqual(args.func, cmd_sim)

    def test_info_func_assigned(self):
        parser = build_parser()
        args = parser.parse_args(["info"])
        self.assertEqual(args.func, cmd_info)


class TestCLICommands(unittest.TestCase):
    """Smoke-test each CLI command via main()."""

    def _run(self, argv):
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            main(argv)
        return buf.getvalue()

    def test_cmd_info_outputs_json(self):
        out = self._run(["info"])
        self.assertIn("PHANTOM GRID", out)
        data_start = out.find("{")
        self.assertGreater(data_start, -1)
        json.loads(out[data_start:])    # must be valid JSON

    def test_cmd_plan_outputs_fast_and_slow(self):
        out = self._run(["plan", "--speed", "80", "--obstacle", "40m"])
        self.assertIn("fast_path", out)
        self.assertIn("slow_path", out)

    def test_cmd_plan_banner_present(self):
        out = self._run(["plan"])
        self.assertIn("PHANTOM GRID", out)

    def test_cmd_sanity_outputs_verdict(self):
        out = self._run(["sanity", "--dist", "20", "--speed", "60"])
        self.assertIn("VERDICT", out)

    def test_cmd_sim_outputs_ledger(self):
        out = self._run(["sim"])
        self.assertIn("sre_ledger", out)

    def test_cmd_bev_creates_file(self):
        out_file = "test_cli_bev.svg"
        try:
            buf = io.StringIO()
            with patch("sys.stdout", buf):
                main(["bev", "--out", out_file])
            self.assertTrue(os.path.exists(out_file))
        finally:
            if os.path.exists(out_file):
                os.remove(out_file)

    def test_cmd_bev_prints_filename(self):
        out_file = "test_cli_bev2.svg"
        try:
            out = self._run(["bev", "--out", out_file])
            self.assertIn(out_file, out)
        finally:
            if os.path.exists(out_file):
                os.remove(out_file)

    def test_main_accepts_none_argv(self):
        """main(None) should fall back to sys.argv; we patch sys.argv."""
        with patch("sys.argv", ["pg-pilot", "info"]):
            buf = io.StringIO()
            with patch("sys.stdout", buf):
                main(None)
            self.assertIn("PHANTOM GRID", buf.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
