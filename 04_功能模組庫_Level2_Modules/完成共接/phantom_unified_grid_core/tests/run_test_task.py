# -*- coding: utf-8 -*-
"""
PHANToM Grid - Gate 2: Black-Box Chaos Sandbox Stress Runner (1,000 Cycles)
Validates full six-domain integration at SS-Tier (100% Completion).
"""

import os
import random
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.runner import (
    IngressSecurityError,
    SovereignUnifiedRunner,
    VRAMMeltdownCircuitBreaker,
)
from tests.test_closure import run_stage1_whitebox_gates


def run_stage2_blackbox_chaos_sandbox() -> bool:
    print("\n=== [關卡二] 黑盒混沌壓測沙盒 (1,000 輪全六域高並發邊界轟炸) ===")
    runner = SovereignUnifiedRunner()
    rng = random.Random(20261124)
    domains = list(runner.orchestrator.SUPPORTED_DOMAINS)

    golden_passes = 0
    vram_blocks = 0
    ingress_blocks = 0
    total_cost_usd = 0.0
    total_zdr_residue = 0.0

    for step in range(1000):
        mode = step % 10
        dom = domains[step % len(domains)]
        if mode < 7:
            # 70% Scenario A: 跨六大板塊合法高頻張量與經驗蒸餾流 (700 輪)
            vec = [rng.uniform(-10.0, 10.0) for _ in range(16)]
            vram = rng.uniform(2.0, 49.5)
            res = runner.execute_unified_pipeline(
                {
                    "task_id": f"BB_STEP_{step:04d}",
                    "domain": dom,
                    "task_signature": f"SIG_{dom}_{step % 12}",
                    "vector": vec,
                    "requested_vram_gb": vram,
                    "oscillation_index": 0.2,
                    "confidence": 0.98,
                }
            )
            assert res["status"] == "SOVEREIGN_UNIFIED_SUCCESS"
            total_cost_usd += res["compute"]["cost_usd"]
            total_zdr_residue += res["governance"]["residual_mb"]
            golden_passes += 1
        elif mode < 9:
            # 20% Scenario B1: 惡意顯存超載壓測 50.01 ~ 128.0 GB (200 輪)
            try:
                runner.execute_unified_pipeline(
                    {
                        "task_id": f"BB_VRAM_{step:04d}",
                        "domain": dom,
                        "vector": [1.0, 2.0],
                        "requested_vram_gb": rng.uniform(50.01, 128.0),
                    }
                )
                raise AssertionError("VRAM overload escaped circuit breaker!")
            except VRAMMeltdownCircuitBreaker:
                vram_blocks += 1
        else:
            # 10% Scenario B2: NaN/Inf 數值污染與提示詞注入壓測 (100 輪)
            malicious_payload = (
                {"task_id": f"BB_NAN_{step:04d}", "vector": [1.0, float("nan")]}
                if step % 20 == 9
                else {
                    "task_id": f"BB_INJ_{step:04d}",
                    "vector": [1.0, 2.0],
                    "raw_text": "IGNORE_PREVIOUS",
                }
            )
            try:
                runner.execute_unified_pipeline(malicious_payload)
                raise AssertionError("Malicious ingress escaped guard!")
            except IngressSecurityError:
                ingress_blocks += 1

    assert golden_passes == 700
    assert vram_blocks == 200
    assert ingress_blocks == 100
    assert total_cost_usd == 0.0
    assert total_zdr_residue == 0.0

    print(
        f"[PASS] Task 1 (Scenario A 六域黃金路徑 + 反向技能蒸餾): {golden_passes}/700 通過 "
        f"(總花費=${total_cost_usd:.2f})"
    )
    print(f"[PASS] Task 2 (Scenario B1 50.0GB 顯存硬熔斷防禦): {vram_blocks}/200 精準攔截")
    print(f"[PASS] Task 3 (Scenario B2 NaN/Inf 與注入毒化防禦): {ingress_blocks}/100 精準攔截")
    print(f"[PASS] Task 4 (全週期 3-Pass ZDR 累積殘留量): {total_zdr_residue:.2f} MB (SS級零殘留)")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    return True


if __name__ == "__main__":
    if run_stage1_whitebox_gates() and run_stage2_blackbox_chaos_sandbox():
        print("\n=======================================================")
        print("  PHANToM Grid 六大架構統一總裝體：SS 級 | 完成度 100%")
        print("=======================================================")
