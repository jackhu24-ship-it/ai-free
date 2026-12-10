# -*- coding: utf-8 -*-
"""
PG-MOD-28-KICAD: Extreme Dual-Scenario HIL Stress Harness
Executes:
1. Scenario A: Low-congestion nominal test (100 cycles)
2. Scenario B: High-congestion damped test (100 cycles)
"""
import sys
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE_ROOT))
sys.path.insert(0, str(MODULE_ROOT / "src"))

from src.runner import KiCadHILRunner


def run_dual_scenario_stress(cycles: int = 100):
    runner = KiCadHILRunner()
    
    # Scenario A: Nominal
    for _ in range(cycles):
        res = runner.run_pipeline(congestion_level=0.3)
        assert res["routing"]["drc_errors"] == 0
        assert res["latency_us"] <= 50.0
        assert res["damping"] == 1.0

    # Scenario B: High Congestion
    for _ in range(cycles):
        res = runner.run_pipeline(congestion_level=0.9)
        assert res["routing"]["drc_errors"] == 0
        assert res["latency_us"] <= 50.0
        assert res["damping"] == 1.35
        
    print(f"[STRESS-PASS] {cycles * 2} cycles completed successfully under 50us budget!")


if __name__ == "__main__":
    run_dual_scenario_stress()
