import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.runner import ThermalLoopRunner


def test_thermal_closure():
    runner = ThermalLoopRunner()
    # Nominal
    r1 = runner.run_pipeline(power_loss_w=50.0)
    assert not r1["over_temp_warning"]
    assert r1["pump_pwm_pct"] == 30

    # Overheat surge
    runner.operator.junction_temp_c = 110.0
    r2 = runner.run_pipeline(power_loss_w=300.0)
    assert r2["over_temp_warning"]
    assert r2["pump_pwm_pct"] == 100
    assert r2["damping_scalar"] == 1.35
    print(" -> [PASS] PG-MOD-THERMAL-LOOP 4-Gate Closure Verified")


if __name__ == "__main__":
    test_thermal_closure()
