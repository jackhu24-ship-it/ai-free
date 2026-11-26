# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / "src"))
from runner import EmbodiedWorldRunner

def run_blackbox_tasks():
    print("[*] Executing Step 4 Black-Box E2E Task Verification for Embodied World Model...")
    runner = EmbodiedWorldRunner()
    print("[+] Running Scenario A: Golden Nominal Simulation (50 runs)...")
    for i in range(50):
        res = runner.run_lifecycle(f"scenario_a_{i}", 0.08, 25.0)
        assert res["status"] == "PASS"
    print("  [SUCCESS] Scenario A Completed: 50/50 Runs Stable.")
    print("[+] Running Scenario B: Chaos Hallucination Drift Stress Test...")
    res_drift = runner.run_lifecycle("chaos_drift", 0.28, 30.0)
    assert res_drift["damping"] == 1.35
    print("  [CHAOS 1 PASS] Hallucination drift successfully throttled to 1.35x damping.")
    res_meltdown = runner.run_lifecycle("chaos_meltdown", 0.45, 53.5)
    assert res_meltdown["status"] == "ESTOP"
    print("  [CHAOS 2 PASS] Critical Hallucination Meltdown immediate E-STOP executed.")
    print("\n========================================================")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")
    print("========================================================")

if __name__ == "__main__":
    run_blackbox_tasks()
