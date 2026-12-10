#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_phantom_grid_vision.py
PHANTOM GRID™ :: 3D NEURAL TWIN VISUALIZER v1.0.0-PROD
Unit-test suite — 100 % coverage across all three 3D modules + CLI.

Run:
    python -m pytest test_phantom_grid_vision.py -v
    python test_phantom_grid_vision.py
"""

import io
import json
import math
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from phantom_grid_vision import (
    BANNER,
    BOX_EDGES,
    DEMO_BOXES,
    EGO_BOX,
    BoundingBox3D,
    IsoSVGRenderer,
    Matrix4,
    Vec2,
    Vec3,
    Vec4,
    _ISO_MAT,
    aabb_from_points,
    build_parser,
    cmd_info,
    cmd_pointcloud,
    cmd_project,
    cmd_render,
    generate_lidar_pointcloud,
    main,
    make_ground_grid,
    mat4_identity,
    mat4_mul,
    mat4_rotate_x,
    mat4_rotate_y,
    mat4_rotate_z,
    mat4_scale,
    mat4_transform,
    mat4_translate,
    mat4_transpose,
    project_iso,
    project_points,
)

EPS = 1e-6


def _run(argv) -> str:
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        main(argv)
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

    def test_banner_contains_visualizer(self):
        self.assertIn("VISUALIZER", BANNER)

    def test_banner_is_string(self):
        self.assertIsInstance(BANNER, str)


# ═══════════════════════════════════════════════════════════════════════════════
#  2. MATRIX OPERATIONS
# ═══════════════════════════════════════════════════════════════════════════════

class TestMat4Identity(unittest.TestCase):

    def test_returns_16_elements(self):
        self.assertEqual(len(mat4_identity()), 16)

    def test_diagonal_ones(self):
        m = mat4_identity()
        for i in range(4):
            self.assertAlmostEqual(m[i * 4 + i], 1.0)

    def test_off_diagonal_zeros(self):
        m = mat4_identity()
        for r in range(4):
            for c in range(4):
                if r != c:
                    self.assertAlmostEqual(m[r * 4 + c], 0.0)

    def test_transform_identity_preserves_vector(self):
        m = mat4_identity()
        v: Vec4 = (3.0, 1.0, -2.0, 1.0)
        result = mat4_transform(m, v)
        for a, b in zip(result, v):
            self.assertAlmostEqual(a, b, places=9)


class TestMat4Mul(unittest.TestCase):

    def test_identity_times_identity_is_identity(self):
        m = mat4_mul(mat4_identity(), mat4_identity())
        ref = mat4_identity()
        for a, b in zip(m, ref):
            self.assertAlmostEqual(a, b, places=9)

    def test_mul_not_commutative(self):
        tx = mat4_translate(1, 0, 0)
        ry = mat4_rotate_y(math.radians(45))
        ab = mat4_mul(tx, ry)
        ba = mat4_mul(ry, tx)
        self.assertFalse(all(abs(a - b) < EPS for a, b in zip(ab, ba)))

    def test_associativity(self):
        a = mat4_translate(1, 2, 3)
        b = mat4_scale(2, 2, 2)
        c = mat4_rotate_x(math.radians(30))
        abc1 = mat4_mul(mat4_mul(a, b), c)
        abc2 = mat4_mul(a, mat4_mul(b, c))
        for x, y in zip(abc1, abc2):
            self.assertAlmostEqual(x, y, places=9)

    def test_returns_16_elements(self):
        m = mat4_mul(mat4_identity(), mat4_identity())
        self.assertEqual(len(m), 16)


class TestMat4Transform(unittest.TestCase):

    def test_translate_moves_point(self):
        m = mat4_translate(3.0, -1.0, 5.0)
        v: Vec4 = (0.0, 0.0, 0.0, 1.0)
        r = mat4_transform(m, v)
        self.assertAlmostEqual(r[0], 3.0)
        self.assertAlmostEqual(r[1], -1.0)
        self.assertAlmostEqual(r[2], 5.0)
        self.assertAlmostEqual(r[3], 1.0)

    def test_scale_multiplies_coords(self):
        m = mat4_scale(2.0, 3.0, 4.0)
        v: Vec4 = (1.0, 1.0, 1.0, 1.0)
        r = mat4_transform(m, v)
        self.assertAlmostEqual(r[0], 2.0)
        self.assertAlmostEqual(r[1], 3.0)
        self.assertAlmostEqual(r[2], 4.0)

    def test_rotate_x_90(self):
        m = mat4_rotate_x(math.pi / 2)
        v: Vec4 = (0.0, 1.0, 0.0, 1.0)
        r = mat4_transform(m, v)
        # (0,1,0) rotated 90° around X → (0,0,1)
        self.assertAlmostEqual(r[0], 0.0, places=6)
        self.assertAlmostEqual(r[1], 0.0, places=6)
        self.assertAlmostEqual(r[2], 1.0, places=6)

    def test_rotate_y_90(self):
        m = mat4_rotate_y(math.pi / 2)
        v: Vec4 = (1.0, 0.0, 0.0, 1.0)
        r = mat4_transform(m, v)
        # (1,0,0) rotated 90° around Y → (0,0,-1)
        self.assertAlmostEqual(r[0], 0.0, places=6)
        self.assertAlmostEqual(r[1], 0.0, places=6)
        self.assertAlmostEqual(r[2], -1.0, places=6)

    def test_rotate_z_90(self):
        m = mat4_rotate_z(math.pi / 2)
        v: Vec4 = (1.0, 0.0, 0.0, 1.0)
        r = mat4_transform(m, v)
        # (1,0,0) rotated 90° around Z → (0,1,0)
        self.assertAlmostEqual(r[0], 0.0, places=6)
        self.assertAlmostEqual(r[1], 1.0, places=6)
        self.assertAlmostEqual(r[2], 0.0, places=6)

    def test_returns_tuple_of_4(self):
        r = mat4_transform(mat4_identity(), (1.0, 2.0, 3.0, 1.0))
        self.assertEqual(len(r), 4)


class TestMat4Constructors(unittest.TestCase):

    def test_translate_returns_16(self):
        self.assertEqual(len(mat4_translate(1, 2, 3)), 16)

    def test_scale_returns_16(self):
        self.assertEqual(len(mat4_scale(1, 1, 1)), 16)

    def test_rotate_x_returns_16(self):
        self.assertEqual(len(mat4_rotate_x(0.5)), 16)

    def test_rotate_y_returns_16(self):
        self.assertEqual(len(mat4_rotate_y(0.5)), 16)

    def test_rotate_z_returns_16(self):
        self.assertEqual(len(mat4_rotate_z(0.5)), 16)

    def test_scale_identity_when_ones(self):
        m = mat4_scale(1, 1, 1)
        ref = mat4_identity()
        for a, b in zip(m, ref):
            self.assertAlmostEqual(a, b)

    def test_translate_zero_is_identity(self):
        m = mat4_translate(0, 0, 0)
        ref = mat4_identity()
        for a, b in zip(m, ref):
            self.assertAlmostEqual(a, b)


class TestMat4Transpose(unittest.TestCase):

    def test_transpose_identity_is_identity(self):
        m = mat4_transpose(mat4_identity())
        ref = mat4_identity()
        for a, b in zip(m, ref):
            self.assertAlmostEqual(a, b)

    def test_double_transpose_is_original(self):
        m = mat4_rotate_y(1.23)
        m2 = mat4_transpose(mat4_transpose(m))
        for a, b in zip(m, m2):
            self.assertAlmostEqual(a, b, places=9)

    def test_transpose_swaps_row_col(self):
        m = mat4_translate(1, 2, 3)
        t = mat4_transpose(m)
        # translation was in column 3 (indices 3,7,11); after transpose → row 3
        self.assertAlmostEqual(t[12], 1.0)
        self.assertAlmostEqual(t[13], 2.0)
        self.assertAlmostEqual(t[14], 3.0)


# ═══════════════════════════════════════════════════════════════════════════════
#  3. ISOMETRIC PROJECTION
# ═══════════════════════════════════════════════════════════════════════════════

class TestProjectIso(unittest.TestCase):

    def test_origin_maps_to_origin(self):
        px, py = project_iso((0.0, 0.0, 0.0))
        self.assertAlmostEqual(px, 0.0, places=3)
        self.assertAlmostEqual(py, 0.0, places=3)

    def test_returns_tuple_of_two(self):
        result = project_iso((1.0, 0.0, 0.0))
        self.assertEqual(len(result), 2)

    def test_scale_one_vs_two(self):
        px1, py1 = project_iso((1.0, 0.0, 0.0), scale=1.0)
        px2, py2 = project_iso((1.0, 0.0, 0.0), scale=2.0)
        self.assertAlmostEqual(px2, px1 * 2, places=3)
        self.assertAlmostEqual(py2, py1 * 2, places=3)

    def test_positive_y_maps_upward_in_svg(self):
        # SVG Y is flipped: positive world Y should give negative SVG py
        _, py = project_iso((0.0, 1.0, 0.0))
        self.assertLess(py, 0.0)

    def test_positive_x_maps_rightward(self):
        px, _ = project_iso((1.0, 0.0, 0.0))
        self.assertGreater(px, 0.0)

    def test_symmetry_x(self):
        px1, py1 = project_iso(( 3.0, 0.0, 0.0))
        px2, py2 = project_iso((-3.0, 0.0, 0.0))
        self.assertAlmostEqual(px1, -px2, places=3)

    def test_positive_z_along_expected_direction(self):
        # Z axis in isometric should have some projection
        px, py = project_iso((0.0, 0.0, 5.0))
        # Not both zero
        self.assertGreater(abs(px) + abs(py), 0.1)

    def test_iso_mat_is_16_elements(self):
        self.assertEqual(len(_ISO_MAT), 16)


class TestProjectPoints(unittest.TestCase):

    def test_empty_list(self):
        self.assertEqual(project_points([]), [])

    def test_single_point(self):
        result = project_points([(1.0, 0.0, 0.0)])
        self.assertEqual(len(result), 1)

    def test_multiple_points(self):
        pts = [(float(i), 0.0, float(i)) for i in range(5)]
        result = project_points(pts)
        self.assertEqual(len(result), 5)

    def test_all_results_are_pairs(self):
        pts = [(1.0, 2.0, 3.0), (-1.0, 0.0, 5.0)]
        for r in project_points(pts):
            self.assertEqual(len(r), 2)


# ═══════════════════════════════════════════════════════════════════════════════
#  4. BOUNDING BOX 3D
# ═══════════════════════════════════════════════════════════════════════════════

class TestBoundingBox3D(unittest.TestCase):

    def setUp(self):
        self.box = BoundingBox3D(cx=0.0, cy=1.0, cz=0.0, w=2.0, h=2.0, d=2.0, label="TEST")

    def test_corners_returns_8(self):
        self.assertEqual(len(self.box.corners()), 8)

    def test_corners_bottom_y(self):
        corners = self.box.corners()
        for c in corners[:4]:
            self.assertAlmostEqual(c[1], 0.0, places=6)

    def test_corners_top_y(self):
        corners = self.box.corners()
        for c in corners[4:]:
            self.assertAlmostEqual(c[1], 2.0, places=6)

    def test_edges_count(self):
        self.assertEqual(len(BOX_EDGES), 12)

    def test_edges_valid_indices(self):
        for i, j in BOX_EDGES:
            self.assertIn(i, range(8))
            self.assertIn(j, range(8))

    def test_volume(self):
        self.assertAlmostEqual(self.box.volume(), 8.0)

    def test_volume_cuboid(self):
        b = BoundingBox3D(0, 0, 0, w=3.0, h=4.0, d=5.0)
        self.assertAlmostEqual(b.volume(), 60.0)

    def test_surface_area(self):
        # Cube 2×2×2: 2*(4+4+4) = 24
        self.assertAlmostEqual(self.box.surface_area(), 24.0)

    def test_contains_centre(self):
        self.assertTrue(self.box.contains((0.0, 1.0, 0.0)))

    def test_contains_outside(self):
        self.assertFalse(self.box.contains((5.0, 1.0, 0.0)))

    def test_contains_boundary_excluded(self):
        # On exact boundary: strictly inside → False
        self.assertFalse(self.box.contains((1.0, 1.0, 0.0)))

    def test_demo_boxes_count(self):
        self.assertEqual(len(DEMO_BOXES), 3)

    def test_ego_box_label(self):
        self.assertEqual(EGO_BOX.label, "EGO")

    def test_default_label(self):
        b = BoundingBox3D(0, 0, 0, 1, 1, 1)
        self.assertEqual(b.label, "OBJ")

    def test_corners_x_spread(self):
        corners = self.box.corners()
        xs = [c[0] for c in corners]
        self.assertAlmostEqual(min(xs), -1.0, places=6)
        self.assertAlmostEqual(max(xs),  1.0, places=6)

    def test_corners_z_spread(self):
        corners = self.box.corners()
        zs = [c[2] for c in corners]
        self.assertAlmostEqual(min(zs), -1.0, places=6)
        self.assertAlmostEqual(max(zs),  1.0, places=6)


# ═══════════════════════════════════════════════════════════════════════════════
#  5. GROUND GRID
# ═══════════════════════════════════════════════════════════════════════════════

class TestMakeGroundGrid(unittest.TestCase):

    def test_returns_list(self):
        self.assertIsInstance(make_ground_grid(), list)

    def test_at_least_one_line(self):
        self.assertGreater(len(make_ground_grid(extent=5, step=5)), 0)

    def test_each_element_two_points(self):
        for seg in make_ground_grid(extent=10, step=5):
            self.assertEqual(len(seg), 2)
            self.assertEqual(len(seg[0]), 3)
            self.assertEqual(len(seg[1]), 3)

    def test_y_plane_constant(self):
        y_val = 3.5
        for seg in make_ground_grid(extent=10, step=5, y=y_val):
            self.assertAlmostEqual(seg[0][1], y_val)
            self.assertAlmostEqual(seg[1][1], y_val)

    def test_more_lines_with_smaller_step(self):
        n1 = len(make_ground_grid(extent=10, step=5))
        n2 = len(make_ground_grid(extent=10, step=2))
        self.assertGreater(n2, n1)

    def test_grid_symmetry(self):
        lines = make_ground_grid(extent=10, step=5)
        x_starts = [seg[0][0] for seg in lines]
        self.assertIn(-10.0, x_starts)


# ═══════════════════════════════════════════════════════════════════════════════
#  6. LIDAR POINT CLOUD
# ═══════════════════════════════════════════════════════════════════════════════

class TestGenerateLidarPointcloud(unittest.TestCase):

    def test_returns_correct_count(self):
        pc = generate_lidar_pointcloud(n_points=50)
        self.assertEqual(len(pc), 50)

    def test_each_point_is_3d(self):
        for p in generate_lidar_pointcloud(n_points=10):
            self.assertEqual(len(p), 3)

    def test_deterministic_with_seed(self):
        a = generate_lidar_pointcloud(n_points=20, seed=42)
        b = generate_lidar_pointcloud(n_points=20, seed=42)
        self.assertEqual(a, b)

    def test_different_seeds_different_points(self):
        a = generate_lidar_pointcloud(n_points=20, seed=1)
        b = generate_lidar_pointcloud(n_points=20, seed=2)
        self.assertNotEqual(a, b)

    def test_z_positive_forward_arc(self):
        # Most points should be in forward half-space (z > 0)
        pc = generate_lidar_pointcloud(n_points=100)
        pos_z = sum(1 for p in pc if p[2] > 0)
        self.assertGreater(pos_z, 50)

    def test_max_range_respected(self):
        r_max = 15.0
        pc = generate_lidar_pointcloud(n_points=50, max_range=r_max)
        for p in pc:
            dist = math.sqrt(p[0]**2 + p[1]**2 + p[2]**2)
            self.assertLessEqual(dist, r_max + 1.0 + 1e-6)   # +1 for offset

    def test_default_params_work(self):
        pc = generate_lidar_pointcloud()
        self.assertEqual(len(pc), 80)


class TestAabbFromPoints(unittest.TestCase):

    def test_single_point(self):
        aabb = aabb_from_points([(1.0, 2.0, 3.0)])
        self.assertAlmostEqual(aabb.cx, 1.0)
        self.assertAlmostEqual(aabb.cy, 2.0)
        self.assertAlmostEqual(aabb.cz, 3.0)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            aabb_from_points([])

    def test_two_points_center(self):
        aabb = aabb_from_points([(0.0, 0.0, 0.0), (2.0, 4.0, 6.0)])
        self.assertAlmostEqual(aabb.cx, 1.0)
        self.assertAlmostEqual(aabb.cy, 2.0)
        self.assertAlmostEqual(aabb.cz, 3.0)

    def test_two_points_size(self):
        aabb = aabb_from_points([(0.0, 0.0, 0.0), (4.0, 6.0, 8.0)])
        self.assertAlmostEqual(aabb.w, 4.0)
        self.assertAlmostEqual(aabb.h, 6.0)
        self.assertAlmostEqual(aabb.d, 8.0)

    def test_label_is_cloud_aabb(self):
        aabb = aabb_from_points([(0.0, 0.0, 0.0)])
        self.assertEqual(aabb.label, "CLOUD_AABB")

    def test_volume_positive(self):
        pc = generate_lidar_pointcloud(n_points=50)
        aabb = aabb_from_points(pc)
        self.assertGreater(aabb.volume(), 0.0)

    def test_all_points_within_aabb(self):
        pts = [(1.0, 0.0, 0.0), (-1.0, 0.0, 0.0),
               (0.0, 2.0, 0.0), (0.0, -2.0, 0.0),
               (0.0, 0.0, 3.0), (0.0, 0.0, -3.0)]
        aabb = aabb_from_points(pts)
        # All points should be within or on boundary
        for p in pts:
            self.assertLessEqual(abs(p[0] - aabb.cx), aabb.w / 2 + EPS)
            self.assertLessEqual(abs(p[1] - aabb.cy), aabb.h / 2 + EPS)
            self.assertLessEqual(abs(p[2] - aabb.cz), aabb.d / 2 + EPS)


# ═══════════════════════════════════════════════════════════════════════════════
#  7. ISO SVG RENDERER
# ═══════════════════════════════════════════════════════════════════════════════

class TestIsoSVGRenderer(unittest.TestCase):

    def setUp(self):
        self.renderer = IsoSVGRenderer()

    def test_render_returns_string(self):
        self.assertIsInstance(self.renderer.render(), str)

    def test_render_valid_svg(self):
        svg = self.renderer.render()
        self.assertTrue(svg.strip().startswith("<?xml"))
        self.assertIn("<svg", svg)
        self.assertIn("</svg>", svg)

    def test_render_contains_dimensions(self):
        svg = self.renderer.render()
        self.assertIn(f'width="{IsoSVGRenderer.W}"', svg)
        self.assertIn(f'height="{IsoSVGRenderer.H}"', svg)

    def test_render_contains_phantom_grid(self):
        svg = self.renderer.render()
        self.assertIn("PHANTOM GRID", svg)

    def test_render_contains_ego_label(self):
        svg = self.renderer.render()
        self.assertIn("EGO", svg)

    def test_render_contains_veh_labels(self):
        svg = self.renderer.render()
        self.assertIn("VEH-A", svg)
        self.assertIn("VEH-B", svg)

    def test_render_contains_polyline_or_line(self):
        svg = self.renderer.render()
        self.assertIn("<line", svg)

    def test_render_contains_pointcloud_circles(self):
        svg = self.renderer.render()
        self.assertIn("<circle", svg)

    def test_render_contains_axis_labels(self):
        svg = self.renderer.render()
        # Axis triad labels
        self.assertIn(">X<", svg)
        self.assertIn(">Y<", svg)
        self.assertIn(">Z<", svg)

    def test_render_contains_ground_grid(self):
        svg = self.renderer.render()
        self.assertIn("stroke-dasharray", svg)

    def test_save_creates_file(self):
        path = "test_iso_render.svg"
        try:
            self.renderer.save(path)
            self.assertTrue(os.path.exists(path))
            with open(path, encoding="utf-8") as fh:
                self.assertIn("<svg", fh.read())
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_custom_boxes(self):
        boxes = [BoundingBox3D(cx=0, cy=1, cz=10, w=2, h=2, d=4, label="CUSTOM")]
        r = IsoSVGRenderer(boxes=boxes)
        self.assertIn("CUSTOM", r.render())

    def test_custom_pointcloud(self):
        pc = [(1.0, 0.0, 5.0), (2.0, 0.0, 6.0)]
        r = IsoSVGRenderer(pointcloud=pc)
        svg = r.render()
        self.assertIn("<circle", svg)

    def test_empty_pointcloud(self):
        r = IsoSVGRenderer(pointcloud=[])
        svg = r.render()
        # Should render without crash
        self.assertIn("<svg", svg)

    def test_w2s_origin(self):
        sx, sy = self.renderer._w2s((0.0, 0.0, 0.0))
        ox, oy = IsoSVGRenderer.ORIGIN
        self.assertAlmostEqual(sx, ox, places=1)
        self.assertAlmostEqual(sy, oy, places=1)

    def test_w2s_offset_applied(self):
        sx1, sy1 = self.renderer._w2s((1.0, 0.0, 0.0))
        sx2, sy2 = self.renderer._w2s((-1.0, 0.0, 0.0))
        ox = IsoSVGRenderer.ORIGIN[0]
        # Both offset from origin
        self.assertNotAlmostEqual(sx1, ox, places=1)
        self.assertNotAlmostEqual(sx2, ox, places=1)


# ═══════════════════════════════════════════════════════════════════════════════
#  8. CLI — ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════════════════════

class TestCLIParser(unittest.TestCase):

    def test_render_parsed(self):
        args = build_parser().parse_args(["render"])
        self.assertEqual(args.command, "render")

    def test_render_default_out(self):
        args = build_parser().parse_args(["render"])
        self.assertEqual(args.out, "pointcloud_isometric_3d.svg")

    def test_render_custom_out(self):
        args = build_parser().parse_args(["render", "--out", "my.svg"])
        self.assertEqual(args.out, "my.svg")

    def test_render_default_points(self):
        args = build_parser().parse_args(["render"])
        self.assertEqual(args.points, "80")

    def test_project_parsed(self):
        args = build_parser().parse_args(["project", "--x", "1", "--y", "2", "--z", "3"])
        self.assertEqual(args.x, "1")
        self.assertEqual(args.y, "2")
        self.assertEqual(args.z, "3")

    def test_project_defaults(self):
        args = build_parser().parse_args(["project"])
        self.assertEqual(args.x, "5.0")
        self.assertEqual(args.z, "10.0")

    def test_pointcloud_parsed(self):
        args = build_parser().parse_args(["pointcloud", "--points", "50"])
        self.assertEqual(args.points, "50")

    def test_info_parsed(self):
        args = build_parser().parse_args(["info"])
        self.assertEqual(args.command, "info")

    def test_missing_subcommand_raises(self):
        with self.assertRaises(SystemExit):
            build_parser().parse_args([])

    def test_render_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["render"]).func, cmd_render)

    def test_project_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["project"]).func, cmd_project)

    def test_pointcloud_func_assigned(self):
        self.assertEqual(build_parser().parse_args(["pointcloud"]).func, cmd_pointcloud)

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

    def test_info_mentions_matrix(self):
        out = _run(["info"])
        self.assertIn("matrix", out.lower())

    def test_project_outputs_json(self):
        out = _run(["project", "--x", "3", "--y", "1", "--z", "8"])
        start = out.find("{")
        self.assertGreater(start, -1)
        data = json.loads(out[start:])
        self.assertIn("projected_2d_px", data)

    def test_project_default_coords(self):
        out = _run(["project"])
        self.assertIn("projected_2d_px", out)

    def test_pointcloud_outputs_aabb(self):
        out = _run(["pointcloud", "--points", "30"])
        self.assertIn("aabb", out)

    def test_pointcloud_outputs_depth_range(self):
        out = _run(["pointcloud"])
        self.assertIn("depth_range_m", out)

    def test_render_creates_svg(self):
        path = "test_cli_render.svg"
        try:
            _run(["render", "--out", path, "--points", "20"])
            self.assertTrue(os.path.exists(path))
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_render_prints_filename(self):
        path = "test_cli_render2.svg"
        try:
            out = _run(["render", "--out", path])
            self.assertIn(path, out)
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_render_banner_present(self):
        path = "test_cli_render3.svg"
        try:
            out = _run(["render", "--out", path])
            self.assertIn("PHANTOM GRID", out)
        finally:
            if os.path.exists(path):
                os.remove(path)

    def test_main_none_uses_sysargv(self):
        with patch("sys.argv", ["pg-vision", "info"]):
            buf = io.StringIO()
            with patch("sys.stdout", buf):
                main(None)
            self.assertIn("PHANTOM GRID", buf.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
