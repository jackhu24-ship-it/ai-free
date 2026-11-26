#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Step 3 Atomic Closure Test for MOD_OPERATION_SOVEREIGN_DOMINION."""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.runner import OperationSovereignDominionRunner


def test_atomic_dominion_closure() -> None:
    runner = OperationSovereignDominionRunner()
    res = runner.execute_cycle({"residual_error": 0.08, "vram_gb": 28.0})
    assert res["status"] == "PASS"
    assert res["phase_alpha_status"] == "ACTIVE"
    assert res["phase_beta_status"] == "READY"
    assert res["phase_gamma_status"] == "ARMED"
    assert res["latency_us"] <= 1.85
    assert res["evaporation_time_sec"] <= 3.0
    assert res["zdr_residual_mb"] == 0.0

    res_clamp = runner.execute_cycle({"residual_error": 0.85, "vram_gb": 30.0})
    assert res_clamp["damping"] == 1.35

    fuse_triggered = False
    try:
        runner.execute_cycle({"residual_error": 0.08, "vram_gb": 48.0})
    except MemoryError:
        fuse_triggered = True
    assert fuse_triggered, "Expected VRAM Fuse at >=85% / 50GB"
    print(f"[STEP 3 PASS] MOD_OPERATION_SOVEREIGN_DOMINION | Alpha={res['phase_alpha_status']} | Beta={res['phase_beta_status']} | Gamma={res['phase_gamma_status']} | ZDR=0.00MB")


if __name__ == "__main__":
    test_atomic_dominion_closure()
