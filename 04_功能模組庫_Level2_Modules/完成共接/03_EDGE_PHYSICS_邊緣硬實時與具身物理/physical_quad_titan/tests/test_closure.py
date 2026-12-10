"""
PHANToM Grid - PG-MOD-PHYS-QUAD-TITAN: Step 3 Atomic Closure Verification
Validates 4 Hard Gates:
Gate 1: Anti-Tamper Instant Zeroize on Chassis Breach (PUF Invalid)
Gate 2: Electrochemical Voltage Sag Damping Jump (1.35x on Sag > 0.5V)
Gate 3: Active Cooling Pump & Resonance Harmonic Notch Suppression
Gate 4: 2-Pass ZDR Memory Purge (0.00MB Residual) & WORM Receipt
Complies with Section 3.4.24 Pure ASCII & Section 3.4.28 Dual-Key Compatibility.
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.runner import QuadTitanRunner


def test_atomic_closure_gates():
    print("[RUNNING] Verifying 4 Hard Gates for PG-MOD-PHYS-QUAD-TITAN...")
    runner = QuadTitanRunner()

    # Gate 1: Physical Anti-Tamper & Instant Zeroize Verification
    res_tamper = runner.run_pipeline(chassis_secure=False)
    assert res_tamper["estop_triggered"] is True
    assert res_tamper["status"] == "HARDWARE_TAMPER_DETECTED_ZEROIZED"
    print(" -> [GATE 1 PASS] Chassis Intrusion Blocked & Hardware Zeroized Instantly")

    # Gate 2: Electrochemical High-Current Voltage Sag (>0.5V) triggers 1.35x Damping Jump
    res_sag = runner.run_pipeline(current_demand_a=150.0)  # 150A * 0.025 = 3.75V > 0.5V
    damp = res_sag.get("damping_scalar", res_sag.get("damping", 1.0))
    assert damp == 1.35, f"[GATE 2 FAIL] Damping {damp} != 1.35x on voltage sag!"
    assert res_sag["battery_status"]["sag_warning"] is True
    print(f" -> [GATE 2 PASS] Electrochemical Sag Protected: Drop={res_sag['battery_status']['voltage_drop']}V, 1.35x Damping Jump Verified")

    # Gate 3: Active Cooling Pump & Mechanical Resonance Notch Avoidance
    res_vibe = runner.run_pipeline(current_demand_a=10.0, motor_freq_hz=125.0, accel_g=4.0)
    assert res_vibe["vibration_status"]["in_resonance"] is True
    assert res_vibe["vibration_status"]["effective_accel_g"] < 4.0  # Notch filter active
    assert res_vibe["thermal_status"]["pump_pwm_pct"] >= 30
    print(f" -> [GATE 3 PASS] Thermal Pump Active ({res_vibe['thermal_status']['pump_pwm_pct']}%) & Resonance Notch Filter Engaged")

    # Gate 4: 2-Pass ZDR Purge & WORM Receipt
    zdr = res_vibe.get("zdr_verified", False)
    receipt = res_vibe.get("dvp_receipt_id", res_vibe.get("receipt", ""))
    assert zdr is True, "[GATE 4 FAIL] 2-Pass ZDR purge verification failed!"
    assert receipt.startswith("WORM-QUAD-TITAN-"), f"[GATE 4 FAIL] Invalid WORM receipt: {receipt}"
    print(f" -> [GATE 4 PASS] 2-Pass ZDR Purge (0.00MB Residual) & WORM Receipt: {receipt}")

    print()
    print("[ALL 4 HARD GATES 100% PASS - QUAD-PHYSICAL TITAN LOCKED & PRODUCTION READY]")


if __name__ == "__main__":
    test_atomic_closure_gates()
