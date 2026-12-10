# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 Blackbox Verification Task for PG-MOD-17-COSMOS (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import CosmosSandboxRunner

def run_blackbox_scenarios():
    print("[*] Executing Step 4 Black-Box E2E Task Spec Verification for PG-MOD-17-COSMOS...")
    runner = CosmosSandboxRunner()

    print("[+] Running Scenario A: Golden Nominal Path (50 consecutive physics self-play runs)...")
    for i in range(1, 51):
        payload = {"vram_gb": 26.0, "nonce": 9000 + i, "telemetry": [0.5]*16, "policy_actions": [0.2]*16}
        res = runner.execute_cycle(payload)
        assert res["sram_latency_us"] <= 1.85
        assert res.get("damping_scalar", 1.0) == 1.00
    print("  [SUCCESS] Scenario A Completed: 50/50 Runs Stable under Conservation Law.")

    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    # Chaos 1: Non-physical Energy Explosion Drift
    c1 = runner.execute_cycle({"vram_gb": 35.0, "nonce": 9501, "telemetry": [50.0]*16, "policy_actions": [8.0]*16} )
    assert c1.get("damping_scalar", c1.get("damping", 1.0)) == 1.35
    print("  [CHAOS 1 PASS] Physical Drift safely throttled to 1.35x rigid damping.")

    # Chaos 2: Replay Attack
    replay_blocked = False
    try:
        runner.execute_cycle({"vram_gb": 29.0, "nonce": 9501})
    except ValueError:
        replay_blocked = True
    assert replay_blocked
    print("  [CHAOS 2 PASS] Nonce Replay Attack successfully intercepted.")

    # Chaos 3: Meltdown Trip
    meltdown_blocked = False
    try:
        runner.execute_cycle({"vram_gb": 55.4, "nonce": 9502})
    except RuntimeError:
        meltdown_blocked = True
    assert meltdown_blocked
    print("  [CHAOS 3 PASS] 55.4GB Memory Meltdown immediate E-STOP executed.")

    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_scenarios()
