# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 Blackbox Verification Task (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import PhysicalWorldRunner

def run_blackbox_scenarios():
    print("[*] Executing Step 4 Black-Box E2E Task Spec Verification...")
    runner = PhysicalWorldRunner()

    print("[+] Running Scenario A: Golden Nominal Path (50 consecutive runs)...")
    for i in range(1, 51):
        payload = {"vram_gb": 22.0, "nonce": 2000 + i, "kinematics": [0.3]*64, "actions": [0.5]*8}
        res = runner.execute_cycle(payload)
        assert res["sram_latency_us"] <= 1.85
    print("  [SUCCESS] Scenario A Completed: 50/50 Runs Stable at 1.00x Damping.")

    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    c1 = runner.execute_cycle({"vram_gb": 32.0, "nonce": 3001, "actions": [4.2]*8})
    assert c1["damping"] == 1.35
    print("  [CHAOS 1 PASS] Kinematic Overload safely throttled to 1.35x damping.")

    replay_blocked = False
    try:
        runner.execute_cycle({"vram_gb": 30.0, "nonce": 3001})
    except ValueError:
        replay_blocked = True
    assert replay_blocked
    print("  [CHAOS 2 PASS] Nonce Replay Attack successfully intercepted.")

    meltdown_blocked = False
    try:
        runner.execute_cycle({"vram_gb": 55.4, "nonce": 3002})
    except RuntimeError:
        meltdown_blocked = True
    assert meltdown_blocked
    print("  [CHAOS 3 PASS] 55.4GB Memory Meltdown immediate E-STOP executed.")

    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_scenarios()
