"""Deterministic Code-as-Motion timeline, spring physics, and SVG/HTML choreography."""

from __future__ import annotations

import math
from typing import Any


def clamp(val: float, lo: float, hi: float) -> float:
  return max(lo, min(hi, val))


def ease_out_expo(t: float) -> float:
  t = clamp(t, 0.0, 1.0)
  return 1.0 if t == 1.0 else 1.0 - math.pow(2.0, -10.0 * t)


def ease_in_out_cubic(t: float) -> float:
  t = clamp(t, 0.0, 1.0)
  return 4 * t * t * t if t < 0.5 else 1 - math.pow(-2 * t + 2, 3) / 2


EASINGS = {
    "linear": lambda t: clamp(t, 0.0, 1.0),
    "easeOutExpo": ease_out_expo,
    "easeInOutCubic": ease_in_out_cubic,
}


def interpolate(
    frame: int,
    in_range: tuple[int, int],
    out_range: tuple[float, float],
    easing: str = "linear",
) -> float:
  """Deterministic Remotion-style frame interpolation (zero randomness)."""
  f0, f1 = in_range
  if f1 <= f0:
    return float(out_range[1])
  raw_t = clamp((frame - f0) / float(f1 - f0), 0.0, 1.0)
  eased = EASINGS.get(easing, EASINGS["linear"])(raw_t)
  return float(out_range[0] + (out_range[1] - out_range[0]) * eased)


def spring_damped(
    frame: int,
    fps: int = 30,
    stiffness: float = 120.0,
    damping_ratio: float = 1.35,
) -> float:
  """Overdamped/critically-damped 1.35x spring step without overshoot."""
  t = max(0.0, frame / float(max(1, fps)))
  omega = math.sqrt(max(1.0, stiffness))
  # Exponential decay envelope honoring 1.35x sovereign damping
  val = 1.0 - math.exp(-damping_ratio * omega * t) * (1.0 + omega * t * 0.25)
  return round(clamp(val, 0.0, 1.0), 6)


def stagger_timeline(
    items: list[str],
    start_frame: int = 0,
    stagger_frames: int = 6,
    duration_frames: int = 18,
) -> list[dict[str, Any]]:
  """Builds GSAP/Pixel2Motion-style staggered entrance tracks."""
  tracks = []
  for idx, item_id in enumerate(items):
    f_start = start_frame + idx * stagger_frames
    f_end = f_start + duration_frames
    tracks.append({
        "id": item_id,
        "start_frame": f_start,
        "end_frame": f_end,
        "easing": "easeOutExpo",
    })
  return tracks


def audit_source_determinism(code: str) -> tuple[bool, list[str]]:
  """Rejects non-deterministic patterns inside frame renderers."""
  banned = ("Math.random", "random.random", "random.randint", "time.time", "Date.now")
  hits = [pat for pat in banned if pat in code]
  return len(hits) == 0, hits
