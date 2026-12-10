# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.runner import RustSpinalFocRunner

def run_stress():
    runner = RustSpinalFocRunner()
    for i in range(20):
        res = runner.execute_cycle({"measured_current_a": 25.0 + i, "measured_torque_nm": 15.0 + i*0.5, "body_tilt_deg": 1.0})
        assert res["status"] == "FOC_CLOSED_LOOP_NOMINAL"
        assert res["residual_mb"] == 0.00

    # Chaos injection
    chaos_surge = runner.execute_cycle({"measured_current_a": 210.0, "measured_torque_nm": 20.0})
    assert chaos_surge["status"] == "SPINAL_REFLEX_ESTOP"
    assert chaos_surge["sto_engaged"] is True

    print("[ ALL RUST SPINAL FOC TASKS PASSED - PRODUCTION READY ]")

if __name__ == "__main__":
    run_stress()
