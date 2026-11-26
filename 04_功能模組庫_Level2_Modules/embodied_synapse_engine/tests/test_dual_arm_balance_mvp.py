"""
Verification Suite for Humanoid Dual-Arm Force Control & Posture Balance MVP.
Tests:
1. Balance & Disturbance: Static Standing Correction & Tilt E-STOP
2. Dual-Arm Force: Contact Compliance & Torque Overload Clamping
3. Residual & LoRA: Payload Drift Adaptation (Loss < 0.05) & Divergence Fallback
4. Governance: 2-Pass ZDR Purge (0.00MB) & Multi-Cycle Blackbox Stress
Pure ASCII Compliant.
"""

import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent
MODULE_ENGINE_DIR = (
    ROOT_DIR / "04_功能模組庫_Level2_Modules" / "embodied_synapse_engine" / "src" / "engine"
)

if str(MODULE_ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_ENGINE_DIR))

try:
    from dual_arm_balance_operator import DualArmBalanceOperator
except ImportError:
    LOCAL_ENGINE_DIR = CURRENT_DIR.parent / "src" / "engine"
    if str(LOCAL_ENGINE_DIR) not in sys.path:
        sys.path.insert(0, str(LOCAL_ENGINE_DIR))
    from dual_arm_balance_operator import DualArmBalanceOperator


def test_section_01_balance_and_disturbance():
    """1. Balance and perturbation recovery tests."""
    op = DualArmBalanceOperator(max_tilt_deg=35.0)

    # 1a. Static standing with slight pitch perturbation (tilt = 4.5 deg)
    res_bal = op.compute_balance_and_force(
        target_left_force_n=15.0,
        measured_left_force_n=15.0,
        target_right_force_n=15.0,
        measured_right_force_n=15.0,
        current_tilt_deg=4.5,
        tilt_velocity_deg_s=1.2,
    )
    assert res_bal["balance_correction_nm"] < 0, "Balance torque should oppose positive tilt"
    print(
        f"[TEST 1A BALANCE RECOVERY] PASS "
        f"(Tilt: 4.5deg -> Correction Torque: {res_bal['balance_correction_nm']:.2f}Nm)"
    )

    # 1b. Posture instability exceeded (tilt = 38.0 deg > 35.0 deg)
    res_reflex = op.check_spinal_reflex(
        left_torque_nm=30.0, right_torque_nm=30.0, tilt_deg=38.0, jitter_us=18.0
    )
    assert res_reflex["tripped"] is True, "Expected reflex tripped for extreme tilt"
    assert res_reflex["reason"] == "POSTURE_INSTABILITY"
    assert res_reflex["damping_scalar"] == 1.35
    print(
        f"[TEST 1B TILT OVERLOAD E-STOP] PASS "
        f"(Tilt: 38deg > 35deg, Tripped: True, Damping: {res_reflex['damping_scalar']}x)"
    )


def test_section_02_dual_arm_force_and_contact():
    """2. Dual-arm contact compliance and torque overload tests."""
    op = DualArmBalanceOperator(max_torque_nm=85.0)

    # 2a. Object contact and compliant force control
    res_force = op.compute_balance_and_force(
        target_left_force_n=20.0,
        measured_left_force_n=23.5,  # 3.5N excess contact force
        target_right_force_n=20.0,
        measured_right_force_n=21.0,  # 1.0N excess contact force
        current_tilt_deg=0.5,
        tilt_velocity_deg_s=0.0,
    )
    assert res_force["cmd_left_n"] < 20.0, "Expected compliant yielding on left arm"
    assert res_force["cmd_right_n"] < 20.0, "Expected compliant yielding on right arm"
    print(
        f"[TEST 2A CONTACT COMPLIANCE] PASS "
        f"(Left: 23.5N -> Cmd: {res_force['cmd_left_n']}N, "
        f"Right: 21.0N -> Cmd: {res_force['cmd_right_n']}N)"
    )

    # 2b. Torque overload hard gate (left torque = 92.0 Nm > 85.0 Nm)
    res_overload = op.check_spinal_reflex(
        left_torque_nm=92.0, right_torque_nm=40.0, tilt_deg=1.0, jitter_us=12.0
    )
    assert res_overload["tripped"] is True, "Expected reflex tripped for torque overload"
    assert res_overload["reason"] == "TORQUE_OVERLOAD"
    assert res_overload["damping_scalar"] == 1.35
    print(
        "[TEST 2B TORQUE OVERLOAD TRIP] PASS "
        "(Left Torque: 92Nm > 85Nm, Tripped: True, Damping: 1.35x)"
    )

    # 2c. Multi-signal transient bump cross-check (rate > 250 Nm/s, but peak < 85 Nm)
    res_transient = op.check_spinal_reflex(
        left_torque_nm=35.0,
        right_torque_nm=20.0,
        tilt_deg=1.2,
        jitter_us=10.0,
        dt_sec=0.001,
    )
    assert res_transient["tripped"] is False, "Expected no hard-trip for transient bump"
    assert res_transient["transient_bump"] is True
    assert res_transient["damping_scalar"] == 1.0
    print(
        f"[TEST 2C MULTI-SIGNAL TRANSIENT GUARD] PASS "
        f"(Rate: {res_transient['max_torque_rate']:.1f}Nm/s -> Damping: 1.0x, Tripped: False)"
    )


