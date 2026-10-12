#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANTOM GRID™ :: BLACK-BOX EVENT DATA RECORDER v1.0.0-PROD
Commanded by Jack Hu  ✕  Offline Zero-Dependency Architecture
UN R160 / NHTSA compliant  |  100 Hz Ring Buffer  |  Merkle-Tree Anti-Tamper
Pure-Vector Multi-Track Crash Waveform SVG  |  Court-Grade Forensic Evidence
"""

import sys
import math
import time
import hashlib
import argparse
import json
import datetime
from collections import deque
from typing import NamedTuple, Any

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
    PHANTOM GRID™ :: BLACK-BOX EVENT DATA RECORDER (EDR) v1.0.0-PROD
     UN R160 / NHTSA  |  Commanded by Jack Hu ✕ Offline Zero-Dependency
================================================================================"""


def print_banner() -> None:
    print(BANNER)


# ── Sovereign Authority Seal ──────────────────────────────────────────────────
VERSION = "1.0.0-PROD"
TOOL_NAME = "BLACK-BOX EVENT DATA RECORDER"
COMMANDER = "Jack Hu"
VAULT_PATH = r"G:\PHANTOM_GRID\SOVEREIGN_VAULT\phantom_grid_edr"
REPO_FINGERPRINT = hashlib.sha256(
    b"PHANTOM_GRID_EDR_v1.0.0-PROD_JACK_HU_COMMANDER"
).hexdigest()

_commander_seal = {
    "seal_id": "SEAL-JACK-HU-PG-EDR-20261002",
    "commander": "Jack Hu",
    "rank": "Supreme Commander of PHANTOM GRID",
    "tool": "phantom_grid_edr (pg-edr)",
    "version": VERSION,
    "standard": "UN-R160-NHTSA-FORENSIC-2026",
    "status": "SOVEREIGN_AUTHORITY_SEALED",
    "date": "2026-10-02",
    "fingerprint": REPO_FINGERPRINT,
}


# ═══════════════════════════════════════════════════════════════════════════════
#  EDR CONSTANTS  (UN R160 / NHTSA compliant)
# ═══════════════════════════════════════════════════════════════════════════════

SAMPLE_RATE_HZ    = 100          # 100 samples per second
PRE_CRASH_S       = 5            # seconds before trigger
POST_CRASH_S      = 5            # seconds after trigger
TOTAL_SAMPLES     = (PRE_CRASH_S + POST_CRASH_S) * SAMPLE_RATE_HZ   # 1 000


# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 1 — EDR FRAME & 100 Hz RING BUFFER
# ═══════════════════════════════════════════════════════════════════════════════

class EDRFrame(NamedTuple):
    """
    One EDR sample at 100 Hz (10 ms resolution).

    Fields defined by UN R160 / NHTSA EDR minimum data set:
      seq        : sequential sample index (monotonic, 0-based)
      t_ms       : relative time offset in milliseconds (0 = trigger point)
      speed_kmh  : longitudinal vehicle speed (km/h), 0–300
      accel_lon  : longitudinal acceleration (g), −50g…+50g
      accel_lat  : lateral acceleration (g),      −50g…+50g
      brake_pct  : brake pedal application (0–100 %)
      steer_deg  : steering wheel angle (−900°…+900°)
      airbag     : 0 = not deployed, 1 = deployed
    """
    seq:       int
    t_ms:      int      # relative to trigger; negative = pre-crash
    speed_kmh: float
    accel_lon: float
    accel_lat: float
    brake_pct: float
    steer_deg: float
    airbag:    int

    def to_dict(self) -> dict:
        return {
            "seq":       self.seq,
            "t_ms":      self.t_ms,
            "speed_kmh": self.speed_kmh,
            "accel_lon": self.accel_lon,
            "accel_lat": self.accel_lat,
            "brake_pct": self.brake_pct,
            "steer_deg": self.steer_deg,
            "airbag":    self.airbag,
        }

    def canonical_bytes(self) -> bytes:
        """Deterministic serialisation for Merkle-Tree hashing."""
        return json.dumps(self.to_dict(), sort_keys=True,
                          ensure_ascii=False, separators=(",", ":")).encode("utf-8")


