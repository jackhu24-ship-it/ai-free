#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: 3D NEURAL TWIN VISUALIZER v1.0.0-PROD
Commanded by Jack Hu  ✕  Offline Zero-Dependency Architecture
4×4 Affine Matrix Engine  |  LiDAR Point-Cloud Topology  |  Pure-Vector SVG ISO 3D
"""

import sys
import math
import hashlib
import argparse
import json
import datetime
from typing import NamedTuple

# ── UTF-8 for Windows terminal (no-op under pytest) ──────────────────────────
def _patch_windows_utf8() -> None:
    if "pytest" in sys.modules:
        return
    import io as _io
    try:
        buf = getattr(sys.stdout, "buffer", None)
        if buf is not None:
            sys.stdout = _io.TextIOWrapper(buf, encoding="utf-8", errors="replace")
        ebuf = getattr(sys.stderr, "buffer", None)
        if ebuf is not None:
            sys.stderr = _io.TextIOWrapper(ebuf, encoding="utf-8", errors="replace")
    except Exception:
        pass


# ═══════════════════════════════════════════════════════════════════════════════
#  ASCII BRAND BANNER
# ═══════════════════════════════════════════════════════════════════════════════

BANNER = r"""================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
      PHANTOM GRID™ :: 3D NEURAL TWIN VISUALIZER v1.0.0-PROD
          Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture
