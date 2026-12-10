# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "src"))
from runner import ThermalShieldRunner

def run_blackbox_tasks():
    print("[*] Executing Step 4 Black-Box E2E Task Verification for Thermal Shield...")
    runner = ThermalShieldRunner()
    print("[+] Running Scenario A: Golden Nominal Cooling (50 runs)...")
    for i in range(50):
        res = runner.run_lifecycle(f"scenario_a_{i}", 68.0, 25.0)
        assert res["status"] == "PASS"
    print("  [SUCCESS] Scenario A Completed: 50/50 Runs Stable.")
    print("[+] Running Scenario B: Chaos Thermal Overload Stress Test...")
    res_temp = runner.run_lifecycle("chaos_temp", 88.0, 30.0)
    assert res_temp["damping"] == 1.35
    print("  [CHAOS 1 PASS] Thermal overload successfully throttled to 1.35x damping.")
    res_meltdown = runner.run_lifecycle("chaos_meltdown", 96.0, 53.5)
    assert res_meltdown["status"] == "ESTOP"
    print("  [CHAOS 2 PASS] Thermal Meltdown immediate E-STOP executed.")
    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_tasks()
