# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 2.0 Atomic Closure Test Suite (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import PhysicalWorldRunner

def run_atomic_closure_tests():
    print("[*] Starting PG-MOD-14 2.0 Atomic Closure Gate Verification...")
    runner = PhysicalWorldRunner()

    # TEST 1: Nominal Latency & SRAM Energy Microkernel
    p1 = {"vram_gb": 22.5, "nonce": 1001, "kinematics": [0.2]*64, "actions": [0.4]*8}
    r1 = runner.execute_cycle(p1)
    sram_lat = r1["sram_latency_us"]
    assert sram_lat <= 1.85, f"TEST 1 FAIL: SRAM Latency {sram_lat}us > 1.85us"
    assert r1.get("vjepa_version") == "2.0-AC"
    print(f"  [+] TEST 1 PASS: Nominal SRAM Latency = {sram_lat:.2f}us (<= 1.85us) [V-JEPA 2-AC Verified]")

    # TEST 2: 50GB Meltdown Hard Trip
    meltdown_tripped = False
    try:
        runner.execute_cycle({"vram_gb": 52.8, "nonce": 1002})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 52.8GB failed to trip HARD_MELTDOWN!"
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: Joint Overload & 1.35x Damping Jump
    p3 = {"vram_gb": 30.0, "nonce": 1003, "kinematics": [0.8]*64, "actions": [4.0]*8}
    r3 = runner.execute_cycle(p3)
    damp = r3.get("damping_scalar", r3.get("damping", 1.0))
    assert damp == 1.35, f"TEST 3 FAIL: Damping did not jump to 1.35x, got {damp}"
    print("  [+] TEST 3 PASS: Joint Overload Damping Jump to 1.35x Verified.")

    # TEST 4: 2-Pass ZDR Memory Purge & WORM Receipt
    p4 = {"vram_gb": 25.0, "nonce": 1004, "kinematics": [0.1]*64, "actions": [0.2]*8}
    r4 = runner.execute_cycle(p4)
    zdr = r4.get("zdr_verified", r4.get("zdr_purged", False))
    worm = r4.get("worm_receipt_id", r4.get("worm_receipt", ""))
    assert zdr and worm.startswith("WORM-VJ2-"), "TEST 4 FAIL: ZDR Purge or WORM receipt failed!"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0xAA->0x00) & Receipt: {worm}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - 2.0 PRODUCTION READY ]")

if __name__ == "__main__":
    run_atomic_closure_tests()