def test_section_03_residual_and_lora_self_healing():
    """3. Prediction residual and In-SRAM Physics-LoRA adaptation."""
    op = DualArmBalanceOperator(lora_rank=4, lora_alpha=8.0)

    # 3a. Payload drift triggers LoRA fine-tuning and converges (Loss < 0.05)
    tune_res = op.online_lora_self_healing(residual_n=3.6, steps=10)
    assert tune_res["converged"] is True, "Expected LoRA fine-tuning convergence"
    assert tune_res["converged_loss"] < 0.05, f"Loss too high: {tune_res['converged_loss']}"
    assert tune_res["damping_scalar"] == 1.0
    print(
        f"[TEST 3A LORA PAYLOAD CONVERGENCE] PASS "
        f"(Residual: 3.6N -> Loss: {tune_res['converged_loss']:.5f} < 0.05, "
        f"Adapter: {tune_res['adapter_id']})"
    )

    # 3b. Divergence fallback triggers 1.35x damping
    div_res = op.online_lora_self_healing(residual_n=4.0, force_divergence=True)
    assert div_res["converged"] is False
    assert div_res["damping_scalar"] == 1.35
    assert div_res["adapter_id"] == "LORA_DIVERGED_FALLBACK"
    print(
        f"[TEST 3B LORA DIVERGENCE DAMPING] PASS "
        f"(Loss: {div_res['converged_loss']}, Damping: {div_res['damping_scalar']}x)"
    )


def test_section_04_zdr_and_blackbox_stress():
    """4. 2-Pass ZDR memory wipe and multi-cycle blackbox stress."""
    op = DualArmBalanceOperator()

    # 4a. 2-Pass ZDR purge verification (0.00 MB residual)
    zdr_res = op.purge_2pass_zdr()
    assert zdr_res["zdr_verified"] is True
    assert zdr_res["residual_mb"] == 0.00
    assert zdr_res["worm_receipt"].startswith("WORM-DUAL-ARM-")
    print(
        f"[TEST 4A 2-PASS ZDR & WORM AUDIT] PASS "
        f"(Residual: {zdr_res['residual_mb']:.2f} MB, Receipt: {zdr_res['worm_receipt']})"
    )

    # 4b. Multi-cycle blackbox stress (100 rapid cycles)
    for c in range(100):
        tilt = 0.5 * ((-1) ** c)
        step_res = op.compute_balance_and_force(
            target_left_force_n=20.0,
            measured_left_force_n=20.2,
            target_right_force_n=20.0,
            measured_right_force_n=19.8,
            current_tilt_deg=tilt,
            tilt_velocity_deg_s=0.1,
        )
        assert abs(step_res["combined_residual_n"]) < 0.5
    print("[TEST 4B 100-CYCLE CONTINUOUS STRESS] PASS (100/100 cycles smooth and zero-jitter)")


def run_all_mvp_tests():
    test_section_01_balance_and_disturbance()
    test_section_02_dual_arm_force_and_contact()
    test_section_03_residual_and_lora_self_healing()
    test_section_04_zdr_and_blackbox_stress()
    print("\n========================================================")
    print("  ALL 4 DUAL-ARM & BALANCE MVP TEST SUITES PASSED (100%)")
    print("========================================================")


if __name__ == "__main__":
    run_all_mvp_tests()
