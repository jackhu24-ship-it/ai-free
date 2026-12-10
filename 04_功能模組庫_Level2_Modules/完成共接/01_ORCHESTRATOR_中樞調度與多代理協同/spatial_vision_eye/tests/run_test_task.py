# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 Blackbox Verification Task for PG-MOD-18-EYE (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import SpatialVisionEyeRunner

def run_blackbox_scenarios():
    print("[*] Executing Step 4 Black-Box E2E Task Spec Verification for PG-MOD-18-EYE...")
    runner = SpatialVisionEyeRunner()

    print("[+] Running Scenario A: Golden Nominal Path (50 consecutive 3DGS frames)...")
    for i in range(1, 51):
        payload = {"vram_gb": 25.0, "nonce": 9200 + i, "pointcloud": [1.5, 2.0, 1.8, 1.2]*8}
        res = runner.execute_cycle(payload)
        assert res["sram_latency_us"] <= 1.85
        assert res.get("damping_scalar", 1.0) == 1.00
    print("  [SUCCESS] Scenario A Completed: 50/50 Frames Stable under Spatial Field.")

    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    # Chaos 1: Severe Visual Occlusion
    c1 = runner.execute_cycle({"vram_gb": 31.0, "nonce": 9301, "pointcloud": [20.0, 0.01, 15.0, 0.02]*16})
    assert c1.get("damping_scalar", c1.get("damping", 1.0)) == 1.35
    print("  [CHAOS 1 PASS] Severe Occlusion safely throttled to 1.35x rigid damping.")

    # Chaos 2: Replay Attack
    replay_blocked = False
    try:
        runner.execute_cycle({"vram_gb": 28.0, "nonce": 9301})
    except ValueError:
        replay_blocked = True
    assert replay_blocked
    print("  [CHAOS 2 PASS] Nonce Replay Attack successfully intercepted.")

    # Chaos 3: Meltdown Trip
    meltdown_blocked = False
    try:
        runner.execute_cycle({"vram_gb": 53.6, "nonce": 9302})
    except RuntimeError:
        meltdown_blocked = True
    assert meltdown_blocked
    print("  [CHAOS 3 PASS] 53.6GB Vision Memory Meltdown immediate E-STOP executed.")

    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_scenarios()
