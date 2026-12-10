# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.runner import RustSpinalFocRunner

def test_atomic_closure():
    runner = RustSpinalFocRunner()

    # 1. Nominal FOC cycle
    res_nom = runner.execute_cycle({"measured_current_a": 35.0, "measured_torque_nm": 18.0, "body_tilt_deg": 1.5})
    assert res_nom["status"] == "FOC_CLOSED_LOOP_NOMINAL"
    assert res_nom["sto_engaged"] is False
    assert res_nom["damping"] == 1.0
    assert len(res_nom["pwm_duties"]) == 3

    # 2. Collision Overload Trip (92Nm > 85Nm)
    res_trip = runner.execute_cycle({"measured_current_a": 35.0, "measured_torque_nm": 92.0, "body_tilt_deg": 1.5})
    assert res_trip["status"] == "SPINAL_REFLEX_ESTOP"
    assert res_trip["sto_engaged"] is True
    assert res_trip["damping"] == 1.35
    assert res_trip["pwm_duties"] == [0.0, 0.0, 0.0]

    # 3. ZDR residual check
    assert res_trip["zdr_verified"] is True
    assert res_trip["residual_mb"] == 0.00
    print("[STEP 3 RUST SPINAL FOC ATOMIC CLOSURE PASSED]")

if __name__ == "__main__":
    test_atomic_closure()
