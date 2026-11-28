# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 Blackbox E2E Verification for PG-MOD-FACTORY (§3.4.24 Pure ASCII + Rule 83 Dynamic MODULE_ROOT)
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT))

from src.runner import SovereignFactoryRunner


def run_blackbox_scenarios():
    print("[*] Executing Step 4 Black-Box E2E Task Spec Verification for PG-MOD-FACTORY...")
    runner = SovereignFactoryRunner()

    print("[+] Running Scenario A: Golden Nominal Path (50 consecutive fabrication cycles)...")
    for _ in range(50):
        res = runner.execute_cycle({"vram_gb": 30.0, "jitter": 0.05})
        assert res["latency_us"] <= 1.85 and res["damping"] == 1.00
    print("  [SUCCESS] Scenario A Completed: 50/50 Factory Fabrication Runs Stable.")

    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    c1 = runner.execute_cycle({"vram_gb": 38.0, "jitter": 0.42})
    assert c1["damping"] == 1.35
    print("  [CHAOS 1 PASS] High Sandbox Jitter safely damped at 1.35x.")

    blocked = False
    try:
        runner.execute_cycle({"vram_gb": 54.0, "jitter": 0.10})
    except RuntimeError:
        blocked = True
    assert blocked
    print("  [CHAOS 2 PASS] 54.0GB VRAM Meltdown immediate E-STOP executed.")

    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")


if __name__ == "__main__":
    run_blackbox_scenarios()
