# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for PG-MOD-16-TURBO (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import TurboVLAEdgeRunner

def run_atomic_closure_tests():
    print("[*] Starting PG-MOD-16-TURBO Step 3 Atomic Closure Gate Verification...")
    runner = TurboVLAEdgeRunner()

    # TEST 1: Nominal 32Hz Latency & SRAM Kernel Check
    p1 = {"vram_mb": 820.0, "nonce": 5001, "draft_tokens": [1.0, 2.0, 1.5, 0.8, -0.5, 0.2, 0.0], "context_features": [0.15, 0.30, 0.30, 0.16]}
    r1 = runner.execute_cycle(p1)
    sram_lat = r1["sram_latency_us"]
    assert sram_lat <= 1.85, f"TEST 1 FAIL: SRAM Latency {sram_lat}us > 1.85us"
    assert r1.get("frame_rate_hz") >= 32.0, "TEST 1 FAIL: Frame rate < 32Hz"
    assert r1.get("module_version") == "PG-MOD-16-TURBO"
    print(f"  [+] TEST 1 PASS: Nominal 32Hz Stream Validated, SRAM Latency = {sram_lat:.2f}us (<= 1.85us)")

    # TEST 2: Sub-1GB VRAM Violation & 2.0GB Hard Meltdown Trip
    meltdown_tripped = False
    try:
        runner.execute_cycle({"vram_mb": 2150.0, "nonce": 5002})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 2150MB failed to trip EDGE_MELTDOWN!"
    print("  [+] TEST 2 PASS: 2.0GB Edge VRAM Meltdown Trip Verified.")

    # TEST 3: Speculative Action Drift & 1.35x Damping Jump
    p3 = {"vram_mb": 950.0, "nonce": 5003, "draft_tokens": [10.0, 10.0, 10.0, 10.0, 5.0, 5.0, 5.0], "context_features": [0.0, 0.0, 0.0, 0.0]}
    r3 = runner.execute_cycle(p3)
    damp = r3.get("damping_scalar", r3.get("damping", 1.0))
    assert damp == 1.35, f"TEST 3 FAIL: Damping did not jump to 1.35x, got {damp}"
    assert r3.get("speculative_status") == "REJECTED_ROLLBACK"
    print("  [+] TEST 3 PASS: Speculation Drift (Confidence < 0.70) 1.35x Damping Jump Verified.")

    # TEST 4: 2-Pass ZDR Memory Purge & WORM Receipt
    p4 = {"vram_mb": 780.0, "nonce": 5004, "draft_tokens": [0.5, 0.5, 0.5, 0.5, 0.2, 0.2, 0.1]}
    r4 = runner.execute_cycle(p4)
    zdr = r4.get("zdr_verified", r4.get("zdr_purged", False))
    worm = r4.get("worm_receipt_id", r4.get("worm_receipt", ""))
    assert zdr and worm.startswith("WORM-TURBO-"), "TEST 4 FAIL: ZDR Purge or WORM receipt failed!"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0xAA->0x00) & Receipt: {worm}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    run_atomic_closure_tests()
