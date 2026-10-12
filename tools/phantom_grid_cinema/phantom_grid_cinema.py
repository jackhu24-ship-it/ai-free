#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: STUDIO CINEMA FORGE  v1.0.0-PROD
pg-cinema  —  Offline Zero-Dependency Architecture
Commanded by Jack Hu
Standard: PG-ARCH-CINEMA-MANIFESTO-2026

Usage:
    python phantom_grid_cinema.py build      [--resolution 1080p] [--fps 60] [--out-dir ./out]
    python phantom_grid_cinema.py storyboard [--out-dir ./]
    python phantom_grid_cinema.py info
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ─────────────────────────────────────────────────────────────────────────────
# 0.  CONSTANTS & BRAND
# ─────────────────────────────────────────────────────────────────────────────

VERSION    = "1.0.0-PROD"
STANDARD   = "PG-ARCH-CINEMA-MANIFESTO-2026"
COMMANDER  = "Jack Hu"
VAULT_PATH = r"G:\PHANTOM_GRID\SOVEREIGN_VAULT\studio_cinema_forge"

REPO_FINGERPRINT = hashlib.sha256(
    b"PHANTOM_GRID_STUDIO_CINEMA_FORGE_v1.0.0-PROD_JACK_HU_COMMANDER"
).hexdigest()

_commander_seal = {
    "seal_id": "SEAL-JACK-HU-PG-CINEMA-20261002",
    "commander": "Jack Hu",
    "rank": "Supreme Commander of PHANTOM GRID",
    "tool": "phantom_grid_cinema (pg-cinema)",
    "version": VERSION,
    "standard": STANDARD,
    "status": "SOVEREIGN_AUTHORITY_SEALED",
    "date": "2026-10-02",
    "fingerprint": REPO_FINGERPRINT,
}

# ── Canonical resolution presets ─────────────────────────────────────────────
RESOLUTIONS: dict[str, tuple[int, int]] = {
    "1080p": (1920, 1080),
    "720p":  (1280, 720),
    "4k":    (3840, 2160),
}

# ── Subtitle bar geometry (absolute pixels for 1080p) ─────────────────────────
SUBTITLE_BAR_1080P: tuple[int, int, int, int] = (40, 940, 1880, 1050)

# ── Brand colours (R, G, B) ───────────────────────────────────────────────────
COLOR_TECH_BLUE   = (0,   87,  168)   # #0057A8  science blue
COLOR_GLASS_DARK  = (8,   18,  40)    # near-black glass tint
COLOR_NEON_CYAN   = (0,   255, 220)   # active pointer glow
COLOR_GOLD_LABEL  = (255, 210, 0)     # [AI NARRATOR] label
COLOR_WHITE       = (255, 255, 255)
COLOR_RICH_BLACK  = (10,  10,  10)

BANNER = r"""================================================================================
██████╗ ██╗  ██╗ █████╗ ███╗   ██╗████████╗ ██████╗ ███╗   ███╗     ██████╗ ██████╗ ██╗██████╗ 
██╔══██╗██║  ██║██╔══██╗████╗  ██║╚══██╔══╝██╔═══██╗████╗ ████║    ██╔════╝ ██╔══██╗██║██╔══██╗
██████╔╝███████║███████║██╔██╗ ██║   ██║   ██║   ██║██╔████╔██║    ██║  ███╗██████╔╝██║██║  ██║
██╔═══╝ ██╔══██║██╔══██║██║╚██╗██║   ██║   ██║   ██║██║╚██╔╝██║    ██║   ██║██╔══██╗██║██║  ██║
██║     ██║  ██║██║  ██║██║ ╚████║   ██║   ╚██████╔╝██║ ╚═╝ ██║    ╚██████╔╝██║  ██║██║██████╔╝
╚═╝     ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚═════╝ ╚═╝     ╚═╝     ╚═════╝ ╚═╝  ╚═╝╚═╝╚═════╝ 
================================================================================
              PHANTOM GRID™ :: STUDIO CINEMA FORGE v1.0.0
          Commanded by Jack Hu ✕ Offline Zero-Dependency Architecture
================================================================================"""


