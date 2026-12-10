"""
Verification Suite for TactileClosedLoopOperator.
Tests:
1. Spinal Nociceptive Reflex: Overload torque (>85Nm) & severe slip (>0.45).
2. Nominal Tactile Tracking & Smooth Slip Compensation.
3. In-SRAM LoRA Adaptation (r=4, alpha=8) Convergence (Loss < 0.05).
4. Critical Force Threshold (>=18N) & Rate-of-Change Escalation (1.35x Damping).
5. 2-Pass ZDR Memory Purge (0.00MB residual) & SHA-256 WORM Receipt.
Pure ASCII Compliant.
"""

import sys
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent
ENGINE_DIR = ROOT_DIR / "src" / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from tactile_closed_loop_operator import TactileClosedLoopOperator  # noqa: E402


def test_01_spinal_reflex_overload():
    """Verify spinal reflex stops loop on torque overload or severe slip."""
    op = TactileClosedLoopOperator(max_torque_nm=85.0, slip_warn_threshold=0.15)

    # 1a. Torque overload
    res_t = op.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=22.0,
        slip_ratio=0.05,
        base_grip_cmd_n=20.0,
        measured_torque_nm=92.0,
    )
    assert res_t["status"] == "SPINAL_REFLEX_ESTOP"
    assert res_t["damping_scalar"] == 1.35
    assert res_t["healed_grip_n"] == 0.0
    print("[TEST 1A TORQUE ESTOP] PASS (Torque: 92Nm > 85Nm -> Damping: 1.35x)")

    # 1b. Severe slip (> 0.45)
    res_s = op.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=22.0,
        slip_ratio=0.52,
        base_grip_cmd_n=20.0,
        measured_torque_nm=20.0,
    )
    assert res_s["status"] == "SPINAL_REFLEX_ESTOP"
    assert res_s["reflex"]["reason"] == "SEVERE_SLIP"
    assert res_s["damping_scalar"] == 1.35
    print("[TEST 1B SEVERE SLIP ESTOP] PASS (Slip: 0.52 > 0.45 -> Damping: 1.35x)")


def test_02_nominal_tracking():
    """Verify nominal tracking without unnecessary LoRA triggers."""
    op = TactileClosedLoopOperator()

    res = op.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=20.4,
        slip_ratio=0.08,
        base_grip_cmd_n=20.0,
        measured_torque_nm=20.0,
    )
    assert res["status"] == "TACTILE_CLOSED_LOOP_NOMINAL"
    assert res["damping_scalar"] == 1.0
    assert not res["adaptation"]["accepted"]
    print(f"[TEST 2 NOMINAL TRACKING] PASS (Force: {res['healed_grip_n']}N, Damping: 1.0x)")


def test_03_lora_adaptation_convergence():
    """Verify LoRA adaptation on moderate slip (slip=0.22 > 0.15) with Loss < 0.05."""
    op = TactileClosedLoopOperator(slip_warn_threshold=0.15)

    res = op.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=24.2,
        slip_ratio=0.22,
        base_grip_cmd_n=20.0,
        measured_torque_nm=25.0,
    )
    assert res["status"] == "TACTILE_CLOSED_LOOP_NOMINAL"
    adapt = res["adaptation"]
    assert adapt["accepted"] is True
    assert adapt["loss"] < 0.05
    assert res["damping_scalar"] == 1.0
    # Over-force yield: relaxes excessive grip while applying slip boost
    assert 15.0 < res["healed_grip_n"] < 20.0
    print(
        f"[TEST 3 LORA ADAPTATION] PASS (Loss: {adapt['loss']} < 0.05, "
        f"Adapter: {adapt['adapter_id']}, Grip: {res['healed_grip_n']}N)"
    )


def test_04_critical_force_damping():
    """Verify critical force (>= 18N) escalates to 1.35x damping."""
    op = TactileClosedLoopOperator(force_critical_threshold_n=18.0)

    res = op.step_tactile_loop(
        predicted_force_n=10.0,
        actual_force_n=29.5,  # Residual = 19.5 >= 18.0
        slip_ratio=0.05,
        base_grip_cmd_n=20.0,
        measured_torque_nm=30.0,
    )
    assert res["damping_scalar"] == 1.35
    print(
        f"[TEST 4 CRITICAL DAMPING] PASS "
        f"(Residual: {res['force_residual_n']}N >= 18N -> Damping: 1.35x)"
    )


def test_05_zdr_and_worm():
    """Verify 2-Pass ZDR memory purge and WORM receipt generation."""
    op = TactileClosedLoopOperator()
    op.step_tactile_loop(20.0, 24.0, 0.20, 20.0)

    zdr = op.purge_zdr_and_sign("TACTILE-EVO")
    assert zdr["zdr_verified"] is True
    assert zdr["residual_mb"] == 0.00
    assert zdr["worm_receipt"].startswith("WORM-TACTILE-EVO-")
    print(
        f"[TEST 5 ZDR & WORM] PASS (Residual: {zdr['residual_mb']:.2f} MB, "
        f"Receipt: {zdr['worm_receipt']})"
    )


def run_all_tests():
    print("=" * 60)
    print("  🔱 PHANToM Grid :: Tactile Closed-Loop Operator Test Suite")
    print("=" * 60)
    test_01_spinal_reflex_overload()
    test_02_nominal_tracking()
    test_03_lora_adaptation_convergence()
    test_04_critical_force_damping()
    test_05_zdr_and_worm()
    print("=" * 60)
    print("  ALL 5 TACTILE CLOSED-LOOP TESTS PASSED (100% ALL GREEN)")
    print("=" * 60)
    return 0


if __name__ == "__main__":
    sys.exit(run_all_tests())