================================================================================"""


def print_banner() -> None:
    print(BANNER)


# ── Sovereign Authority Seal ──────────────────────────────────────────────────
VERSION = "1.0.0-PROD"
TOOL_NAME = "3D NEURAL TWIN VISUALIZER"
COMMANDER = "Jack Hu"
VAULT_PATH = r"G:\PHANTOM_GRID\SOVEREIGN_VAULT\phantom_grid_vision"
REPO_FINGERPRINT = hashlib.sha256(
    b"PHANTOM_GRID_VISION_v1.0.0-PROD_JACK_HU_COMMANDER"
).hexdigest()

_commander_seal = {
    "seal_id": "SEAL-JACK-HU-PG-VISION-20261002",
    "commander": "Jack Hu",
    "rank": "Supreme Commander of PHANTOM GRID",
    "tool": "phantom_grid_vision (pg-vision)",
    "version": VERSION,
    "tool_name": TOOL_NAME,
    "sealed_at": "2026-10-02T20:05:00+08:00",
    "status": "SOVEREIGN_AUTHORITY_SEALED",
    "authority": "SUPREME_COMMANDER_DIRECT_DECREE",
    "fingerprint": REPO_FINGERPRINT,
    "gold_vault": VAULT_PATH,
    "modules": [
        "AFFINE_MATRIX_4X4_ISOMETRIC_ENGINE",
        "LIDAR_POINT_CLOUD_AABB_TOPOLOGY_SYNTHESIZER",
        "PURE_VECTOR_SVG_3D_ISOMETRIC_RENDERER",
    ],
}


# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 1 — 4×4 AFFINE MATRIX ENGINE + ISOMETRIC PROJECTION
# ═══════════════════════════════════════════════════════════════════════════════

# A matrix is stored as a flat list of 16 floats, row-major:
#   [ m00 m01 m02 m03 ]
#   [ m10 m11 m12 m13 ]
#   [ m20 m21 m22 m23 ]
#   [ m30 m31 m32 m33 ]
Matrix4 = list[float]  # len == 16
Vec3 = tuple[float, float, float]
Vec4 = tuple[float, float, float, float]
Vec2 = tuple[float, float]


def mat4_identity() -> Matrix4:
    """Return the 4×4 identity matrix."""
    return [
        1.0, 0.0, 0.0, 0.0,
        0.0, 1.0, 0.0, 0.0,
        0.0, 0.0, 1.0, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_mul(a: Matrix4, b: Matrix4) -> Matrix4:
    """Multiply two 4×4 matrices: C = A × B."""
    c = [0.0] * 16
    for row in range(4):
        for col in range(4):
            s = 0.0
            for k in range(4):
                s += a[row * 4 + k] * b[k * 4 + col]
            c[row * 4 + col] = s
    return c


def mat4_transform(m: Matrix4, v: Vec4) -> Vec4:
    """Apply 4×4 matrix to a homogeneous Vec4."""
    x = m[0] * v[0] + m[1] * v[1] + m[2]  * v[2] + m[3]  * v[3]
    y = m[4] * v[0] + m[5] * v[1] + m[6]  * v[2] + m[7]  * v[3]
    z = m[8] * v[0] + m[9] * v[1] + m[10] * v[2] + m[11] * v[3]
    w = m[12]* v[0] + m[13]* v[1] + m[14] * v[2] + m[15] * v[3]
    return (x, y, z, w)


def mat4_translate(tx: float, ty: float, tz: float) -> Matrix4:
    """Translation matrix."""
    return [
        1.0, 0.0, 0.0, tx,
        0.0, 1.0, 0.0, ty,
        0.0, 0.0, 1.0, tz,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_scale(sx: float, sy: float, sz: float) -> Matrix4:
    """Uniform/non-uniform scale matrix."""
    return [
        sx,  0.0, 0.0, 0.0,
        0.0, sy,  0.0, 0.0,
        0.0, 0.0, sz,  0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_rotate_x(angle_rad: float) -> Matrix4:
    """Rotation around the X axis."""
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return [
        1.0, 0.0, 0.0, 0.0,
        0.0,  c,  -s,  0.0,
        0.0,  s,   c,  0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_rotate_y(angle_rad: float) -> Matrix4:
    """Rotation around the Y axis."""
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return [
         c,  0.0,  s,  0.0,
        0.0, 1.0, 0.0, 0.0,
        -s,  0.0,  c,  0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_rotate_z(angle_rad: float) -> Matrix4:
    """Rotation around the Z axis."""
    c, s = math.cos(angle_rad), math.sin(angle_rad)
    return [
         c,  -s,  0.0, 0.0,
         s,   c,  0.0, 0.0,
        0.0, 0.0, 1.0, 0.0,
        0.0, 0.0, 0.0, 1.0,
    ]


def mat4_transpose(m: Matrix4) -> Matrix4:
    """Transpose a 4×4 matrix."""
    return [
        m[0],  m[4],  m[8],  m[12],
        m[1],  m[5],  m[9],  m[13],
        m[2],  m[6],  m[10], m[14],
        m[3],  m[7],  m[11], m[15],
    ]


# ── Isometric (dimetric) projection ──────────────────────────────────────────
#
# Standard ISO angles: rotate 45° around Y, then ~35.26° (arctan(1/√2)) around X.
# This gives the classic equal-length 3 axes view.
#
_ISO_ALPHA = math.radians(45.0)           # azimuth
_ISO_BETA  = math.atan(1.0 / math.sqrt(2))  # elevation ≈ 35.264°

_ISO_MAT: Matrix4 = mat4_mul(
    mat4_rotate_x(_ISO_BETA),
    mat4_rotate_y(_ISO_ALPHA),
)


def project_iso(pt: Vec3, scale: float = 1.0) -> Vec2:
    """
    Project a 3D world point onto a 2D isometric canvas.

    World axes convention (right-hand):
      +X → right
      +Y → up
      +Z → toward viewer (into screen)

    Returns (px, py) in SVG coordinate space (Y flipped).
    """
    v4: Vec4 = (pt[0], pt[1], pt[2], 1.0)
    tx, ty, tz, _ = mat4_transform(_ISO_MAT, v4)
    px = tx * scale
    py = -ty * scale      # flip Y for SVG (origin top-left)
    return (round(px, 3), round(py, 3))


def project_points(points: list[Vec3], scale: float = 1.0) -> list[Vec2]:
    """Batch-project a list of 3D points."""
    return [project_iso(p, scale) for p in points]


# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 2 — LIDAR POINT-CLOUD & 3D BOUNDING BOX TOPOLOGY GENERATOR
# ═══════════════════════════════════════════════════════════════════════════════

class BoundingBox3D(NamedTuple):
    """Axis-aligned 3D bounding box."""
    cx: float    # center x
    cy: float    # center y
    cz: float    # center z
    w:  float    # full width  (x extent)
    h:  float    # full height (y extent)
    d:  float    # full depth  (z extent)
    label: str = "OBJ"

    def corners(self) -> list[Vec3]:
        """
        Return the 8 corners of the box in a consistent order:
          0–3 = bottom face (y = cy - h/2)
          4–7 = top face    (y = cy + h/2)
        """
        hw, hh, hd = self.w / 2, self.h / 2, self.d / 2
        cx, cy, cz = self.cx, self.cy, self.cz
        bottom = [
            (cx - hw, cy - hh, cz - hd),   # 0
            (cx + hw, cy - hh, cz - hd),   # 1
            (cx + hw, cy - hh, cz + hd),   # 2
            (cx - hw, cy - hh, cz + hd),   # 3
        ]
        top = [
            (cx - hw, cy + hh, cz - hd),   # 4
            (cx + hw, cy + hh, cz - hd),   # 5
            (cx + hw, cy + hh, cz + hd),   # 6
            (cx - hw, cy + hh, cz + hd),   # 7
        ]
        return bottom + top  # type: ignore[return-value]

    def volume(self) -> float:
        return self.w * self.h * self.d

    def surface_area(self) -> float:
        return 2 * (self.w * self.h + self.h * self.d + self.d * self.w)

    def contains(self, pt: Vec3) -> bool:
        """True iff pt is strictly inside the box."""
        hw, hh, hd = self.w / 2, self.h / 2, self.d / 2
        return (
            abs(pt[0] - self.cx) < hw
            and abs(pt[1] - self.cy) < hh
            and abs(pt[2] - self.cz) < hd
        )


# Wireframe edge pairs (corner indices) for BoundingBox3D
#   corners 0–3 = bottom face, 4–7 = top face (see BoundingBox3D.corners())
BOX_EDGES: list[tuple[int, int]] = [
    # bottom face
    (0, 1), (1, 2), (2, 3), (3, 0),
    # top face
    (4, 5), (5, 6), (6, 7), (7, 4),
    # vertical pillars
    (0, 4), (1, 5), (2, 6), (3, 7),
]


def make_ground_grid(
    extent: float = 20.0,
    step: float = 5.0,
    y: float = 0.0,
) -> list[tuple[Vec3, Vec3]]:
    """
    Generate a ground-plane grid as a list of (start, end) 3D line segments.

    extent : half-size of the square grid (metres)
    step   : grid spacing (metres)
    y      : ground plane Y coordinate
    """
    lines: list[tuple[Vec3, Vec3]] = []
    coord = -extent
    while coord <= extent + 1e-9:
        # Lines parallel to Z axis
        lines.append(((coord, y, -extent), (coord, y,  extent)))
        # Lines parallel to X axis
        lines.append(((-extent, y, coord), ( extent, y, coord)))
        coord += step
    return lines


def generate_lidar_pointcloud(
    n_points: int = 80,
    max_range: float = 30.0,
    seed: int = 7,
) -> list[Vec3]:
    """
    Generate a deterministic synthetic LiDAR point cloud.

    Points are distributed in a forward-facing 180° sweep at ground level
    plus a sparse elevation component, simulating a rotating 3D LiDAR.
    Uses a simple LCG for zero-dependency determinism.
    """
    points: list[Vec3] = []
    # Minimal LCG parameters (Numerical Recipes)
    lcg_a, lcg_c, lcg_m = 1664525, 1013904223, 2**32
    state = seed

    def _rand() -> float:
        nonlocal state
        state = (lcg_a * state + lcg_c) % lcg_m
        return state / lcg_m

    for _ in range(n_points):
        azimuth   = math.pi * (_rand() - 0.5)      # −90° … +90°  (forward arc)
        elevation = math.radians(_rand() * 15.0)    # 0 … 15° upward
        r = _rand() * max_range + 1.0
        x = r * math.cos(elevation) * math.sin(azimuth)
        y = r * math.sin(elevation)
        z = r * math.cos(elevation) * math.cos(azimuth)
        points.append((round(x, 3), round(y, 3), round(z, 3)))

    return points


def aabb_from_points(points: list[Vec3]) -> BoundingBox3D:
    """Compute the axis-aligned bounding box of a set of 3D points."""
    if not points:
        raise ValueError("Need at least one point")
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    zs = [p[2] for p in points]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    cx = (min_x + max_x) / 2
    cy = (min_y + max_y) / 2
    cz = (min_z + max_z) / 2
    w  = max(max_x - min_x, 1e-6)
    h  = max(max_y - min_y, 1e-6)
    d  = max(max_z - min_z, 1e-6)
    return BoundingBox3D(cx=cx, cy=cy, cz=cz, w=w, h=h, d=d, label="CLOUD_AABB")


# Demo scene bounding boxes (static vehicle targets in front of ego)
DEMO_BOXES: list[BoundingBox3D] = [
    BoundingBox3D(cx=  3.0, cy=0.9, cz=15.0, w=2.0, h=1.8, d=4.5, label="VEH-A"),
    BoundingBox3D(cx= -4.0, cy=0.9, cz=22.0, w=2.2, h=1.7, d=4.8, label="VEH-B"),
    BoundingBox3D(cx=  0.5, cy=0.6, cz=35.0, w=1.8, h=1.2, d=3.0, label="MOTO"),
]

# Ego vehicle bounding box (centred at origin)
EGO_BOX = BoundingBox3D(cx=0.0, cy=0.75, cz=0.0, w=2.0, h=1.5, d=4.5, label="EGO")


# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 3 — PURE-VECTOR 3D ISOMETRIC SVG SYNTHESISER
# ═══════════════════════════════════════════════════════════════════════════════

class IsoSVGRenderer:
    """
    Pure-vector 3D isometric SVG renderer.

    Canvas: 900 × 700 px.
    Scene origin maps to canvas centre (cx, cy).

    Rendered layers (back to front):
      1. Dark space background + grid pattern
      2. Ground radar reflection grid (dashed lines)
      3. LiDAR point cloud (colour-coded by depth)
      4. Target 3D bounding boxes (wireframe + label)
      5. Ego vehicle 3D wireframe
      6. HUD metadata bar
    """

    W, H   = 900, 700
    ORIGIN = (450.0, 420.0)   # canvas centre (SVG px)
    SCALE  = 18.0             # world metres → SVG pixels

    def __init__(
        self,
        boxes: list[BoundingBox3D] | None = None,
        pointcloud: list[Vec3] | None = None,
        grid_extent: float = 25.0,
    ):
        self.boxes = boxes if boxes is not None else DEMO_BOXES
        self.pointcloud = pointcloud if pointcloud is not None else generate_lidar_pointcloud()
        self.grid_lines = make_ground_grid(extent=grid_extent)

    # ── coordinate conversion ─────────────────────────────────────────────────

    def _w2s(self, pt: Vec3) -> tuple[float, float]:
        """World 3D → SVG 2D (with canvas offset)."""
        px, py = project_iso(pt, scale=self.SCALE)
        return (round(self.ORIGIN[0] + px, 2),
                round(self.ORIGIN[1] + py, 2))

    # ── SVG layers ────────────────────────────────────────────────────────────

    def _background(self) -> str:
        return (
            f'<rect width="{self.W}" height="{self.H}" fill="#0a0a1a"/>\n'
            f'  <pattern id="dots" width="25" height="25" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="0.6" fill="#1a2040" opacity="0.6"/></pattern>\n'
            f'  <rect width="{self.W}" height="{self.H}" fill="url(#dots)"/>'
        )

    def _ground_grid(self) -> str:
        parts = []
        for start, end in self.grid_lines:
            sx, sy = self._w2s(start)
            ex, ey = self._w2s(end)
            parts.append(
                f'<line x1="{sx}" y1="{sy}" x2="{ex}" y2="{ey}" '
                f'stroke="#1e3a5f" stroke-width="0.8" stroke-dasharray="3,4" opacity="0.55"/>'
            )
        return "\n  ".join(parts)

    def _pointcloud_layer(self) -> str:
        parts = []
        if not self.pointcloud:
            return ""
        # Depth range for colour coding
        depths = [p[2] for p in self.pointcloud]
        d_min, d_max = min(depths), max(depths) if depths else (0.0, 1.0)
        d_range = max(d_max - d_min, 1e-6)

        for pt in self.pointcloud:
            sx, sy = self._w2s(pt)
            # Colour: near=cyan (#00d4ff), far=deep blue (#003366)
            t = (pt[2] - d_min) / d_range          # 0 (near) → 1 (far)
            r_val = int(0   * (1 - t) + 0   * t)
            g_val = int(212 * (1 - t) + 51  * t)
            b_val = int(255 * (1 - t) + 102 * t)
            colour = f"#{r_val:02x}{g_val:02x}{b_val:02x}"
            parts.append(
                f'<circle cx="{sx}" cy="{sy}" r="2" fill="{colour}" opacity="0.75"/>'
            )
        return "\n  ".join(parts)

    def _box_wireframe(self, box: BoundingBox3D, colour: str, label_colour: str) -> str:
        corners_3d = box.corners()
        corners_2d = [self._w2s(c) for c in corners_3d]
        parts = []

        # Draw edges
        for i, j in BOX_EDGES:
            ax, ay = corners_2d[i]
            bx, by = corners_2d[j]
            parts.append(
                f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" '
                f'stroke="{colour}" stroke-width="1.8" opacity="0.9"/>'
            )

        # Draw top-face fill (semi-transparent)
        top = [corners_2d[4], corners_2d[5], corners_2d[6], corners_2d[7]]
        pts_str = " ".join(f"{p[0]},{p[1]}" for p in top)
        parts.append(
            f'<polygon points="{pts_str}" fill="{colour}" fill-opacity="0.08" '
            f'stroke="none"/>'
        )

        # Label above top-back-left corner
        lx, ly = corners_2d[7]
        parts.append(
            f'<text x="{lx}" y="{ly - 5}" text-anchor="middle" '
            f'fill="{label_colour}" font-size="10" font-family="monospace" '
            f'font-weight="bold">{box.label}</text>'
        )
        return "\n  ".join(parts)

    def _all_boxes(self) -> str:
        parts = []
        colours = ["#ff6644", "#ff9900", "#ffcc00", "#ff44aa", "#cc44ff"]
        for i, box in enumerate(self.boxes):
            col = colours[i % len(colours)]
            parts.append(self._box_wireframe(box, colour=col, label_colour=col))
        return "\n  ".join(parts)

    def _ego_wireframe(self) -> str:
        return self._box_wireframe(EGO_BOX, colour="#00d4ff", label_colour="#00d4ff")

    def _axes_indicator(self) -> str:
        """Small axis triad at top-right corner."""
        ox, oy = self.W - 70.0, 80.0
        length = 30.0
        axis_pts = {
            "X": (1.0, 0.0, 0.0),
            "Y": (0.0, 1.0, 0.0),
            "Z": (0.0, 0.0, 1.0),
        }
        colours = {"X": "#ff4444", "Y": "#44ff44", "Z": "#4488ff"}
        parts = [
            f'<circle cx="{ox}" cy="{oy}" r="3" fill="#57606a"/>'
        ]
        for label, axis in axis_pts.items():
            px, py = project_iso(axis, scale=length)
            ex = round(ox + px, 2)
            ey = round(oy + py, 2)
            col = colours[label]
            parts.append(
                f'<line x1="{ox}" y1="{oy}" x2="{ex}" y2="{ey}" '
                f'stroke="{col}" stroke-width="2"/>\n  '
                f'<text x="{ex}" y="{ey - 3}" fill="{col}" '
                f'font-size="9" font-family="monospace">{label}</text>'
            )
        return "\n  ".join(parts)

    def _hud_bar(self) -> str:
        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        n_pts = len(self.pointcloud)
        n_boxes = len(self.boxes)
        return (
            f'<rect x="0" y="0" width="{self.W}" height="30" fill="#060612" opacity="0.92"/>\n  '
            f'<text x="10" y="20" fill="#00d4ff" font-size="13" font-family="monospace" '
            f'font-weight="bold">PHANTOM GRID™ 3D NEURAL TWIN — {ts}</text>\n  '
            f'<text x="{self.W - 10}" y="20" text-anchor="end" fill="#57606a" '
            f'font-size="10" font-family="monospace">'
            f'Points:{n_pts}  Boxes:{n_boxes}  |  ISO 4×4 Matrix  |  Zero-Dep</text>'
        )

    # ── render ────────────────────────────────────────────────────────────────

    def render(self) -> str:
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}">
  <!-- Background -->
  {self._background()}
  <!-- Ground radar grid -->
  {self._ground_grid()}
  <!-- LiDAR point cloud -->
  {self._pointcloud_layer()}
  <!-- Target bounding boxes -->
  {self._all_boxes()}
  <!-- Ego vehicle wireframe -->
  {self._ego_wireframe()}
  <!-- Axis triad -->
  {self._axes_indicator()}
  <!-- HUD -->
  {self._hud_bar()}
</svg>"""

    def save(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write(self.render())


# ═══════════════════════════════════════════════════════════════════════════════
#  CLI COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

def _print_json(data: dict) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_render(args) -> None:
    print_banner()
    out = args.out
    n_pts = int(args.points)
    print(f"\n[RENDER] Generating 3D isometric neural twin SVG ({n_pts} LiDAR pts) …\n")

    pc = generate_lidar_pointcloud(n_points=n_pts)
    renderer = IsoSVGRenderer(pointcloud=pc)
    renderer.save(out)

    print(f"  Pure-vector SVG written → {out}")
    print(f"  Canvas : {IsoSVGRenderer.W}×{IsoSVGRenderer.H} px")
    print(f"  Layers : background | ground grid | point cloud | {len(DEMO_BOXES)} boxes | ego | HUD\n")


def cmd_project(args) -> None:
    print_banner()
    try:
        x, y, z = float(args.x), float(args.y), float(args.z)
    except (ValueError, AttributeError):
        x, y, z = 5.0, 2.0, 10.0

    scale = float(getattr(args, "scale", 18.0) or 18.0)
    print(f"\n[PROJECT] 3D → ISO 2D  world=({x}, {y}, {z})  scale={scale}\n")

    pt: Vec3 = (x, y, z)
    px, py = project_iso(pt, scale=scale)

    # Show full matrix pipeline
    v4: Vec4 = (x, y, z, 1.0)
    tx, ty, tz, tw = mat4_transform(_ISO_MAT, v4)

    result = {
        "input_world": {"x": x, "y": y, "z": z},
        "iso_matrix_applied": True,
        "rotated_3d": {"x": round(tx, 5), "y": round(ty, 5), "z": round(tz, 5)},
        "projected_2d_px": {"px": px, "py": py},
        "scale": scale,
    }
    _print_json(result)


def cmd_pointcloud(args) -> None:
    print_banner()
    n = int(args.points)
    print(f"\n[POINTCLOUD] Generating {n}-point LiDAR scan …\n")

    pc = generate_lidar_pointcloud(n_points=n)
    aabb = aabb_from_points(pc)

    depths = sorted(p[2] for p in pc)
    result = {
        "points_generated": len(pc),
        "aabb": {
            "center": {"x": round(aabb.cx, 3), "y": round(aabb.cy, 3), "z": round(aabb.cz, 3)},
            "size":   {"w": round(aabb.w, 3), "h": round(aabb.h, 3), "d": round(aabb.d, 3)},
            "volume_m3": round(aabb.volume(), 3),
        },
        "depth_range_m": {
            "min": round(depths[0], 3),
            "max": round(depths[-1], 3),
            "mean": round(sum(depths) / len(depths), 3),
        },
        "preview_pts": [{"x": p[0], "y": p[1], "z": p[2]} for p in pc[:5]],
    }
    _print_json(result)


def cmd_info(args) -> None:
    print_banner()
    info = {
        "tool": "PHANTOM GRID™ :: 3D NEURAL TWIN VISUALIZER",
        "version": "v1.0.0-PROD",
        "commanded_by": "Jack Hu",
        "modules": {
            "matrix_engine": {
                "type": "4×4 Affine Matrix (row-major, homogeneous)",
                "operations": ["identity", "translate", "scale",
                               "rotate_x", "rotate_y", "rotate_z",
                               "multiply", "transform", "transpose"],
                "projection": "Isometric (45° azimuth + 35.264° elevation)",
            },
            "lidar_topology": {
                "point_cloud": "Deterministic LCG synthetic scan (forward 180° arc)",
                "bounding_box": "AABB from point set OR manual BoundingBox3D",
                "edges": "12-edge wireframe (4 bottom + 4 top + 4 pillars)",
                "ground_grid": "Configurable extent/step ground plane",
            },
            "svg_renderer": {
                "format": f"Pure-vector SVG {IsoSVGRenderer.W}×{IsoSVGRenderer.H}",
                "layers": ["background", "ground radar grid",
                           "LiDAR point cloud (depth-coloured)",
                           "target bounding boxes (wireframe)",
                           "ego vehicle wireframe",
                           "axis triad", "HUD bar"],
            },
        },
        "cli_commands": ["render", "project", "pointcloud", "info"],
        "dependencies": "ZERO — Python stdlib only",
        "commander_seal": _commander_seal,
    }
    _print_json(info)


# ═══════════════════════════════════════════════════════════════════════════════
#  ARGUMENT PARSER & ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pg-vision",
        description="PHANTOM GRID™ 3D Neural Twin Visualizer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # render
    p_render = sub.add_parser("render", help="Generate 3D isometric SVG")
    p_render.add_argument("--out", default="pointcloud_isometric_3d.svg",
                          help="Output SVG path")
    p_render.add_argument("--points", default="80",
                          help="Number of LiDAR points (default 80)")
    p_render.set_defaults(func=cmd_render)

    # project
    p_proj = sub.add_parser("project", help="Project a single 3D point to 2D ISO")
    p_proj.add_argument("--x", default="5.0", help="World X coordinate")
    p_proj.add_argument("--y", default="2.0", help="World Y coordinate")
    p_proj.add_argument("--z", default="10.0", help="World Z coordinate")
    p_proj.add_argument("--scale", default="18.0", help="Scale factor (px/m)")
    p_proj.set_defaults(func=cmd_project)

    # pointcloud
    p_pc = sub.add_parser("pointcloud", help="Generate & analyse LiDAR point cloud")
    p_pc.add_argument("--points", default="80",
                      help="Number of points (default 80)")
    p_pc.set_defaults(func=cmd_pointcloud)

    # info
    p_info = sub.add_parser("info", help="Architecture & command info")
    p_info.set_defaults(func=cmd_info)

    return parser


def main(argv: list[str] | None = None) -> None:
    if sys.platform == "win32":
        _patch_windows_utf8()
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