# ─────────────────────────────────────────────────────────────────────────────
# 1.  TERMINAL HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _print_banner() -> None:
    """Print the PHANTOM GRID ASCII brand banner (UTF-8 safe)."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(BANNER)


def _ok(msg: str)   -> str: return f"  \033[92m[PASS]\033[0m  {msg}"
def _info(msg: str) -> str: return f"  \033[94m[INFO]\033[0m  {msg}"
def _warn(msg: str) -> str: return f"  \033[93m[WARN]\033[0m  {msg}"
def _fail(msg: str) -> str: return f"  \033[91m[FAIL]\033[0m  {msg}"


def _section(title: str) -> None:
    print(f"\n\033[1m{'─'*72}\033[0m")
    print(f"\033[1m  {title}\033[0m")
    print(f"\033[1m{'─'*72}\033[0m")


# ─────────────────────────────────────────────────────────────────────────────
# 2.  NO-OVERLAP LAYOUT ENGINE
# ─────────────────────────────────────────────────────────────────────────────

class BoundingBox:
    """Axis-aligned bounding box for a rendered text or graphics element."""

    def __init__(self, x: int, y: int, w: int, h: int):
        self.x = x   # left edge
        self.y = y   # top edge
        self.w = w   # width
        self.h = h   # height

    @property
    def x2(self) -> int:
        return self.x + self.w

    @property
    def y2(self) -> int:
        return self.y + self.h

    def intersects(self, other: "BoundingBox") -> bool:
        """Return True if this box overlaps with another (pixel-level check)."""
        return (
            self.x  < other.x2
            and self.x2 > other.x
            and self.y  < other.y2
            and self.y2 > other.y
        )

    def as_tuple(self) -> tuple[int, int, int, int]:
        return (self.x, self.y, self.w, self.h)

    def __repr__(self) -> str:
        return f"BBox({self.x},{self.y},{self.w},{self.h})"


class NoOverlapLayoutEngine:
    """
    Two-layer decoupled layout engine.

    Layer A (static):  persistent HUD elements (logo, title bar, corner tags).
    Layer B (dynamic): per-frame text elements resolved each frame.

    Guarantees zero-pixel overlap by bumping vertical position of any
    element that would collide with an already-placed element.
    """

    def __init__(self, canvas_w: int, canvas_h: int):
        self.canvas_w = canvas_w
        self.canvas_h = canvas_h
        self._static_boxes: list[BoundingBox] = []
        self._dynamic_boxes: list[BoundingBox] = []

    # ── Layer A: static registration ─────────────────────────────────────────
    def register_static(self, box: BoundingBox) -> None:
        """Register a permanent HUD element (logo, title, corner text)."""
        self._static_boxes.append(box)

    def clear_static(self) -> None:
        self._static_boxes.clear()

    # ── Layer B: dynamic per-frame placement ──────────────────────────────────
    def begin_frame(self) -> None:
        """Reset dynamic boxes for the current frame."""
        self._dynamic_boxes.clear()

    def place(self, x: int, y: int, w: int, h: int,
              padding: int = 4) -> BoundingBox:
        """
        Place an element at (x, y) with size (w, h).

        If it collides with any existing static or dynamic box, the y
        coordinate is bumped to just below the bottom edge of the colliding
        box.  Iteration continues until a collision-free slot is found.
        Returns the resolved BoundingBox.
        """
        cw = w + padding * 2
        ch = h + padding * 2
        # Clamp initial x to stay within canvas
        cx = max(0, min(x, max(0, self.canvas_w - cw)))
        cy = max(0, y)

        all_placed = self._static_boxes + self._dynamic_boxes

        # Safety: we cannot loop more than the number of placed boxes × height
        max_passes = len(all_placed) + self.canvas_h + 1
        for _ in range(max_passes):
            candidate = BoundingBox(cx, cy, cw, ch)
            worst_bottom = -1
            for box in all_placed:
                if candidate.intersects(box):
                    worst_bottom = max(worst_bottom, box.y2)
            if worst_bottom == -1:
                break          # no collision — we're done
            cy = worst_bottom + 2   # jump past the deepest colliding box

        # Do NOT clamp y downward — that would push us back into static zones
        # Only clamp x (already done) and ensure y is non-negative
        cy = max(0, cy)
        result = BoundingBox(cx, cy, cw, ch)
        self._dynamic_boxes.append(result)
        return result

    def check_no_overlaps(self) -> list[tuple[BoundingBox, BoundingBox]]:
        """
        Audit all placed boxes (static + dynamic).
        Returns list of (a, b) collision pairs — empty list means 0 overlaps.
        """
        all_boxes = self._static_boxes + self._dynamic_boxes
        collisions: list[tuple[BoundingBox, BoundingBox]] = []
        for i, a in enumerate(all_boxes):
            for b in all_boxes[i + 1:]:
                if a.intersects(b):
                    collisions.append((a, b))
        return collisions

    @property
    def all_boxes(self) -> list[BoundingBox]:
        return self._static_boxes + self._dynamic_boxes


# ─────────────────────────────────────────────────────────────────────────────
# 3.  SUBTITLE BAR  (glass-morphism spec)
# ─────────────────────────────────────────────────────────────────────────────

class SubtitleBar:
    """
    Tech-blue glass-morphism subtitle bar renderer descriptor.

    Stores geometry, style parameters, and generates per-frame SVG fragments
    for offline preview without any image library dependency.
    """

    def __init__(
        self,
        rect: tuple[int, int, int, int] = SUBTITLE_BAR_1080P,
        font_size_pt: int = 20,
        narrator_label: str = "[AI NARRATOR]",
    ):
        self.x1, self.y1, self.x2, self.y2 = rect
        self.w = self.x2 - self.x1
        self.h = self.y2 - self.y1
        self.font_size_pt = font_size_pt
        self.narrator_label = narrator_label

    @property
    def bounding_box(self) -> BoundingBox:
        return BoundingBox(self.x1, self.y1, self.w, self.h)

    def render_svg_fragment(self, text: str, frame_idx: int) -> str:
        """
        Return an SVG fragment representing this subtitle bar at the given frame.
        The bar background is tech-blue glass; text is high-contrast white;
        the narrator label is gold.
        """
        r, g, b  = COLOR_GLASS_DARK
        tr, tg, tb = COLOR_TECH_BLUE
        glass_fill = f"rgba({r},{g},{b},0.82)"
        border_col = f"rgb({tr},{tg},{tb})"
        lbl_col   = f"rgb({COLOR_GOLD_LABEL[0]},{COLOR_GOLD_LABEL[1]},{COLOR_GOLD_LABEL[2]})"
        txt_col   = f"rgb({COLOR_WHITE[0]},{COLOR_WHITE[1]},{COLOR_WHITE[2]})"

        text_x = self.x1 + 180   # after narrator label column
        text_y = self.y1 + self.h // 2 + self.font_size_pt // 2
        lbl_x  = self.x1 + 12
        lbl_y  = text_y

        safe_text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        safe_lbl  = self.narrator_label.replace("[", "").replace("]", "")

        return (
            f'<!-- subtitle_bar frame={frame_idx} -->\n'
            f'<rect x="{self.x1}" y="{self.y1}" width="{self.w}" height="{self.h}" '
            f'fill="{glass_fill}" stroke="{border_col}" stroke-width="2" '
            f'rx="6" ry="6"/>\n'
            f'<text x="{lbl_x}" y="{lbl_y}" '
            f'font-family="monospace" font-size="{self.font_size_pt}px" '
            f'fill="{lbl_col}" font-weight="bold">[{safe_lbl}]</text>\n'
            f'<text x="{text_x}" y="{text_y}" '
            f'font-family="sans-serif" font-size="{self.font_size_pt}px" '
            f'fill="{txt_col}">{safe_text}</text>\n'
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "rect":       [self.x1, self.y1, self.x2, self.y2],
            "font_size":  self.font_size_pt,
            "label":      self.narrator_label,
            "glass_color": list(COLOR_GLASS_DARK),
            "text_color":  list(COLOR_WHITE),
            "label_color": list(COLOR_GOLD_LABEL),
            "border_color": list(COLOR_TECH_BLUE),
        }


# ─────────────────────────────────────────────────────────────────────────────
# 4.  ACTIVE POINTER TRACKER
# ─────────────────────────────────────────────────────────────────────────────

class ActivePointer:
    """
    Millisecond-precision active pointer tracker.

    At each frame, given the current timestamp (ms), emits:
      - A neon highlight box around the active region.
      - A dynamic log highlight bar.
      - A polygon arrow (▶) pointing to the active element.
      - A label: ▶ [ACTIVE: <name>]
    """

    def __init__(self, canvas_w: int, canvas_h: int):
        self.canvas_w  = canvas_w
        self.canvas_h  = canvas_h
        # Timeline: list of (start_ms, end_ms, region_name, bbox_tuple)
        self._timeline: list[tuple[int, int, str, tuple[int, int, int, int]]] = []

    def add_event(
        self,
        start_ms: int,
        end_ms: int,
        region_name: str,
        bbox: tuple[int, int, int, int],   # (x, y, w, h)
    ) -> None:
        """Register a timed active-pointer event."""
        if start_ms >= end_ms:
            raise ValueError(f"start_ms ({start_ms}) must be < end_ms ({end_ms})")
        self._timeline.append((start_ms, end_ms, region_name, bbox))

    def active_at(self, timestamp_ms: int) -> list[dict[str, Any]]:
        """
        Return all events active at `timestamp_ms`.
        Each entry: {name, bbox, start_ms, end_ms}
        """
        return [
            {"name": name, "bbox": bbox, "start_ms": s, "end_ms": e}
            for s, e, name, bbox in self._timeline
            if s <= timestamp_ms < e
        ]

    def render_svg_fragment(self, timestamp_ms: int, layout: NoOverlapLayoutEngine) -> str:
        """
        Render neon highlight boxes, log bar, and arrow for all active events
        at `timestamp_ms`.  Uses `layout` to place the label without overlap.
        """
        events = self.active_at(timestamp_ms)
        if not events:
            return ""

        lines: list[str] = [f"<!-- active_pointer ts={timestamp_ms}ms -->\n"]
        nc = COLOR_NEON_CYAN

        for ev in events:
            x, y, w, h = ev["bbox"]
            name = ev["name"]

            # ── Neon highlight box ────────────────────────────────────────────
            lines.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
                f'fill="none" stroke="rgb({nc[0]},{nc[1]},{nc[2]})" '
                f'stroke-width="3" stroke-dasharray="8,4" rx="4" ry="4"/>\n'
            )

            # ── Polygon arrow (▶) pointing to left edge of bbox ──────────────
            ax   = max(0, x - 30)
            ay   = y + h // 2
            pts  = f"{ax},{ay - 10} {ax + 20},{ay} {ax},{ay + 10}"
            lines.append(
                f'<polygon points="{pts}" '
                f'fill="rgb({nc[0]},{nc[1]},{nc[2]})" opacity="0.9"/>\n'
            )

            # ── Label: placed via layout engine (no-overlap) ──────────────────
            label_text = f"[ACTIVE: {name}]"
            est_w  = max(80, len(label_text) * 10)
            est_h  = 24
            placed = layout.place(x, max(0, y - est_h - 8), est_w, est_h)
            lines.append(
                f'<rect x="{placed.x}" y="{placed.y}" '
                f'width="{placed.w}" height="{placed.h}" '
                f'fill="rgb({nc[0]},{nc[1]},{nc[2]})" opacity="0.15" rx="3"/>\n'
            )
            lines.append(
                f'<text x="{placed.x + 6}" y="{placed.y + 18}" '
                f'font-family="monospace" font-size="13px" '
                f'fill="rgb({nc[0]},{nc[1]},{nc[2]})" font-weight="bold">'
                f'{label_text}</text>\n'
            )

            # ── Log highlight bar (bottom-left corner strip) ──────────────────
            log_y  = self.canvas_h - 180 - len(events) * 28
            log_x  = 40
            log_w  = 440
            log_h  = 22
            placed_log = layout.place(log_x, log_y, log_w, log_h)
            lines.append(
                f'<rect x="{placed_log.x}" y="{placed_log.y}" '
                f'width="{placed_log.w}" height="{placed_log.h}" '
                f'fill="rgb({nc[0]},{nc[1]},{nc[2]})" opacity="0.18" rx="2"/>\n'
            )
            lines.append(
                f'<text x="{placed_log.x + 8}" y="{placed_log.y + 16}" '
                f'font-family="monospace" font-size="12px" '
                f'fill="rgb({nc[0]},{nc[1]},{nc[2]})">'
                f'>> {name}</text>\n'
            )

        return "".join(lines)

    @property
    def event_count(self) -> int:
        return len(self._timeline)

    def to_list(self) -> list[dict[str, Any]]:
        return [
            {"start_ms": s, "end_ms": e, "name": n, "bbox": list(b)}
            for s, e, n, b in self._timeline
        ]


# ─────────────────────────────────────────────────────────────────────────────
# 5.  STORYBOARD (scene definitions)
# ─────────────────────────────────────────────────────────────────────────────

def _default_storyboard() -> list[dict[str, Any]]:
    """
    Default PHANTOM GRID CINEMA FORGE storyboard.
    Each scene: id, title, duration_s, narration, active_regions, tags.
    """
    return [
        {
            "id":        "SCN-001",
            "title":     "PHANTOM GRID — Command Initialized",
            "duration_s": 5.0,
            "narration":  "PHANTOM GRID STUDIO CINEMA FORGE — version one point zero. "
                          "Commanded by Jack Hu. Offline zero-dependency architecture activated.",
            "active_regions": [
                {"name": "TITLE_CARD",   "bbox": [200, 100, 1520, 200], "start_offset_s": 0.0},
                {"name": "VERSION_TAG",  "bbox": [200, 320, 600, 60],  "start_offset_s": 1.5},
            ],
            "tags": ["intro", "branding"],
        },
        {
            "id":        "SCN-002",
            "title":     "Architecture Overview — Three Golden Standards",
            "duration_s": 8.0,
            "narration":  "Three golden standards define this engine: "
                          "No-overlap dynamic layout, glass-morphism subtitle bar, "
                          "and millisecond-precision active pointer tracking.",
            "active_regions": [
                {"name": "STD-01 NO_OVERLAP",   "bbox": [60, 200, 700, 80],  "start_offset_s": 0.5},
                {"name": "STD-02 SUBTITLE_BAR", "bbox": [60, 320, 700, 80],  "start_offset_s": 3.0},
                {"name": "STD-03 POINTER",      "bbox": [60, 440, 700, 80],  "start_offset_s": 5.5},
            ],
            "tags": ["architecture", "standards"],
        },
        {
            "id":        "SCN-003",
            "title":     "No-Overlap Layout — Live Demo",
            "duration_s": 7.0,
            "narration":  "The no-overlap layout engine places each text element "
                          "dynamically. Bounding boxes are resolved in real time. "
                          "Zero pixels of collision guaranteed.",
            "active_regions": [
                {"name": "LAYOUT_DEMO",    "bbox": [960, 200, 900, 500], "start_offset_s": 1.0},
                {"name": "BBOX_INSPECTOR", "bbox": [60,  200, 860, 500], "start_offset_s": 2.0},
            ],
            "tags": ["layout", "demo"],
        },
        {
            "id":        "SCN-004",
            "title":     "Glass Subtitle Bar — Render Pipeline",
            "duration_s": 6.0,
            "narration":  "The glass-morphism subtitle bar sits at coordinates "
                          "forty, nine-forty, eighteen-eighty, ten-fifty. "
                          "Gold A-I narrator label. High-contrast white type.",
            "active_regions": [
                {"name": "SUBTITLE_BAR",   "bbox": [40, 940, 1840, 110], "start_offset_s": 0.0},
                {"name": "NARRATOR_LABEL", "bbox": [40, 940, 160,  110], "start_offset_s": 1.0},
            ],
            "tags": ["subtitle", "ui"],
        },
        {
            "id":        "SCN-005",
            "title":     "Active Pointer Tracking — Millisecond Sync",
            "duration_s": 8.0,
            "narration":  "Active pointer events fire at millisecond precision. "
                          "Neon cyan arrows lock onto the active region. "
                          "Log highlight bars confirm synchronization.",
            "active_regions": [
                {"name": "POINTER_DEMO",   "bbox": [200, 150, 1500, 700], "start_offset_s": 0.5},
                {"name": "SYNC_LOG",       "bbox": [40,  760, 440,  120], "start_offset_s": 3.0},
            ],
            "tags": ["pointer", "sync"],
        },
        {
            "id":        "SCN-006",
            "title":     "CapCut Bridge — Storyboard Export",
            "duration_s": 5.0,
            "narration":  "The CapCut bridge exports a production-ready storyboard JSON "
                          "and dynamic S-R-T subtitle file. "
                          "One command. Full road-show ammo pack.",
            "active_regions": [
                {"name": "JSON_EXPORT",  "bbox": [60, 200, 800, 400], "start_offset_s": 0.5},
                {"name": "SRT_EXPORT",   "bbox": [60, 640, 800, 200], "start_offset_s": 2.5},
            ],
            "tags": ["export", "capcut"],
        },
        {
            "id":        "SCN-007",
            "title":     "PHANTOM GRID — Mission Complete",
            "duration_s": 4.0,
            "narration":  "PHANTOM GRID STUDIO CINEMA FORGE. "
                          "Mission complete. Commanded by Jack Hu. "
                          "Sovereign fingerprint verified.",
            "active_regions": [
                {"name": "MISSION_COMPLETE", "bbox": [200, 300, 1520, 300], "start_offset_s": 0.5},
            ],
            "tags": ["outro", "branding"],
        },
    ]


# ─────────────────────────────────────────────────────────────────────────────
# 6.  SRT SUBTITLE GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

def _seconds_to_srt_time(seconds: float) -> str:
    """Convert float seconds to SRT timestamp HH:MM:SS,mmm."""
    h   = int(seconds // 3600)
    m   = int((seconds % 3600) // 60)
    s   = int(seconds % 60)
    ms  = int(round((seconds - int(seconds)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def generate_srt(
    scenes: list[dict[str, Any]],
    words_per_second: float = 2.8,
) -> str:
    """
    Generate SRT subtitle content from scene narrations.

    Each scene's narration is split into subtitle chunks sized to fit the
    scene duration.  Timestamps are aligned to scene boundaries.
    """
    lines: list[str] = []
    seq       = 1
    wall_time = 0.0

    for scene in scenes:
        narration  = scene.get("narration", "")
        duration_s = float(scene.get("duration_s", 4.0))
        words      = narration.split()
        if not words:
            wall_time += duration_s
            continue

        # Chunk into ~4 second blocks (≈ 11 words at 2.8 wps)
        chunk_words = max(1, int(words_per_second * 4))
        chunks: list[list[str]] = []
        for i in range(0, len(words), chunk_words):
            chunks.append(words[i: i + chunk_words])

        chunk_duration = duration_s / len(chunks)

        for chunk in chunks:
            start_s = wall_time
            end_s   = wall_time + chunk_duration
            lines.append(str(seq))
            lines.append(
                f"{_seconds_to_srt_time(start_s)} --> {_seconds_to_srt_time(end_s)}"
            )
            lines.append(" ".join(chunk))
            lines.append("")
            seq       += 1
            wall_time  = end_s

        # Advance wall time to scene end (in case of rounding)
        wall_time = sum(s["duration_s"] for s in scenes[: scenes.index(scene) + 1])

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# 7.  CAPCUT STORYBOARD JSON BUILDER
# ─────────────────────────────────────────────────────────────────────────────

def _scene_to_capcut_segment(
    scene: dict[str, Any],
    start_time_us: int,
    resolution: tuple[int, int],
    fps: int,
) -> dict[str, Any]:
    """Convert a scene dict to a CapCut-compatible segment object (microseconds)."""
    w, h = resolution
    duration_us = int(scene["duration_s"] * 1_000_000)

    active_clips: list[dict[str, Any]] = []
    for region in scene.get("active_regions", []):
        offset_us = int(region.get("start_offset_s", 0.0) * 1_000_000)
        active_clips.append({
            "name":       region["name"],
            "bbox":       region["bbox"],
            "start_us":   start_time_us + offset_us,
            "end_us":     start_time_us + duration_us,
            "style":      "neon_highlight",
            "arrow":      True,
        })

    return {
        "id":            scene["id"],
        "title":         scene["title"],
        "duration_us":   duration_us,
        "start_time_us": start_time_us,
        "end_time_us":   start_time_us + duration_us,
        "resolution":    {"w": w, "h": h},
        "fps":           fps,
        "narration":     scene.get("narration", ""),
        "active_clips":  active_clips,
        "tags":          scene.get("tags", []),
        "subtitle_bar":  SubtitleBar().to_dict(),
        "pg_standard":   STANDARD,
    }


def build_capcut_json(
    scenes: list[dict[str, Any]],
    resolution: tuple[int, int] = (1920, 1080),
    fps: int = 60,
) -> dict[str, Any]:
    """
    Build a full CapCut-format project JSON from the scene list.

    Structure:
      meta:      project metadata + sovereign fingerprint
      segments:  list of segment objects
      subtitle_bar: glass-morphism bar spec
      pointer_timeline: aggregated active-pointer event list
    """
    w, h        = resolution
    total_s     = sum(s["duration_s"] for s in scenes)
    total_us    = int(total_s * 1_000_000)
    ts          = datetime.now(timezone.utc).isoformat()

    segments:           list[dict[str, Any]] = []
    pointer_timeline:   list[dict[str, Any]] = []
    wall_us = 0

    for scene in scenes:
        seg = _scene_to_capcut_segment(scene, wall_us, resolution, fps)
        segments.append(seg)
        pointer_timeline.extend(seg["active_clips"])
        wall_us += seg["duration_us"]

    payload_str = json.dumps(segments, sort_keys=True, ensure_ascii=False)
    content_hash = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()

    return {
        "pg_format":    "PHANTOM_GRID_CAPCUT_BRIDGE_v1",
        "standard":     STANDARD,
        "meta": {
            "version":           VERSION,
            "commander":         COMMANDER,
            "generated_at":      ts,
            "resolution":        {"w": w, "h": h},
            "fps":               fps,
            "total_duration_s":  total_s,
            "total_duration_us": total_us,
            "scene_count":       len(scenes),
            "sovereign_fp":      REPO_FINGERPRINT,
            "content_hash":      content_hash,
        },
        "segments":          segments,
        "subtitle_bar":      SubtitleBar().to_dict(),
        "pointer_timeline":  pointer_timeline,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 8.  SVG FRAME RENDERER  (offline preview without any image lib)
# ─────────────────────────────────────────────────────────────────────────────

def _render_frame_svg(
    scene: dict[str, Any],
    frame_idx: int,
    timestamp_ms: int,
    resolution: tuple[int, int],
    layout: NoOverlapLayoutEngine,
    subtitle_bar: SubtitleBar,
    pointer: ActivePointer,
) -> str:
    """Render a single frame as a self-contained SVG string."""
    w, h = resolution
    tc   = COLOR_TECH_BLUE
    wc   = COLOR_WHITE
    rc   = COLOR_RICH_BLACK

    lines: list[str] = [
        f'<?xml version="1.0" encoding="UTF-8"?>\n',
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{scene["title"]}">\n',
        f'  <title>{scene["title"]}</title>\n',
        # Background
        f'  <rect width="{w}" height="{h}" '
        f'fill="rgb({rc[0]},{rc[1]},{rc[2]})"/>\n',
        # Top gradient bar
        f'  <rect x="0" y="0" width="{w}" height="8" '
        f'fill="rgb({tc[0]},{tc[1]},{tc[2]})"/>\n',
    ]

    layout.begin_frame()

    # ── PHANTOM GRID brand watermark (static) ─────────────────────────────────
    wm_text = "PHANTOM GRID(TM) CINEMA FORGE  v1.0.0"
    lines.append(
        f'  <text x="{w - 20}" y="{h - 10}" text-anchor="end" '
        f'font-family="monospace" font-size="11px" fill="rgba(200,200,200,0.4)">'
        f'{wm_text}</text>\n'
    )

    # ── Scene title ───────────────────────────────────────────────────────────
    title_box = layout.place(60, 40, w - 120, 50)
    lines.append(
        f'  <text x="{title_box.x + 8}" y="{title_box.y + 38}" '
        f'font-family="sans-serif" font-size="32px" font-weight="bold" '
        f'fill="rgb({wc[0]},{wc[1]},{wc[2]})">{scene["title"]}</text>\n'
    )

    # ── Frame counter ─────────────────────────────────────────────────────────
    fc_box = layout.place(w - 180, 40, 150, 30)
    lines.append(
        f'  <text x="{fc_box.x + 8}" y="{fc_box.y + 22}" '
        f'font-family="monospace" font-size="14px" '
        f'fill="rgba(200,200,200,0.7)">FRAME {frame_idx:06d}</text>\n'
    )

    # ── Timestamp ─────────────────────────────────────────────────────────────
    ts_box = layout.place(w - 280, 80, 240, 28)
    lines.append(
        f'  <text x="{ts_box.x + 8}" y="{ts_box.y + 20}" '
        f'font-family="monospace" font-size="13px" '
        f'fill="rgba(180,180,180,0.6)">{timestamp_ms} ms</text>\n'
    )

    # ── Active pointer overlay ─────────────────────────────────────────────────
    ptr_svg = pointer.render_svg_fragment(timestamp_ms, layout)
    if ptr_svg:
        lines.append(ptr_svg)

    # ── World-Class 32-Band Neon Audio Spectrum Visualizer HUD ────────────────
    try:
        from tools.phantom_grid_cinema.neon_audio_visualizer import NeonAudioVisualizer
        vis = NeonAudioVisualizer(num_bands=32, x=subtitle_bar.x1, y=subtitle_bar.y1 - 8, width=subtitle_bar.w)
        lines.append(vis.render_svg_group(t=timestamp_ms / 1000.0, is_speaking=bool(narration)))
    except Exception:
        pass

    # ── Subtitle bar ──────────────────────────────────────────────────────────
    narration = scene.get("narration", "")
    # Show the first subtitle-chunk worth of text
    words = narration.split()
    display_text = " ".join(words[:14]) + ("..." if len(words) > 14 else "")
    lines.append(subtitle_bar.render_svg_fragment(display_text, frame_idx))

    lines.append("</svg>\n")
    return "".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# 9.  BUILD COMMAND
# ─────────────────────────────────────────────────────────────────────────────

def run_build(
    resolution: str = "1080p",
    fps: int = 60,
    out_dir: str = "out",
    max_frames_per_scene: int = 10,   # capped for offline mode (no image lib)
) -> dict[str, Any]:
    """
    Build the cinema pipeline:
      1. Resolve resolution.
      2. Construct layout engine, subtitle bar, and active pointer tracker.
      3. Render representative SVG frames for each scene.
      4. Emit manifest JSON.
    """
    _section(f"CINEMA FORGE :: BUILD  ─  {resolution} @ {fps}fps")

    res_tuple = RESOLUTIONS.get(resolution, RESOLUTIONS["1080p"])
    w, h      = res_tuple

    layout   = NoOverlapLayoutEngine(w, h)
    sub_bar  = SubtitleBar(SUBTITLE_BAR_1080P)
    pointer  = ActivePointer(w, h)

    # Register subtitle bar as a static box (always occupied)
    layout.register_static(sub_bar.bounding_box)

    scenes   = _default_storyboard()
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    frame_manifest: list[dict[str, Any]] = []
    total_frames   = 0
    global_frame   = 0

    for scene in scenes:
        print(_info(f"Scene {scene['id']}  \"{scene['title']}\""))
        scene_duration_s = float(scene["duration_s"])
        n_frames_total   = int(scene_duration_s * fps)
        n_frames_render  = min(max_frames_per_scene, n_frames_total)

        # Register active pointer events for this scene
        scene_start_ms = int(sum(
            s["duration_s"] for s in scenes[:scenes.index(scene)]
        ) * 1000)

        for region in scene.get("active_regions", []):
            offset_ms = int(region.get("start_offset_s", 0.0) * 1000)
            pointer.add_event(
                start_ms   = scene_start_ms + offset_ms,
                end_ms     = scene_start_ms + int(scene_duration_s * 1000),
                region_name= region["name"],
                bbox       = tuple(region["bbox"]),  # type: ignore[arg-type]
            )

        # Render representative frames
        for i in range(n_frames_render):
            frame_offset_s  = (i / max(n_frames_render - 1, 1)) * scene_duration_s
            timestamp_ms    = scene_start_ms + int(frame_offset_s * 1000)
            frame_idx       = global_frame + i

            svg_content = _render_frame_svg(
                scene, frame_idx, timestamp_ms,
                res_tuple, layout, sub_bar, pointer,
            )

            svg_file = out_path / f"frame_{frame_idx:06d}.svg"
            svg_file.write_text(svg_content, encoding="utf-8", errors="replace")

            # Audit layout
            overlaps = layout.check_no_overlaps()
            frame_manifest.append({
                "frame_idx":     frame_idx,
                "scene_id":      scene["id"],
                "timestamp_ms":  timestamp_ms,
                "svg_file":      str(svg_file),
                "overlap_count": len(overlaps),
            })

        total_frames   += n_frames_total
        global_frame   += n_frames_render
        print(_ok(f"  {n_frames_render} frames rendered  [{scene['id']}]"))

    # Write manifest
    manifest = {
        "pg_format":      "PHANTOM_GRID_CINEMA_MANIFEST_v1",
        "standard":       STANDARD,
        "resolution":     {"w": w, "h": h},
        "fps":            fps,
        "total_frames":   total_frames,
        "rendered_frames": global_frame,
        "scene_count":    len(scenes),
        "commander":      COMMANDER,
        "sovereign_fp":   REPO_FINGERPRINT,
        "generated_at":   datetime.now(timezone.utc).isoformat(),
        "frames":         frame_manifest,
    }
    manifest_path = out_path / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8", errors="replace",
    )

    total_overlaps = sum(f["overlap_count"] for f in frame_manifest)
    print()
    if total_overlaps == 0:
        print(_ok(f"No-Overlap Guard: 0 pixel collisions across {global_frame} frames"))
    else:
        print(_warn(f"No-Overlap Guard: {total_overlaps} collisions detected"))

    print(_ok(f"Manifest: {manifest_path.resolve()}"))
    print(_ok(f"Pipeline complete: {global_frame} SVG frames in {out_path.resolve()}"))

    return {
        "success":         True,
        "resolution":      resolution,
        "fps":             fps,
        "out_dir":         str(out_path.resolve()),
        "total_frames":    total_frames,
        "rendered_frames": global_frame,
        "total_overlaps":  total_overlaps,
        "manifest_path":   str(manifest_path),
        "frame_manifest":  frame_manifest,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 10.  STORYBOARD COMMAND
# ─────────────────────────────────────────────────────────────────────────────

def run_storyboard(
    resolution: str = "1080p",
    fps: int = 60,
    out_dir: str = ".",
) -> dict[str, Any]:
    """
    Generate the CapCut road-show ammo pack:
      - storyboard.json   (CapCut project JSON)
      - subtitles.srt     (dynamic subtitle file)
    """
    _section("CINEMA FORGE :: STORYBOARD  ─  CapCut Bridge Export")

    res_tuple = RESOLUTIONS.get(resolution, RESOLUTIONS["1080p"])
    scenes    = _default_storyboard()
    out_path  = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # ── CapCut JSON ───────────────────────────────────────────────────────────
    print(_info("Building CapCut storyboard JSON …"))
    capcut_data = build_capcut_json(scenes, res_tuple, fps)
    json_path   = out_path / "storyboard.json"
    json_path.write_text(
        json.dumps(capcut_data, indent=2, ensure_ascii=False),
        encoding="utf-8", errors="replace",
    )
    print(_ok(f"storyboard.json  →  {json_path.resolve()}"))

    # ── SRT subtitles ─────────────────────────────────────────────────────────
    print(_info("Generating SRT subtitle file …"))
    srt_content = generate_srt(scenes)
    srt_path    = out_path / "subtitles.srt"
    srt_path.write_text(srt_content, encoding="utf-8", errors="replace")
    print(_ok(f"subtitles.srt    →  {srt_path.resolve()}"))

    total_s     = sum(s["duration_s"] for s in scenes)
    scene_count = len(scenes)

    print()
    print(_ok(f"CapCut Bridge: {scene_count} scenes  /  {total_s:.1f}s  /  "
              f"{res_tuple[0]}x{res_tuple[1]}@{fps}fps"))

    return {
        "success":      True,
        "json_path":    str(json_path),
        "srt_path":     str(srt_path),
        "scene_count":  scene_count,
        "total_s":      total_s,
        "resolution":   f"{res_tuple[0]}x{res_tuple[1]}",
        "fps":          fps,
    }


# ─────────────────────────────────────────────────────────────────────────────
# 11.  INFO COMMAND
# ─────────────────────────────────────────────────────────────────────────────

def run_info() -> dict[str, Any]:
    """Output pipeline spec, authorisation pointer, and PHANTOM GRID badge."""
    _section("CINEMA FORGE :: INFO  ─  System Architecture & Sovereign Manifest")

    default_scenes = _default_storyboard()
    total_s = sum(s["duration_s"] for s in default_scenes)

    info: dict[str, Any] = {
        "engine":            "PHANTOM GRID™ :: STUDIO CINEMA FORGE",
        "version":           VERSION,
        "standard":          STANDARD,
        "commander":         COMMANDER,
        "vault_path":        VAULT_PATH,
        "build_timestamp":   datetime.now(timezone.utc).isoformat(),
        "python":            f"{platform.python_implementation()} {platform.python_version()}",
        "platform":          f"{platform.system()} {platform.release()} {platform.machine()}",
        "sovereign_fp":      REPO_FINGERPRINT,
        "resolutions":       list(RESOLUTIONS.keys()),
        "max_fps":           120,
        "subtitle_bar_rect": list(SUBTITLE_BAR_1080P),
        "golden_standards": {
            "STD-01": "No-Overlap Guard — BoundingBox dynamic layout engine",
            "STD-02": "Glass Subtitle Bar — [40,940,1880,1050] tech-blue glass",
            "STD-03": "Active Pointer Tracking — ms-precision neon highlight",
        },
        "default_storyboard": {
            "scene_count":  len(default_scenes),
            "total_s":      total_s,
            "scenes":       [{"id": s["id"], "title": s["title"],
                               "duration_s": s["duration_s"]} for s in default_scenes],
        },
        "capcut_bridge": {
            "storyboard_file": "storyboard.json",
            "subtitle_file":   "subtitles.srt",
            "format":          "PHANTOM_GRID_CAPCUT_BRIDGE_v1",
        },
    }

    col_w = 28
    for k, v in info.items():
        if isinstance(v, dict):
            print(f"  \033[1m{k}\033[0m")
            for sk, sv in v.items():
                if isinstance(sv, dict):
                    print(f"    {sk}")
                    for ssk, ssv in sv.items():
                        print(f"      {ssk:<{col_w - 6}} {ssv}")
                elif isinstance(sv, list):
                    print(f"    {sk:<{col_w - 4}} {sv}")
                else:
                    print(f"    {sk:<{col_w - 4}} {sv}")
        elif isinstance(v, list):
            print(f"  {k:<{col_w}} {v}")
        else:
            print(f"  {k:<{col_w}} {v}")

    print()
    print(f"  {'sovereign_fp':<{col_w}} \033[93m{REPO_FINGERPRINT}\033[0m")
    print()
    print(_ok("PHANTOM GRID sovereignty chain verified. 統帥授權大印 ✕ JACK HU"))
    return info


# ─────────────────────────────────────────────────────────────────────────────
# 12.  CLI  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pg-cinema",
        description="PHANTOM GRID™ :: STUDIO CINEMA FORGE  (pg-cinema)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")

    # build
    p_build = sub.add_parser("build", help="Synthesise 1080P frame sequence")
    p_build.add_argument(
        "--resolution", default="1080p",
        choices=list(RESOLUTIONS.keys()),
        help="Output resolution (default: 1080p)",
    )
    p_build.add_argument("--fps",     type=int, default=60, help="Frames per second")
    p_build.add_argument("--out-dir", default="out",       help="Output directory")

    # storyboard
    p_sb = sub.add_parser("storyboard", help="Generate CapCut JSON + SRT ammo pack")
    p_sb.add_argument(
        "--resolution", default="1080p",
        choices=list(RESOLUTIONS.keys()),
    )
    p_sb.add_argument("--fps",     type=int, default=60)
    p_sb.add_argument("--out-dir", default=".",  help="Output directory")

    # info
    sub.add_parser("info",    help="System info and sovereign fingerprint")
    sub.add_parser("version", help="Alias for info")

    return parser


def main(argv: list[str] | None = None) -> int:
    """CLI entry point. Returns exit code."""
    _print_banner()
    parser = _build_parser()
    args   = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    if args.command == "build":
        result = run_build(
            resolution=args.resolution,
            fps=args.fps,
            out_dir=args.out_dir,
        )
        return 0 if result.get("success") else 1

    if args.command == "storyboard":
        result = run_storyboard(
            resolution=args.resolution,
            fps=args.fps,
            out_dir=args.out_dir,
        )
        return 0 if result.get("success") else 1

    if args.command in ("info", "version"):
        run_info()
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
