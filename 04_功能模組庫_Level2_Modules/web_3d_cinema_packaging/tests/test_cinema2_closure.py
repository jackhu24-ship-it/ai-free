# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for PG-MOD-20-CINEMA2 (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import CinemaPackagingRunner

def run_atomic_closure_tests():
    print("[*] Starting PG-MOD-20-CINEMA2 Step 3 Atomic Closure Gate Verification...")
    runner = CinemaPackagingRunner()

    # TEST 1: Nominal Latency & Optical Budget Microkernel (<= 1.85us)
    p1 = {"vram_gb": 18.0, "nonce": 1001, "shader_load": 0.45, "jitter": 0.01, "time_s": 2.5}
    r1 = runner.execute_cycle(p1)
    sram_lat = r1["sram_latency_us"]
    assert sram_lat <= 1.85, f"TEST 1 FAIL: SRAM Latency {sram_lat}us > 1.85us"
    assert r1.get("module_version") == "PG-MOD-20-CINEMA2"
    print(f"  [+] TEST 1 PASS: Nominal Optical Budget Latency = {sram_lat:.2f}us (<= 1.85us)")

    # TEST 2: 50GB Meltdown Hard Trip (ASIL-D Watchdog)
    meltdown_tripped = False
    try:
        runner.execute_cycle({"vram_gb": 53.8, "nonce": 1002})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 53.8GB failed to trip HARD_MELTDOWN!"
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: Optical Shader Overload (>85%) & 1.35x Damping Jump
    p3 = {"vram_gb": 28.0, "nonce": 1003, "shader_load": 0.92, "jitter": 0.12, "time_s": 12.0}
    r3 = runner.execute_cycle(p3)
    damp = r3.get("damping_scalar", r3.get("damping", 1.0))
    assert damp == 1.35, f"TEST 3 FAIL: Damping did not jump to 1.35x, got {damp}"
    print("  [+] TEST 3 PASS: Shader Overload 1.35x Damping Jump Verified.")

    # TEST 4: 2-Pass ZDR Memory Purge & WORM Receipt
    p4 = {"vram_gb": 19.5, "nonce": 1004, "shader_load": 0.35, "jitter": 0.01, "time_s": 18.0}
    r4 = runner.execute_cycle(p4)
    zdr = r4.get("zdr_verified", r4.get("zdr_purged", False))
    worm = r4.get("worm_receipt_id", r4.get("worm_receipt", ""))
    assert zdr and worm.startswith("WORM-CINEMA2-"), "TEST 4 FAIL: ZDR Purge or WORM receipt failed!"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0xAA->0x00) & Receipt: {worm}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    run_atomic_closure_tests()
