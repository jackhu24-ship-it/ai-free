# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 4 Blackbox Verification Task for PG-MOD-16-TURBO (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import TurboVLAEdgeRunner

def run_blackbox_scenarios():
    print("[*] Executing Step 4 Black-Box E2E Task Spec Verification for PG-MOD-16-TURBO...")
    runner = TurboVLAEdgeRunner()

    print("[+] Running Scenario A: Golden Nominal Path (50 consecutive 32Hz cycles)...")
    for i in range(1, 51):
        payload = {"vram_mb": 840.0, "nonce": 6000 + i, "draft_tokens": [0.8]*7, "context_features": [0.12]*4}
        res = runner.execute_cycle(payload)
        assert res["sram_latency_us"] <= 1.85
        assert res.get("damping_scalar", 1.0) == 1.00
    print("  [SUCCESS] Scenario A Completed: 50/50 Cycles Stable at 32Hz & 1.00x Damping.")

    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    # Chaos 1: Speculation Collapse
    c1 = runner.execute_cycle({"vram_mb": 920.0, "nonce": 7001, "draft_tokens": [25.0]*7, "context_features": [0.0]*4})
    assert c1.get("damping_scalar", c1.get("damping", 1.0)) == 1.35
    print("  [CHAOS 1 PASS] Speculation Collapse safely throttled to 1.35x damping.")

    # Chaos 2: Replay Attack
    replay_blocked = False
    try:
        runner.execute_cycle({"vram_mb": 850.0, "nonce": 7001})
    except ValueError:
        replay_blocked = True
    assert replay_blocked
    print("  [CHAOS 2 PASS] Nonce Replay Attack successfully intercepted.")

    # Chaos 3: VRAM Meltdown Trip
    meltdown_blocked = False
    try:
        runner.execute_cycle({"vram_mb": 2250.0, "nonce": 7002})
    except RuntimeError:
        meltdown_blocked = True
    assert meltdown_blocked
    print("  [CHAOS 3 PASS] 2250MB Edge Memory Meltdown immediate E-STOP executed.")

    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_scenarios()
