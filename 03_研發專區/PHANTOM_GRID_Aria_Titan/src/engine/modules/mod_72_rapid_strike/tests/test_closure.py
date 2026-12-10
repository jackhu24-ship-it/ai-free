#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Step 3 Atomic 4-Gate & 4-Phase Closure Test for MOD_72_RAPID_STRIKE."""
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import RapidStrikeRunner


def main() -> int:
    runner = RapidStrikeRunner()
    res = runner.execute_cycle({"residual_error": 0.08, "vram_gb": 26.0})
    assert res["latency_us"] <= 1.85
    assert res["damping"] <= 1.35
    assert res["zdr_residual_mb"] == 0.0

    # Verify 1.35x Damping Clamp
    res_clamp = runner.execute_cycle({"residual_error": 0.85, "vram_gb": 30.0})
    assert res_clamp["damping"] == 1.35

    # Verify 50GB VRAM Fuse
    fuse_tripped = False
    try:
        runner._phase3_compute(simulated_vram_usage=56.0, test_runs=5)
    except SystemError:
        fuse_tripped = runner.current_phase == "HARD_ESTOP" and runner.allocated_vram_gb == 0.0
    assert fuse_tripped

    print(f"[STEP 3 PASS] MOD_72_RAPID_STRIKE | Latency={res['latency_us']}us <= 1.85us | Damping={res_clamp['damping']}x | ZDR=0.00MB")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
