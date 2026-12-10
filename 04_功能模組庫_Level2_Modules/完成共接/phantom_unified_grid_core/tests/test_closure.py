# -*- coding: utf-8 -*-
"""
PHANToM Grid - Gate 1: White-Box Four Hard Gates Atomic Closure Verification
"""

import os
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import (
    SovereignUnifiedRunner,
    VRAMMeltdownCircuitBreaker,
)


def run_stage1_whitebox_gates() -> bool:
    print("=== [關卡一] 白盒四大硬門禁原子閉環校驗 ===")
    runner = SovereignUnifiedRunner()

    # Gate 1: Nominal Latency & Zero-Cost Routing
    t0 = time.perf_counter()
    res = runner.execute_unified_pipeline(
        {
            "task_id": "WB_NOMINAL_01",
            "domain": "CAD_DIGITAL_TWIN",
            "task_signature": "AUTOCAD_BOM_SYNC",
            "vector": [1.0, 2.0, 3.0, 4.0],
            "requested_vram_gb": 12.5,
            "oscillation_index": 0.1,
            "confidence": 0.99,
        }
    )
    elapsed_us = (time.perf_counter() - t0) * 1_000_000.0
    assert res["status"] == "SOVEREIGN_UNIFIED_SUCCESS"
    assert res["compute"]["cost_usd"] == 0.0
    assert res["governance"]["residual_mb"] == 0.00
    print(f"[PASS] Gate 1: 六域統一路由成功 (Cost=$0.00, 延遲={elapsed_us:.2f} us)")

    # Gate 2: 50.0GB VRAM Hard Meltdown Circuit Breaker
    try:
        runner.execute_unified_pipeline(
            {
                "task_id": "WB_VRAM_OVERLOAD",
                "domain": "EDGE_PHYSICS",
                "vector": [1.0, 1.0],
                "requested_vram_gb": 64.0,
            }
        )
        raise AssertionError("Gate 2 Failed: 64GB VRAM escaped circuit breaker!")
    except VRAMMeltdownCircuitBreaker:
        assert sum(runner.scratchpad) == 0
        print("[PASS] Gate 2: 50.0 GB 顯存硬熔斷精準跳閘並觸發 ZDR 清零")

    # Gate 3: 1.35x Stiff Damping & 8% Sovereign Commander Gate
    damped_res = runner.execute_unified_pipeline(
        {
            "task_id": "WB_DAMP_8PCT",
            "domain": "HUD_PITCH_PROVOST",
            "vector": [13.5, 13.5],
            "requested_vram_gb": 48.5,
            "oscillation_index": 0.85,
            "confidence": 0.88,  # < 0.95 triggers 8% Commander Gate
        }
    )
    assert damped_res["compute"]["damping_scalar"] == 1.35
    assert damped_res["compute"]["commander_8pct_gate_locked"] is True
    print("[PASS] Gate 3: 1.35x 剛性阻尼收斂與 8% 統帥主權硬門禁鎖定成功")

    # Gate 4: 3-Pass ZDR (0xAA -> 0x55 -> 0x00) Zero Residual Verification
    assert damped_res["governance"]["residual_mb"] == 0.00
    assert damped_res["governance"]["zdr_passes"] == ["0xAA", "0x55", "0x00"]
    print("[PASS] Gate 4: 3-Pass DoD ZDR 物理銷毀殘留 = 0.00 MB (WORM 已簽發)")
    return True


if __name__ == "__main__":
    assert run_stage1_whitebox_gates()
