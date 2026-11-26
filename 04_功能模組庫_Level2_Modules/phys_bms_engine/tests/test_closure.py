import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.runner import PhysBmsRunner


def test_bms_closure():
    runner = PhysBmsRunner()
    # Nominal
    r1 = runner.run_pipeline(demand_current_a=10.0)
    assert not r1["sag_warning"]
    assert r1["damping_scalar"] == 1.0

    # Sag overload (100A * 0.025 = 2.5V > 0.5V)
    r2 = runner.run_pipeline(demand_current_a=100.0)
    assert r2["sag_warning"]
    assert r2["damping_scalar"] == 1.35
    assert r2["zdr_verified"]
    print(" -> [PASS] PG-MOD-PHYS-BMS 4-Gate Closure Verified")


if __name__ == "__main__":
    test_bms_closure()
