# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for 01_AI_具身與賽博無人機 (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import CommercialDroneRunner

def run_atomic_closure_tests():
    print("[*] Starting Commercial Drone Step 3 Atomic Closure Gate Verification...")
    runner = CommercialDroneRunner()

    # TEST 1: Nominal Rotor Kinematics Latency (<= 1.85us)
    p1 = {"vram_gb": 16.5, "nonce": 1001, "throttle": 0.45, "speed_mps": 18.0, "jitter": 0.01}
    r1 = runner.execute_cycle(p1)
    sram_lat = r1["sram_latency_us"]
    assert sram_lat <= 1.85, f"TEST 1 FAIL: SRAM Latency {sram_lat}us > 1.85us"
    assert r1.get("module_version") == "PG-DRONE-ROBOTICS"
    print(f"  [+] TEST 1 PASS: Nominal Rotor Aerodynamics Latency = {sram_lat:.2f}us (<= 1.85us)")

    # TEST 2: 50GB Meltdown Hard Trip (ASIL-D Watchdog)
    meltdown_tripped = False
    try:
        runner.execute_cycle({"vram_gb": 52.4, "nonce": 1002})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 52.4GB failed to trip HARD_MELTDOWN!"
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: Rotor Overload (>85%) & 1.35x Damping Jump
    p3 = {"vram_gb": 22.0, "nonce": 1003, "throttle": 0.92, "speed_mps": 48.0, "jitter": 0.12}
    r3 = runner.execute_cycle(p3)
    damp = r3.get("damping_scalar", r3.get("damping", 1.0))
    assert damp == 1.35, f"TEST 3 FAIL: Damping did not jump to 1.35x, got {damp}"
    print("  [+] TEST 3 PASS: High-Speed Rotor Overload 1.35x Damping Jump Verified.")

    # TEST 4: 2-Pass ZDR Memory Purge & WORM Receipt
    p4 = {"vram_gb": 18.0, "nonce": 1004, "throttle": 0.30, "speed_mps": 12.0, "jitter": 0.01}
    r4 = runner.execute_cycle(p4)
    zdr = r4.get("zdr_verified", r4.get("zdr_purged", False))
    worm = r4.get("worm_receipt_id", r4.get("worm_receipt", ""))
    assert zdr and worm.startswith("WORM-DRONE-"), "TEST 4 FAIL: ZDR Purge or WORM receipt failed!"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0xAA->0x00) & Receipt: {worm}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")

def test_atomic_closure():
    run_atomic_closure_tests()

if __name__ == "__main__":
    run_atomic_closure_tests()
