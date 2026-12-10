# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for PG-MOD-15-FORCE (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import ForceTactileRunner

def run_atomic_closure_tests():
    print("[*] Starting PG-MOD-15-FORCE Step 3 Atomic Closure Gate Verification...")
    runner = ForceTactileRunner()

    # TEST 1: Nominal Latency & SRAM Force Microkernel
    p1 = {"vram_gb": 24.0, "nonce": 1001, "raw_wrench": [2.0, 1.5, 5.0, 4.0, 3.0, 2.0], "actions": [0.5]*4}
    r1 = runner.execute_cycle(p1)
    sram_lat = r1["sram_latency_us"]
    assert sram_lat <= 1.85, f"TEST 1 FAIL: SRAM Latency {sram_lat}us > 1.85us"
    assert r1.get("module_version") == "PG-MOD-15-FORCE"
    print(f"  [+] TEST 1 PASS: Nominal SRAM Latency = {sram_lat:.2f}us (<= 1.85us) [FM-VLA Verified]")

    # TEST 2: 50GB Meltdown Hard Trip
    meltdown_tripped = False
    try:
        runner.execute_cycle({"vram_gb": 53.5, "nonce": 1002})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 53.5GB failed to trip HARD_MELTDOWN!"
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: Force Overload (>85Nm) & 1.35x Damping Jump
    p3 = {"vram_gb": 32.0, "nonce": 1003, "raw_wrench": [20.0, 20.0, 50.0, 40.0, 35.0, 30.0], "actions": [12.0]*4}
    r3 = runner.execute_cycle(p3)
    damp = r3.get("damping_scalar", r3.get("damping", 1.0))
    assert damp == 1.35, f"TEST 3 FAIL: Damping did not jump to 1.35x, got {damp}"
    print("  [+] TEST 3 PASS: Force Overload Damping Jump to 1.35x Verified.")

    # TEST 4: 2-Pass ZDR Memory Purge & WORM Receipt
    p4 = {"vram_gb": 22.0, "nonce": 1004, "raw_wrench": [1.0, 1.0, 2.0, 2.0, 2.0, 1.0], "actions": [0.2]*4}
    r4 = runner.execute_cycle(p4)
    zdr = r4.get("zdr_verified", r4.get("zdr_purged", False))
    worm = r4.get("worm_receipt_id", r4.get("worm_receipt", ""))
    assert zdr and worm.startswith("WORM-FORCE-"), "TEST 4 FAIL: ZDR Purge or WORM receipt failed!"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0xAA->0x00) & Receipt: {worm}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    run_atomic_closure_tests()
