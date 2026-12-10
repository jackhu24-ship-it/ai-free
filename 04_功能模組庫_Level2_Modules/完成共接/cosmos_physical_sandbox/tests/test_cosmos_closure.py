# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for PG-MOD-17-COSMOS (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import CosmosSandboxRunner

def run_atomic_closure_tests():
    print("[*] Starting PG-MOD-17-COSMOS Step 3 Atomic Closure Gate Verification...")
    runner = CosmosSandboxRunner()

    # TEST 1: Nominal Physics Self-Play Latency & SRAM Kernel Check
    p1 = {"vram_gb": 28.0, "nonce": 8001, "telemetry": [0.8, 0.5, 1.2, 0.2]*4, "policy_actions": [0.3]*16}
    r1 = runner.execute_cycle(p1)
    sram_lat = r1["sram_latency_us"]
    assert sram_lat <= 1.85, f"TEST 1 FAIL: SRAM Latency {sram_lat}us > 1.85us"
    assert r1.get("is_stable") is True, "TEST 1 FAIL: Nominal self-play reported unstable"
    assert r1.get("module_version") == "PG-MOD-17-COSMOS"
    print(f"  [+] TEST 1 PASS: Nominal Physics Invariant Validated, SRAM Latency = {sram_lat:.2f}us (<= 1.85us)")

    # TEST 2: 50GB Global VRAM Meltdown Trip
    meltdown_tripped = False
    try:
        runner.execute_cycle({"vram_gb": 53.8, "nonce": 8002})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 53.8GB failed to trip HARD_MELTDOWN!"
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: Physics Drift (>0.15) & 1.35x Damping Jump
    p3 = {"vram_gb": 34.0, "nonce": 8003, "telemetry": [25.0, 30.0, 18.0, 22.0]*4, "policy_actions": [5.0]*16}
    r3 = runner.execute_cycle(p3)
    damp = r3.get("damping_scalar", r3.get("damping", 1.0))
    drift = r3.get("physics_drift", 0.0)
    assert damp == 1.35 and drift > 0.15, f"TEST 3 FAIL: Damping did not jump to 1.35x upon drift {drift}, got {damp}"
    assert r3.get("physical_regime") == "CHAOTIC_DISSIPATION"
    print(f"  [+] TEST 3 PASS: Physics Drift ({drift:.4f} > 0.15) 1.35x Damping Jump Verified.")

    # TEST 4: 2-Pass ZDR Memory Purge & WORM Receipt
    p4 = {"vram_gb": 25.0, "nonce": 8004, "telemetry": [0.2, 0.1, 0.3, 0.1]*4, "policy_actions": [0.1]*16}
    r4 = runner.execute_cycle(p4)
    zdr = r4.get("zdr_verified", r4.get("zdr_purged", False))
    worm = r4.get("worm_receipt_id", r4.get("worm_receipt", ""))
    assert zdr and worm.startswith("WORM-COSMOS-"), "TEST 4 FAIL: ZDR Purge or WORM receipt failed!"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0xAA->0x00) & Receipt: {worm}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    run_atomic_closure_tests()
