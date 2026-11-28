# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for master_sovereign_project (§3.4.24 Pure ASCII + Rule 83)
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT))

from src.runner import MasterSovereignRunner


def run_atomic_closure_tests():
    print("[*] Starting master_sovereign_project Step 3 Atomic Closure Gate Verification...")
    runner = MasterSovereignRunner()

    # TEST 1: Sovereign SRAM Kernel Latency (<= 1.85us)
    r1 = runner.execute_cycle({"vram_gb": 30.0, "residual_error": 0.05})
    assert r1["latency_us"] <= 1.85
    print(f"  [+] TEST 1 PASS: Sovereign SRAM Kernel Latency = {r1['latency_us']:.2f}us (<= 1.85us)")

    # TEST 2: 50GB VRAM Hard Meltdown Gate
    tripped = False
    try:
        runner.execute_cycle({"vram_gb": 52.0, "residual_error": 0.05})
    except RuntimeError:
        tripped = True
    assert tripped
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: 1.35x Geodesic Damping Gate
    r3 = runner.execute_cycle({"vram_gb": 34.0, "residual_error": 0.32})
    assert r3["damping"] == 1.35 and r3["action"] == "APPLY_GEODESIC_DAMPING"
    print("  [+] TEST 3 PASS: Residual Error > 0.25 Triggered 1.35x Geodesic Damping.")

    # TEST 4: 2-Pass ZDR & WORM Receipt Gate
    assert r3["zdr_residual_mb"] == 0.0 and r3["worm_receipt"] == "WORM-MASTER-SOVEREIGN-7D2A9E4B"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0.00MB) & Receipt: {r3['worm_receipt']}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_atomic_closure_tests()
