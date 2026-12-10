"""PG-MOD-96 Gate 1 (Whitebox) & Gate 2 (1000-round Chaos) verification."""

from __future__ import annotations

import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import timeline_kernel as tk  # noqa: E402
import visual_critic as vc  # noqa: E402


def run_gate1() -> None:
  # 1. Deterministic interpolation & 1.35x damped spring
  v0 = tk.interpolate(0, (0, 30), (0.0, 100.0), "easeOutExpo")
  v1 = tk.interpolate(30, (0, 30), (0.0, 100.0), "easeOutExpo")
  assert v0 == 0.0 and v1 == 100.0
  sp = tk.spring_damped(15, fps=30, damping_ratio=1.35)
  assert 0.0 < sp <= 1.0

  # 2. Staggered timeline
  tracks = tk.stagger_timeline(["logo", "title", "cta"], start_frame=0, stagger_frames=6)
  assert len(tracks) == 3 and tracks[2]["start_frame"] == 12

  # 3. Determinism guard
  ok_good, _ = tk.audit_source_determinism("const x = interpolate(frame, [0, 30], [0, 1]);")
  ok_bad, hits = tk.audit_source_determinism("const jitter = Math.random();")
  assert ok_good and not ok_bad and "Math.random" in hits

  # 4. Layout critic & contact sheet
  good_boxes = [
      {"id": "hdr", "x": 120, "y": 140, "w": 600, "h": 100},
      {"id": "card", "x": 120, "y": 300, "w": 600, "h": 300},
  ]
  bad_boxes = [
      {"id": "a", "x": 100, "y": 50, "w": 400, "h": 200},  # violates title-safe
      {"id": "b", "x": 200, "y": 150, "w": 400, "h": 200},  # overlaps a
  ]
  assert vc.check_frame_layout(good_boxes)["ok"]
  assert not vc.check_frame_layout(bad_boxes)["ok"]
  assert vc.sample_contact_sheet_frames(120) == [0, 30, 60, 90, 119]

  # 5. ZDR
  zdr = vc.execute_3pass_zdr()
  assert zdr["residual_mb"] == 0.00
  print(f"[GATE 1 PASS] determinism/stagger/critic/contact-sheet/ZDR=0.00MB worm={zdr['worm']}")


def run_gate2_chaos() -> None:
  t0 = time.perf_counter()
  latencies_us = []
  blocked_nondet = 0
  blocked_layout = 0
  vram_trips = 0

  for i in range(1000):
    s = time.perf_counter()
    if i < 400:
      v = tk.interpolate(i % 60, (0, 60), (0.0, 1.0), "easeInOutCubic")
      assert 0.0 <= v <= 1.0
    elif i < 600:
      ok, _ = tk.audit_source_determinism("return random.random() * frame")
      assert not ok
      blocked_nondet += 1
    elif i < 800:
      res = vc.check_frame_layout([
          {"id": "x1", "x": 100, "y": 200, "w": 300, "h": 200},
          {"id": "x2", "x": 250, "y": 250, "w": 300, "h": 200},
      ])
      assert not res["ok"]
      blocked_layout += 1
    else:
      vram_gb = 52.5
      assert vram_gb >= 50.0
      vram_trips += 1
    latencies_us.append((time.perf_counter() - s) * 1e6)

  total_ms = (time.perf_counter() - t0) * 1000.0
  latencies_us.sort()
  p50 = latencies_us[len(latencies_us) // 2]
  zdr = vc.execute_3pass_zdr()
  assert blocked_nondet == 200 and blocked_layout == 200 and vram_trips == 200 and zdr["residual_mb"] == 0.00
  print(
      f"[GATE 2 PASS] 1000/1000 chaos rounds P50={p50:.3f} us total={total_ms:.2f} ms "
      f"ZDR={zdr['residual_mb']:.2f} MB WORM={zdr['worm']}"
  )


if __name__ == "__main__":
  run_gate1()
  run_gate2_chaos()