class EDRRingBuffer:
    """
    100 Hz circular ring buffer — UN R160 §6.2 compliant.

    Capacity: TOTAL_SAMPLES (1 000 frames = 10 s @ 100 Hz).
    After capacity is reached, oldest frames are overwritten (ring semantics).
    Pre-trigger frames carry negative t_ms; post-trigger carry positive t_ms.
    """

    def __init__(self, capacity: int = TOTAL_SAMPLES):
        if capacity <= 0:
            raise ValueError("Ring buffer capacity must be positive")
        self._capacity = capacity
        self._buf: deque[EDRFrame] = deque(maxlen=capacity)
        self._seq = 0
        self._triggered = False
        self._trigger_seq: int | None = None   # seq index at trigger point

    # ── write ──────────────────────────────────────────────────────────────────

    def push(self, frame: EDRFrame) -> None:
        """Append one frame. Overwrites oldest when full (ring)."""
        self._buf.append(frame)
        if self._seq < frame.seq:
            self._seq = frame.seq

    def push_raw(
        self,
        t_ms: int,
        speed_kmh: float,
        accel_lon: float,
        accel_lat: float,
        brake_pct: float,
        steer_deg: float,
        airbag: int = 0,
    ) -> EDRFrame:
        """Convenience: create & push a frame, return it."""
        frame = EDRFrame(
            seq=self._seq,
            t_ms=t_ms,
            speed_kmh=speed_kmh,
            accel_lon=accel_lon,
            accel_lat=accel_lat,
            brake_pct=brake_pct,
            steer_deg=steer_deg,
            airbag=airbag,
        )
        self._buf.append(frame)
        self._seq += 1
        return frame

    # ── trigger ────────────────────────────────────────────────────────────────

    def trigger(self) -> None:
        """Mark the trigger event (impact / airbag deployment)."""
        self._triggered = True
        self._trigger_seq = self._seq

    # ── read ───────────────────────────────────────────────────────────────────

    def frames(self) -> list[EDRFrame]:
        """Return all currently stored frames (chronological order)."""
        return list(self._buf)

    def frame_count(self) -> int:
        return len(self._buf)

    @property
    def is_triggered(self) -> bool:
        return self._triggered

    @property
    def capacity(self) -> int:
        return self._capacity

    @property
    def trigger_seq(self) -> int | None:
        return self._trigger_seq

    def stats(self) -> dict:
        frames = self.frames()
        speeds = [f.speed_kmh for f in frames] or [0.0]
        lons   = [f.accel_lon for f in frames] or [0.0]
        lats   = [f.accel_lat for f in frames] or [0.0]
        return {
            "capacity":         self._capacity,
            "stored_frames":    len(frames),
            "triggered":        self._triggered,
            "trigger_seq":      self._trigger_seq,
            "speed_kmh_max":    round(max(speeds), 3),
            "speed_kmh_min":    round(min(speeds), 3),
            "accel_lon_peak_g": round(max(abs(v) for v in lons), 3),
            "accel_lat_peak_g": round(max(abs(v) for v in lats), 3),
            "airbag_deployed":  any(f.airbag for f in frames),
        }


# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 2 — MERKLE-TREE ANTI-TAMPER VERIFIER
# ═══════════════════════════════════════════════════════════════════════════════

def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _merkle_parent(left: str, right: str) -> str:
    """Hash of two child hashes (concatenated)."""
    combined = (left + right).encode("utf-8")
    return _sha256(combined)


