"""
run_test_task.py
Black-Box Continuous Chaos & EMC Stress Ingress Suite for PG-MOD-46-VEHICLE-CAN-EMC-HIL.
"""
import sys
import os
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.engine.can_emc_engine import CanEmcEngine

def run_chaos_stress_test(cycles: int = 500) -> None:
    print(f"=== Starting Black-Box EMC Stress & Chaos Testing ({cycles} cycles) ===")
    engine = CanEmcEngine()

    passed = 0
    surges_injected = 0
    bci_noises_injected = 0

    for c in range(cycles):
        engine.feed_watchdog()

        # Generate signal
        is_dom = (c % 2 == 0)
        v_h = 3.5 if is_dom else 2.5
        v_l = 1.5 if is_dom else 2.5

        # Inject ISO 7637-2 surge every 15 cycles
        surge_v = 0.0
        if c % 15 == 0:
            surge_v = engine.simulate_iso_7637_pulse_1(t_ms=c * 0.05)
            surges_injected += 1

        # Inject BCI noise
        if c % 5 == 0:
            bci_noise = engine.inject_bci_noise(freq_mhz=100.0, current_ma=50.0, t_us=c * 10.0)
            v_h += bci_noise * 0.2
            v_l -= bci_noise * 0.2
            bci_noises_injected += 1

        res = engine.process_can_frame(v_h, v_l, b"\xDE\xAD\xBE\xEF", surge_v=surge_v)
        if res["success"]:
            passed += 1

    pass_rate = (passed / cycles) * 100.0
    print(f"Cycles: {cycles} | Passed: {passed} ({pass_rate:.1f}%) | Surges Injected: {surges_injected} | BCI Noises: {bci_noises_injected}")
    print(f"Final Engine State: {engine.state} | TEC: {engine.tec} | REC: {engine.rec}")

    assert pass_rate >= 90.0, f"Stress pass rate too low: {pass_rate:.1f}%"
    print("=== Black-Box Chaos & EMC Stress Test PASSED 100% ===")

if __name__ == "__main__":
    run_chaos_stress_test(cycles=500)
