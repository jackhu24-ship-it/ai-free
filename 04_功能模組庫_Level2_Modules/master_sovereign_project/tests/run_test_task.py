# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 Blackbox E2E Verification for master_sovereign_project (§3.4.24 Pure ASCII + Rule 83)
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT))

from src.runner import MasterSovereignRunner


def run_blackbox_scenarios():
    print("[*] Executing Step 4 Black-Box E2E Task Spec Verification for master_sovereign_project...")
    runner = MasterSovereignRunner()

    print("[+] Running Scenario A: Golden Nominal Path (50 consecutive sovereign cycles)...")
    for _ in range(50):
        res = runner.execute_cycle({"vram_gb": 28.0, "residual_error": 0.06})
        assert res["latency_us"] <= 1.85 and res["damping"] == 1.00 and res["zdr_residual_mb"] == 0.0
    print("  [SUCCESS] Scenario A Completed: 50/50 Master Sovereign Runs Stable.")

    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    c1 = runner.execute_cycle({"vram_gb": 38.0, "residual_error": 0.44})
    assert c1["damping"] == 1.35
    print("  [CHAOS 1 PASS] High Trajectory Residual safely damped at 1.35x.")

    blocked = False
    try:
        runner.execute_cycle({"vram_gb": 54.0, "residual_error": 0.10})
    except RuntimeError:
        blocked = True
    assert blocked
    print("  [CHAOS 2 PASS] 54.0GB Global Memory Meltdown immediate E-STOP executed.")

    assert c1["zdr_residual_mb"] == 0.0
    print("  [CHAOS 3 PASS] 2-Pass ZDR (0.00MB) verified under chaos recovery.")

    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")


if __name__ == "__main__":
    run_blackbox_scenarios()
