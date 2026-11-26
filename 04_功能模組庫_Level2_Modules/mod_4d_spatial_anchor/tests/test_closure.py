#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Step 3 Atomic 4-Gate & 4-Phase Closure Test for MOD_4D_SPATIAL_ANCHOR."""
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import SpatialAnchor4DRunner


def main() -> int:
    runner = SpatialAnchor4DRunner()
    res = runner.execute_cycle({"residual_error": 0.08, "vram_gb": 28.0})
    assert res["latency_us"] <= 1.85, f"Latency {res['latency_us']}us > 1.85us"
    assert res["damping"] <= 1.35, f"Damping {res['damping']} > 1.35"
    assert res["zdr_residual_mb"] == 0.0, "ZDR residual != 0.0"

    # Verify VRAM Fuse & 1.35x Damping Clamp
    res_clamp = runner.execute_cycle({"residual_error": 0.85, "vram_gb": 32.0})
    assert res_clamp["damping"] == 1.35 and res_clamp["action"] == "CLAMPED_GEODESIC_RECOVERY"

    fuse_tripped = False
    try:
        runner.execute_cycle({"residual_error": 0.08, "vram_gb": 55.0})
    except MemoryError:
        fuse_tripped = True
    assert fuse_tripped, "VRAM Fuse failed to trip on 55.0GB!"

    print(f"[STEP 3 PASS] MOD_4D_SPATIAL_ANCHOR | Latency={res['latency_us']}us <= 1.85us | Damping={res_clamp['damping']}x | ZDR=0.00MB")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
