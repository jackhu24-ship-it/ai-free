# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for PG-MOD-18-EYE (§3.4.24 Pure ASCII)
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from src.runner import SpatialVisionEyeRunner

def run_atomic_closure_tests():
    print("[*] Starting PG-MOD-18-EYE Step 3 Atomic Closure Gate Verification...")
    runner = SpatialVisionEyeRunner()

    # TEST 1: Nominal 3DGS Projection Latency & SRAM Kernel Check
    p1 = {"vram_gb": 26.5, "nonce": 9101, "pointcloud": [1.5, 2.0, 1.8, 2.2]*8}
    r1 = runner.execute_cycle(p1)
    sram_lat = r1["sram_latency_us"]
    assert sram_lat <= 1.85, f"TEST 1 FAIL: SRAM Latency {sram_lat}us > 1.85us"
    assert r1.get("is_clear") is True, "TEST 1 FAIL: Nominal field reported occluded"
    assert r1.get("module_version") == "PG-MOD-18-EYE"
    print(f"  [+] TEST 1 PASS: Nominal 3DGS Field Validated, SRAM Latency = {sram_lat:.2f}us (<= 1.85us)")

    # TEST 2: 50GB Global VRAM Meltdown Trip
    meltdown_tripped = False
    try:
        runner.execute_cycle({"vram_gb": 52.5, "nonce": 9102})
    except RuntimeError:
        meltdown_tripped = True
    assert meltdown_tripped, "TEST 2 FAIL: VRAM 52.5GB failed to trip HARD_MELTDOWN!"
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: Depth Residual Drift (>0.12m) & 1.35x Damping Jump
    p3 = {"vram_gb": 32.0, "nonce": 9103, "pointcloud": [10.5, 0.05, 12.0, 0.02]*16}
    r3 = runner.execute_cycle(p3)
    damp = r3.get("damping_scalar", r3.get("damping", 1.0))
    drift = r3.get("depth_residual_m", 0.0)
    assert damp == 1.35 and drift > 0.12, f"TEST 3 FAIL: Damping did not jump to 1.35x upon drift {drift}, got {damp}"
    assert r3.get("hazard_level") == "COLLISION_OR_BLINDSPOT_WARNING"
    print(f"  [+] TEST 3 PASS: Depth Residual ({drift:.4f}m > 0.12m) 1.35x Damping Jump Verified.")

    # TEST 4: 2-Pass ZDR Memory Purge & WORM Receipt
    p4 = {"vram_gb": 22.0, "nonce": 9104, "pointcloud": [1.0, 1.2, 1.1, 1.3]*8}
    r4 = runner.execute_cycle(p4)
    zdr = r4.get("zdr_verified", r4.get("zdr_purged", False))
    worm = r4.get("worm_receipt_id", r4.get("worm_receipt", ""))
    assert zdr and worm.startswith("WORM-EYE-"), "TEST 4 FAIL: ZDR Purge or WORM receipt failed!"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0xAA->0x00) & Receipt: {worm}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    run_atomic_closure_tests()
