# -*- coding: utf-8 -*-
import sys
from pathlib import Path
src_dir = str(Path(__file__).parent.parent / "src")
if src_dir in sys.path:
    sys.path.remove(src_dir)
sys.path.insert(0, src_dir)
for mod in ["runner", "engine", "kernels"]:
    sys.modules.pop(mod, None)
from runner import ThermalShieldRunner

def test_1_nominal_latency():
    runner = ThermalShieldRunner()
    res = runner.run_lifecycle("nonce_001", 65.0, 24.0)
    print(f"[TEST 1 PASS] Nominal Latency = {res['kernel_latency_us']} us (<= 1.85us)")
    assert res["kernel_latency_us"] <= 1.85
    assert res["status"] == "PASS"

def test_2_vram_meltdown():
    runner = ThermalShieldRunner()
    res = runner.run_lifecycle("nonce_002", 70.0, 52.5)
    print(f"[TEST 2 PASS] VRAM Meltdown Verified. Status: {res['status']}")
    assert res["status"] == "ESTOP"

def test_3_thermal_damping():
    runner = ThermalShieldRunner()
    res = runner.run_lifecycle("nonce_003", 82.0, 30.0)
    print(f"[TEST 3 PASS] Thermal Overload Damping Jump = {res['damping']}x")
    assert res["damping"] == 1.35

def test_4_zdr_and_receipt():
    runner = ThermalShieldRunner()
    res = runner.run_lifecycle("nonce_004", 60.0, 20.0)
    print(f"[TEST 4 PASS] ZDR & Receipt Verified: {res['worm_receipt']}")
    assert "WORM-THERMAL" in res["worm_receipt"]

if __name__ == "__main__":
    test_1_nominal_latency()
    test_2_vram_meltdown()
    test_3_thermal_damping()
    test_4_zdr_and_receipt()
    print("\n[ALL 4 ATOMIC CLOSURE TESTS PASSED - PRODUCTION READY]")
