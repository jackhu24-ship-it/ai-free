# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "src"))
from runner import VigilGuardRunner

def run_blackbox_tasks():
    print("[*] Executing Step 4 Black-Box E2E Task Verification for Agent Vigil Guard...")
    runner = VigilGuardRunner()
    print("[+] Running Scenario A: Golden Nominal Execution (50 runs)...")
    for i in range(50):
        res = runner.run_lifecycle(f"scenario_a_{i}", 15, 25.0)
        assert res["status"] == "PASS"
    print("  [SUCCESS] Scenario A Completed: 50/50 Runs Stable.")
    print("[+] Running Scenario B: Chaos Fault Injection Stress Test...")
    res_loop = runner.run_lifecycle("chaos_loop", 40, 30.0)
    assert res_loop["damping"] == 1.35
    print("  [CHAOS 1 PASS] Recursive loop successfully throttled.")
    res_meltdown = runner.run_lifecycle("chaos_meltdown", 10, 53.5)
    assert res_meltdown["status"] == "ESTOP"
    print("  [CHAOS 2 PASS] Memory Surge immediate E-STOP executed.")
    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_tasks()