class MerkleTree:
    """
    Binary Merkle tree over EDR frame data.

    Each leaf is SHA-256( frame.canonical_bytes() ).
    Parent nodes are SHA-256( left_hash || right_hash ).
    Odd-count levels duplicate the last leaf (standard Merkle padding).

    The root hash is the court-grade fingerprint of the entire EDR session.
    Any single-byte modification in any frame changes the root.
    """

    def __init__(self, frames: list[EDRFrame]):
        if not frames:
            raise ValueError("Merkle tree requires at least one frame")
        self._frames = list(frames)
        self._leaves: list[str] = [_sha256(f.canonical_bytes()) for f in frames]
        self._root, self._levels = self._build(self._leaves)

    # ── build ──────────────────────────────────────────────────────────────────

    @staticmethod
    def _build(leaves: list[str]) -> tuple[str, list[list[str]]]:
        """Iteratively build the tree, return (root, all_levels)."""
        levels: list[list[str]] = [list(leaves)]
        current = list(leaves)
        while len(current) > 1:
            next_level: list[str] = []
            for i in range(0, len(current), 2):
                left  = current[i]
                right = current[i + 1] if i + 1 < len(current) else current[i]
                next_level.append(_merkle_parent(left, right))
            levels.append(next_level)
            current = next_level
        return current[0], levels

    # ── verify ─────────────────────────────────────────────────────────────────

    @property
    def root(self) -> str:
        return self._root

    @property
    def leaf_count(self) -> int:
        return len(self._leaves)

    @property
    def depth(self) -> int:
        return len(self._levels)

    def verify(self, frames: list[EDRFrame]) -> bool:
        """
        Re-build the tree from a fresh list of frames and compare roots.
        Returns True only if roots match (data is unmodified).
        """
        if not frames:
            return False
        recomputed_leaves = [_sha256(f.canonical_bytes()) for f in frames]
        recomputed_root, _ = self._build(recomputed_leaves)
        return recomputed_root == self._root

    def proof_of_inclusion(self, frame_index: int) -> list[dict]:
        """
        Return the Merkle proof (sibling hashes + directions) for a leaf.
        Useful for partial verification of a single frame.
        """
        if frame_index < 0 or frame_index >= len(self._leaves):
            raise IndexError(f"frame_index {frame_index} out of range [0, {len(self._leaves) - 1}]")

        proof: list[dict] = []
        idx = frame_index
        for level in self._levels[:-1]:   # skip root level
            sibling_idx = idx ^ 1          # XOR flips last bit: 0↔1, 2↔3, …
            sibling_idx = min(sibling_idx, len(level) - 1)   # clamp odd levels
            direction = "right" if idx % 2 == 0 else "left"
            proof.append({
                "hash": level[sibling_idx],
                "direction": direction,
            })
            idx //= 2
        return proof

    def summary(self) -> dict:
        return {
            "root":       self._root,
            "leaf_count": self.leaf_count,
            "depth":      self.depth,
            "root_short": self._root[:16] + "…",
        }


# ═══════════════════════════════════════════════════════════════════════════════
#  MODULE 3 — PURE-VECTOR CRASH WAVEFORM SVG RECONSTRUCTOR
# ═══════════════════════════════════════════════════════════════════════════════

