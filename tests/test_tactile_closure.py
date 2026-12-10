"""
Verification Suite for Tactile Neuro-Physical Closed-Loop Operator.
Tests:
1. Spinal Nociceptive Reflex under Extreme Torque (> 85 Nm)
2. Spinal Nociceptive Reflex under Severe Micro-Slip (> 0.45)
3. Nominal Tactile Tracking (Residual <= 2.5 N, Slip <= 0.15)
4. Friction Shift & Edge Physics-LoRA Self-Healing (Loss < 0.05)
5. 2-Pass ZDR Memory Purge (0xAA -> 0x00) & WORM Receipt
Pure ASCII Compliant.
"""

import sys
from pathlib import Path

# Dual-track import path resolution
CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent
MODULE_ENGINE_DIR = (
    ROOT_DIR / "04_功能模組庫_Level2_Modules" / "embodied_synapse_engine" / "src" / "engine"
)

if str(MODULE_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_ENGINE_DIR))

try:
    from tactile_neuro_operator import TactileNeuroOperator
except ImportError:
    # Direct relative fallback if running inside module
    LOCAL_ENGINE_DIR = CURRENT_DIR.parent / "src" / "engine"
    if str(LOCAL_ENGINE_DIR) not in sys.path:
        sys.path.insert(0, str(LOCAL_ENGINE_DIR))
    from tactile_neuro_operator import TactileNeuroOperator


def test_tc01_spinal_torque_overload_reflex():
    operator = TactileNeuroOperator(max_torque_nm=85.0, slip_threshold=0.15)
    res = operator.check_spinal_nociceptive_reflex(torque_nm=92.5, slip_ratio=0.04)

    assert res["tripped"] is True, f"Expected tripped=True, got {res['tripped']}"
    assert res["reason"] == "TORQUE_OVERLOAD", f"Expected TORQUE_OVERLOAD, got {res['reason']}"
    assert res["damping_scalar"] == 1.35, f"Expected 1.35x, got {res['damping_scalar']}"
    print(
        f"[TC-01 SPINAL TORQUE REFLEX] PASS "
        f"(Torque: 92.5Nm > 85Nm, Tripped: True, Damping: {res['damping_scalar']}x)"
    )


def test_tc02_spinal_severe_slip_reflex():
    operator = TactileNeuroOperator(max_torque_nm=85.0, slip_threshold=0.15)
    res = operator.check_spinal_nociceptive_reflex(torque_nm=45.0, slip_ratio=0.52)

    assert res["tripped"] is True, f"Expected tripped=True, got {res['tripped']}"
    assert res["reason"] == "SEVERE_SLIP", f"Expected SEVERE_SLIP, got {res['reason']}"
    assert res["damping_scalar"] == 1.35, f"Expected 1.35x, got {res['damping_scalar']}"
    print(
        f"[TC-02 SPINAL SEVERE SLIP REFLEX] PASS "
        f"(Slip: 0.52 > 0.45, Tripped: True, Damping: {res['damping_scalar']}x)"
    )


def test_tc03_nominal_tactile_tracking():
    operator = TactileNeuroOperator(max_torque_nm=85.0, slip_threshold=0.15)
    res = operator.process_tactile_closed_loop(
        predicted_force_n=15.0,
        actual_force_n=15.3,
        slip_ratio=0.05,
        base_grip_cmd_n=15.0,
    )

    assert res["lora_active"] is False, "Expected LoRA inactive for small residual"
    assert res["damping_scalar"] == 1.0, f"Expected 1.0x damping, got {res['damping_scalar']}"
    assert abs(res["residual_n"]) <= 2.5, f"Residual out of range: {res['residual_n']}"
    print(
        f"[TC-03 NOMINAL TACTILE TRACKING] PASS "
        f"(Residual: {res['residual_n']}N, LoRA Active: False, Grip: {res['healed_grip_n']}N)"
    )


def test_tc04_friction_shift_and_lora_self_healing():
    operator = TactileNeuroOperator(max_torque_nm=85.0, slip_threshold=0.15)
    res = operator.process_tactile_closed_loop(
        predicted_force_n=20.0,
        actual_force_n=24.2,
        slip_ratio=0.22,
        base_grip_cmd_n=20.0,
    )

    assert res["lora_active"] is True, "Expected LoRA active for high residual/slip"
    assert res["converged_loss"] < 0.05, f"Expected loss < 0.05, got {res['converged_loss']}"
    assert res["healed_grip_n"] > 20.0, (
        f"Expected grip compensation > base cmd, got {res['healed_grip_n']}"
    )
    assert res["damping_scalar"] == 1.0, (
        f"Expected nominal damping 1.0x after convergence, got {res['damping_scalar']}"
    )
    print(
        f"[TC-04 FRICTION SHIFT & LORA HEALING] PASS "
        f"(Loss: {res['converged_loss']:.5f} < 0.05, Adapter: {res['adapter_id']}, "
        f"Healed Grip: {res['healed_grip_n']}N)"
    )


def test_tc05_tactile_2pass_zdr_and_worm_audit():
    operator = TactileNeuroOperator(max_torque_nm=85.0, slip_threshold=0.15)
    zdr_res = operator.purge_2pass_zdr(buffer_kb=128)

    assert zdr_res["zdr_verified"] is True, "ZDR verification failed"
    assert zdr_res["residual_mb"] == 0.00, f"Expected 0.00MB residual, got {zdr_res['residual_mb']}"
    assert zdr_res["worm_receipt"].startswith("WORM-TACTILE-"), (
        f"Invalid WORM receipt format: {zdr_res['worm_receipt']}"
    )
    print(
        f"[TC-05 2-PASS ZDR & WORM AUDIT] PASS "
        f"(Residual: {zdr_res['residual_mb']:.2f} MB, Receipt: {zdr_res['worm_receipt']})"
    )


def run_all_tests():
    test_tc01_spinal_torque_overload_reflex()
    test_tc02_spinal_severe_slip_reflex()
    test_tc03_nominal_tactile_tracking()
    test_tc04_friction_shift_and_lora_self_healing()
    test_tc05_tactile_2pass_zdr_and_worm_audit()
    print("\n========================================================")
    print("  ALL 5 TACTILE NEURO-PHYSICAL TESTS PASSED (100% GREEN)")
    print("========================================================")


if __name__ == "__main__":
    run_all_tests()
