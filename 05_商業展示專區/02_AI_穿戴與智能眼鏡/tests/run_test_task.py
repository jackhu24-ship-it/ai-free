# -*- coding: utf-8 -*-
"""Step 4 Blackbox E2E Verification for Smart Wearables."""
import time
from src.runner import CommercialWearablesRunner

def run_scenario_a():
    print("[*] Starting Scenario A: 50 Runs Continuous Macro Orbit Stability...")
    runner = CommercialWearablesRunner()
    for i in range(1, 51):
        res = runner.execute_pipeline({"vram_gb": 12.0 + (i * 0.05), "nonce": i, "ppg_hz": 80.0})
        assert res["status"] == "SUCCESS"
        assert res["compute"]["latency_us"] <= 1.85
    print("  [✔] Scenario A Passed: 50/50 Nominal Runs Verified Solid!")

def run_scenario_b():
    print("[*] Starting Scenario B: Chaos Meltdown & Overload Defense...")
    runner = CommercialWearablesRunner()
    # Test Overload Jump
    res = runner.execute_pipeline({"vram_gb": 15.0, "nonce": 100, "ppg_hz": 650.0})
    assert res["compute"]["damping_mode"] == "RIGID_1.35X"
    # Test Meltdown
    try:
        runner.execute_pipeline({"vram_gb": 53.0, "nonce": 101})
        raise AssertionError("Failed to trip meltdown!")
    except RuntimeError:
        pass
    print("  [✔] Scenario B Passed: ASIL-D Meltdown and 1.35x Damping Jump Verified!")

if __name__ == "__main__":
    t0 = time.time()
    run_scenario_a()
    run_scenario_b()
    print(f"\n[✔] ALL BLACKBOX SCENARIOS PASSED ({round(time.time() - t0, 2)}s)!")
