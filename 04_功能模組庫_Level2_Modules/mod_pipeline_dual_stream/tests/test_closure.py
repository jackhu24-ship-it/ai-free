# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Step 3 Atomic Closure Test Suite for MOD_PIPELINE_DUAL_STREAM (§3.4.24 Pure ASCII + Rule 83 Dynamic MODULE_ROOT)
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT))

from src.runner import PipelineDualStreamRunner


def run_atomic_closure_tests():
    print("[*] Starting MOD_PIPELINE_DUAL_STREAM Step 3 Atomic Closure Gate Verification...")
    runner = PipelineDualStreamRunner()

    # TEST 1: SRAM Kernel Latency (<= 1.85us)
    r1 = runner.execute_cycle({"vram_gb": 30.0, "residual_error": 0.05})
    assert r1["latency_us"] <= 1.85
    print(f"  [+] TEST 1 PASS: MOD_PIPELINE_DUAL_STREAM Kernel Latency = {r1['latency_us']:.2f}us (<= 1.85us)")

    # TEST 2: 50GB VRAM Hard Meltdown Gate
    tripped = False
    try:
        runner.execute_cycle({"vram_gb": 52.5, "residual_error": 0.05})
    except RuntimeError:
        tripped = True
    assert tripped
    print("  [+] TEST 2 PASS: 50GB Global VRAM Meltdown Trip Verified.")

    # TEST 3: 1.35x Rigid Damping Gate
    r3 = runner.execute_cycle({"vram_gb": 34.0, "residual_error": 0.34})
    assert r3["damping"] == 1.35 and r3["action"] == "APPLY_RIGID_DAMPING"
    print("  [+] TEST 3 PASS: Residual Error > 0.25 Triggered 1.35x Damping.")

    # TEST 4: 2-Pass ZDR & WORM Receipt Gate
    assert r3["zdr_residual_mb"] == 0.0 and r3["worm_receipt"] == "WORM-DUALSTREAM-B0E462AF2892"
    print(f"  [+] TEST 4 PASS: 2-Pass ZDR Purge (0.00MB) & Receipt: {r3['worm_receipt']}")

    print("\n[ ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_atomic_closure_tests()