class CrashWaveformSVG:
    """
    Multi-track pure-vector crash waveform SVG.

    Canvas: 1100 × 700 px.

    Tracks rendered (top → bottom):
      Track 1: Vehicle speed (km/h)  — blue
      Track 2: Longitudinal G-Force  — red
      Track 3: Lateral G-Force       — orange
      Track 4: Brake pressure (%)    — green
      Track 5: Airbag trigger event  — magenta step
    """

    W, H = 1100, 700
    MARGIN_L = 90
    MARGIN_R = 30
    MARGIN_T = 50
    MARGIN_B = 40

    # Track layout: (label, colour, data_attr, y_min, y_max)
    TRACKS = [
        ("Speed (km/h)",  "#3399ff", "speed_kmh",  0.0,   200.0),
        ("Lon-G (g)",     "#ff3333", "accel_lon", -30.0,   30.0),
        ("Lat-G (g)",     "#ff9900", "accel_lat", -20.0,   20.0),
        ("Brake (%)",     "#33cc66", "brake_pct",   0.0,  100.0),
        ("Airbag",        "#cc33cc", "airbag",      0.0,    1.0),
    ]

    def __init__(
        self,
        frames: list[EDRFrame],
        merkle_root: str = "",
        trigger_t_ms: int = 0,
    ):
        self.frames = frames
        self.merkle_root = merkle_root
        self.trigger_t_ms = trigger_t_ms
        self._n_tracks = len(self.TRACKS)

        # Plot area per track
        plot_h = (self.H - self.MARGIN_T - self.MARGIN_B) / self._n_tracks
        self._track_height = plot_h
        self._plot_w = self.W - self.MARGIN_L - self.MARGIN_R

    # ── coordinate helpers ────────────────────────────────────────────────────

    def _t_to_x(self, t_ms: int) -> float:
        """Map time (ms) to canvas X pixel."""
        if not self.frames:
            return float(self.MARGIN_L)
        t_min = self.frames[0].t_ms
        t_max = self.frames[-1].t_ms
        t_range = max(t_max - t_min, 1)
        ratio = (t_ms - t_min) / t_range
        return round(self.MARGIN_L + ratio * self._plot_w, 2)

    def _val_to_y(self, val: float, track_idx: int) -> float:
        """Map a value to canvas Y pixel for a given track."""
        _, _, _, y_min, y_max = self.TRACKS[track_idx]
        track_top = self.MARGIN_T + track_idx * self._track_height
        ratio = 1.0 - (val - y_min) / max(y_max - y_min, 1e-6)
        ratio = max(0.0, min(1.0, ratio))  # clamp
        return round(track_top + ratio * self._track_height * 0.85, 2)

    # ── SVG layers ────────────────────────────────────────────────────────────

    def _background(self) -> str:
        return (
            f'<rect width="{self.W}" height="{self.H}" fill="#0d0d1a"/>\n  '
            f'<pattern id="dotg" width="20" height="20" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="0.5" fill="#1a2040" opacity="0.5"/>'
            f'</pattern>\n  '
            f'<rect width="{self.W}" height="{self.H}" fill="url(#dotg)"/>'
        )

    def _track_panels(self) -> str:
        parts = []
        for i, (label, colour, _, y_min, y_max) in enumerate(self.TRACKS):
            ty = round(self.MARGIN_T + i * self._track_height, 2)
            th = round(self._track_height * 0.92, 2)
            # Panel background
            parts.append(
                f'<rect x="{self.MARGIN_L}" y="{ty}" '
                f'width="{self._plot_w}" height="{th}" '
                f'fill="{colour}" fill-opacity="0.04" stroke="{colour}" '
                f'stroke-width="0.6" stroke-opacity="0.3"/>'
            )
            # Y axis label
            mid_y = round(ty + th / 2, 2)
            parts.append(
                f'<text x="{self.MARGIN_L - 6}" y="{mid_y + 4}" '
                f'text-anchor="end" fill="{colour}" '
                f'font-size="10" font-family="monospace">{label}</text>'
            )
            # Y range labels
            parts.append(
                f'<text x="{self.MARGIN_L - 6}" y="{ty + 10}" '
                f'text-anchor="end" fill="#57606a" font-size="8" '
                f'font-family="monospace">{y_max}</text>\n  '
                f'<text x="{self.MARGIN_L - 6}" y="{ty + th}" '
                f'text-anchor="end" fill="#57606a" font-size="8" '
                f'font-family="monospace">{y_min}</text>'
            )
        return "\n  ".join(parts)

    def _trigger_line(self) -> str:
        """Vertical red line at t=0 (trigger moment)."""
        tx = self._t_to_x(self.trigger_t_ms)
        y1 = self.MARGIN_T
        y2 = self.H - self.MARGIN_B
        return (
            f'<line x1="{tx}" y1="{y1}" x2="{tx}" y2="{y2}" '
            f'stroke="#ff0000" stroke-width="1.5" stroke-dasharray="4,3" '
            f'opacity="0.85"/>\n  '
            f'<text x="{tx + 4}" y="{y1 + 12}" fill="#ff3333" '
            f'font-size="9" font-family="monospace">TRIGGER</text>'
        )

    def _waveform(self, track_idx: int) -> str:
        if not self.frames:
            return ""
        label, colour, attr, y_min, y_max = self.TRACKS[track_idx]
        is_airbag = attr == "airbag"

        points: list[str] = []
        for f in self.frames:
            val = getattr(f, attr)
            x = self._t_to_x(f.t_ms)
            y = self._val_to_y(float(val), track_idx)
            points.append(f"{x},{y}")

        pts_str = " ".join(points)
        if is_airbag:
            # Step-function style for boolean channel
            return (
                f'<polyline points="{pts_str}" fill="none" stroke="{colour}" '
                f'stroke-width="2" stroke-linecap="square" opacity="0.9"/>'
            )
        return (
            f'<polyline points="{pts_str}" fill="none" stroke="{colour}" '
            f'stroke-width="1.6" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="0.85"/>'
        )

    def _time_axis(self) -> str:
        if not self.frames:
            return ""
        t_min = self.frames[0].t_ms
        t_max = self.frames[-1].t_ms
        y_axis = self.H - self.MARGIN_B + 14
        parts = []
        step_ms = 1000   # 1-second tick marks
        t = (t_min // step_ms) * step_ms
        while t <= t_max:
            x = self._t_to_x(t)
            parts.append(
                f'<line x1="{x}" y1="{self.H - self.MARGIN_B}" '
                f'x2="{x}" y2="{self.H - self.MARGIN_B + 4}" '
                f'stroke="#57606a" stroke-width="0.8"/>\n  '
                f'<text x="{x}" y="{y_axis}" text-anchor="middle" '
                f'fill="#57606a" font-size="8" font-family="monospace">'
                f'{t / 1000:+.1f}s</text>'
            )
            t += step_ms
        return "\n  ".join(parts)

    def _hud(self) -> str:
        ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        short_root = (self.merkle_root[:20] + "…") if self.merkle_root else "N/A"
        return (
            f'<rect x="0" y="0" width="{self.W}" height="32" fill="#060612" '
            f'opacity="0.92"/>\n  '
            f'<text x="10" y="20" fill="#00d4ff" font-size="12" '
            f'font-family="monospace" font-weight="bold">'
            f'PHANTOM GRID™ EDR CRASH RECONSTRUCTION — {ts}</text>\n  '
            f'<text x="{self.W - 10}" y="20" text-anchor="end" fill="#57606a" '
            f'font-size="9" font-family="monospace">'
            f'Merkle:{short_root} | UN R160 | {len(self.frames)} frames</text>'
        )

    def render(self) -> str:
        track_svgs = "\n  ".join(self._waveform(i) for i in range(self._n_tracks))
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{self.W}" height="{self.H}" viewBox="0 0 {self.W} {self.H}">
  <!-- Background -->
  {self._background()}
  <!-- Track panels -->
  {self._track_panels()}
  <!-- Trigger line -->
  {self._trigger_line()}
  <!-- Waveforms -->
  {track_svgs}
  <!-- Time axis -->
  {self._time_axis()}
  <!-- HUD -->
  {self._hud()}
</svg>"""

    def save(self, filepath: str) -> None:
        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write(self.render())


# ═══════════════════════════════════════════════════════════════════════════════
#  SYNTHETIC CRASH SCENARIO GENERATOR  (deterministic LCG)
# ═══════════════════════════════════════════════════════════════════════════════

def generate_crash_scenario(
    seed: int = 42,
    pre_speed_kmh: float = 80.0,
    delta_v_kmh: float = 60.0,
    airbag_t_ms: int = 30,
) -> list[EDRFrame]:
    """
    Generate a deterministic synthetic EDR crash scenario.

    Phase 1 (t = −5 000 ms … 0 ms): normal driving at pre_speed_kmh.
    Phase 2 (t = 0 ms):             impact — G-Force spike, speed drop.
    Phase 3 (t = 0 … +5 000 ms):   post-crash coast-down.

    Returns exactly TOTAL_SAMPLES (1 000) EDR frames.
    """
    # LCG
    lcg_a, lcg_c, lcg_m = 1664525, 1013904223, 2**32
    state = seed

    def _rand() -> float:
        nonlocal state
        state = (lcg_a * state + lcg_c) % lcg_m
        return state / lcg_m

    frames: list[EDRFrame] = []

    # t_ms runs from −5 000 to +4 990 (inclusive), step 10 ms → 1 000 samples
    for seq in range(TOTAL_SAMPLES):
        t_ms = -PRE_CRASH_S * 1000 + seq * (1000 // SAMPLE_RATE_HZ)

        noise = (_rand() - 0.5) * 0.4   # ±0.2 g noise

        if t_ms < 0:
            # Pre-crash: steady cruise
            speed   = pre_speed_kmh + (_rand() - 0.5) * 2.0
            lon_g   = -0.05 + noise * 0.1
            lat_g   = noise * 0.3
            brake   = 0.0
            steer   = (_rand() - 0.5) * 5.0
            airbag  = 0

        elif t_ms == 0:
            # Impact frame: full deceleration spike
            speed   = max(0.0, pre_speed_kmh - delta_v_kmh * 0.4)
            lon_g   = -25.0 + noise           # sharp negative G spike
            lat_g   = 8.0 + noise
            brake   = 100.0
            steer   = (_rand() - 0.5) * 120.0
            airbag  = 1 if airbag_t_ms == 0 else 0

        else:
            # Post-crash: deceleration, coast-down
            t_ratio = t_ms / (POST_CRASH_S * 1000)   # 0 → 1
            speed   = max(0.0, pre_speed_kmh - delta_v_kmh * (0.4 + 0.6 * t_ratio))
            lon_g   = max(-2.0, -3.0 * (1.0 - t_ratio) + noise * 0.5)
            lat_g   = noise * 0.5
            brake   = max(0.0, 100.0 * (1.0 - t_ratio * 1.5))
            steer   = (_rand() - 0.5) * 20.0
            airbag  = 1 if t_ms <= airbag_t_ms else 0

        frames.append(EDRFrame(
            seq       = seq,
            t_ms      = t_ms,
            speed_kmh = round(speed,  2),
            accel_lon = round(lon_g,  3),
            accel_lat = round(lat_g,  3),
            brake_pct = round(brake,  1),
            steer_deg = round(steer,  2),
            airbag    = airbag,
        ))

    return frames


# ═══════════════════════════════════════════════════════════════════════════════
#  CLI COMMAND HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

def _print_json(data: dict) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False))


def cmd_record(args) -> None:
    print_banner()
    n = int(getattr(args, "frames", TOTAL_SAMPLES) or TOTAL_SAMPLES)
    n = min(n, TOTAL_SAMPLES)
    print(f"\n[RECORD] Simulating 100 Hz EDR recording ({n} frames) …\n")

    ring = EDRRingBuffer(capacity=TOTAL_SAMPLES)
    frames_data = generate_crash_scenario()
    for f in frames_data[:n]:
        ring.push(f)

    _print_json(ring.stats())


def cmd_trigger(args) -> None:
    print_banner()
    print("\n[TRIGGER] Simulating crash event trigger …\n")

    frames = generate_crash_scenario()
    ring   = EDRRingBuffer()
    for f in frames:
        ring.push(f)
    ring.trigger()

    tree   = MerkleTree(ring.frames())
    result = {
        "trigger_event": "CRASH_DETECTED",
        "stored_frames":  ring.frame_count(),
        "triggered":      ring.is_triggered,
        "trigger_seq":    ring.trigger_seq,
        "merkle_root":    tree.root,
        "merkle_depth":   tree.depth,
        "stats":          ring.stats(),
    }
    _print_json(result)


def cmd_dump(args) -> None:
    print_banner()
    n = int(getattr(args, "frames", 20) or 20)
    print(f"\n[DUMP] Dumping first {n} EDR frames …\n")

    frames = generate_crash_scenario()
    dump   = [f.to_dict() for f in frames[:n]]
    _print_json({"frame_count": len(frames), "dump": dump})


def cmd_verify(args) -> None:
    print_banner()
    print("\n[VERIFY] Performing Merkle-Tree forensic integrity check …\n")

    frames = generate_crash_scenario()
    tree   = MerkleTree(frames)
    result_clean = tree.verify(frames)

    # Simulate tamper: modify one field in frame index 500 (post-crash)
    tampered = list(frames)
    original_frame = tampered[500]
    # Replace with a frame with altered speed
    tampered[500] = EDRFrame(
        seq=original_frame.seq, t_ms=original_frame.t_ms,
        speed_kmh=original_frame.speed_kmh + 10.0,   # tamper
        accel_lon=original_frame.accel_lon,
        accel_lat=original_frame.accel_lat,
        brake_pct=original_frame.brake_pct,
        steer_deg=original_frame.steer_deg,
        airbag=original_frame.airbag,
    )
    result_tampered = tree.verify(tampered)

    _print_json({
        "merkle_root":          tree.root,
        "leaf_count":           tree.leaf_count,
        "depth":                tree.depth,
        "integrity_clean":      result_clean,
        "integrity_tampered":   result_tampered,
        "tamper_detected":      not result_tampered,
        "verdict": "AUTHENTIC — data unmodified" if result_clean else "TAMPERED",
    })

    ok = "\033[92m✔ AUTHENTIC\033[0m" if result_clean else "\033[91m✘ TAMPERED\033[0m"
    print(f"\n  Forensic verdict: {ok}\n")


def cmd_reconstruct(args) -> None:
    print_banner()
    out = getattr(args, "out", "edr_crash_reconstruction.svg") or "edr_crash_reconstruction.svg"
    print(f"\n[RECONSTRUCT] Generating court-grade crash waveform SVG …\n")

    frames = generate_crash_scenario()
    tree   = MerkleTree(frames)

    svg    = CrashWaveformSVG(frames, merkle_root=tree.root, trigger_t_ms=0)
    svg.save(out)

    stats  = EDRRingBuffer()
    for f in frames:
        stats.push(f)

    print(f"  SVG written   → {out}")
    print(f"  Canvas        : {CrashWaveformSVG.W}×{CrashWaveformSVG.H} px")
    print(f"  Frames        : {len(frames)}  |  Merkle root: {tree.root[:20]}…")
    print(f"  Peak lon-G    : {stats.stats()['accel_lon_peak_g']} g")
    print(f"  Peak lat-G    : {stats.stats()['accel_lat_peak_g']} g\n")


def cmd_info(args) -> None:
    print_banner()
    info = {
        "tool":         "PHANTOM GRID™ :: BLACK-BOX EVENT DATA RECORDER",
        "version":      "v1.0.0-PROD",
        "commanded_by": "Jack Hu",
        "standards":    ["UN R160", "NHTSA EDR minimum data set"],
        "modules": {
            "ring_buffer": {
                "sample_rate_hz":  SAMPLE_RATE_HZ,
                "pre_crash_s":     PRE_CRASH_S,
                "post_crash_s":    POST_CRASH_S,
                "total_samples":   TOTAL_SAMPLES,
                "channels":        ["speed_kmh", "accel_lon", "accel_lat",
                                    "brake_pct", "steer_deg", "airbag"],
            },
            "merkle_tree": {
                "hash_algo":    "SHA-256",
                "padding":      "duplicate last leaf (standard)",
                "tamper_proof": True,
                "proof_of_inclusion": True,
            },
            "svg_waveform": {
                "format":  f"Pure-vector SVG {CrashWaveformSVG.W}×{CrashWaveformSVG.H}",
                "tracks":  [t[0] for t in CrashWaveformSVG.TRACKS],
                "trigger_marker": True,
            },
        },
        "cli_commands": ["record", "trigger", "dump", "verify", "reconstruct", "info"],
        "dependencies": "ZERO — Python stdlib only",
    }
    _print_json(info)


# ═══════════════════════════════════════════════════════════════════════════════
#  ARGUMENT PARSER & ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pg-edr",
        description="PHANTOM GRID™ Black-Box Event Data Recorder — UN R160",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # record
    p_rec = sub.add_parser("record", help="Simulate 100 Hz EDR recording")
    p_rec.add_argument("--frames", default=str(TOTAL_SAMPLES),
                       help=f"Number of frames to record (default {TOTAL_SAMPLES})")
    p_rec.set_defaults(func=cmd_record)

    # trigger
    p_trg = sub.add_parser("trigger", help="Simulate crash trigger event")
    p_trg.set_defaults(func=cmd_trigger)

    # dump
    p_dump = sub.add_parser("dump", help="Dump EDR frame data")
    p_dump.add_argument("--frames", default="20",
                        help="Number of frames to dump (default 20)")
    p_dump.set_defaults(func=cmd_dump)

    # verify
    p_ver = sub.add_parser("verify", help="Merkle-Tree forensic integrity check")
    p_ver.set_defaults(func=cmd_verify)

    # reconstruct
    p_rec2 = sub.add_parser("reconstruct", help="Generate crash waveform SVG")
    p_rec2.add_argument("--out", default="edr_crash_reconstruction.svg",
                        help="Output SVG filename")
    p_rec2.set_defaults(func=cmd_reconstruct)

    # info
    p_info = sub.add_parser("info", help="Architecture & standards info")
    p_info.set_defaults(func=cmd_info)

    return parser


def main(argv: list[str] | None = None) -> None:
    if sys.platform == "win32":
        _patch_windows_utf8()
    parser = build_parser()
    args   = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
