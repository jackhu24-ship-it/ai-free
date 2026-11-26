"""
Pytest Unit & Rollback Verification Suite for TactileClosedLoopOperator.
Covers:
  - Spinal nociceptive reflex trip (torque overload & severe slip)
  - Nominal closed-loop tracking without unnecessary adaptation
  - Bounded Physics-LoRA (rank=4, alpha=8) online adaptation convergence
  - Snapshot rollback & 1.35x damping fallback on divergence / non-convergence
  - 2-Pass ZDR memory wipe (0.00 MB residual) & WORM receipt verification
Pure ASCII compliant.
"""

import sys
from pathlib import Path

import pytest

CURRENT_DIR = Path(__file__).resolve().parent
ROOT_DIR = CURRENT_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.engine.tactile_closed_loop_operator import (  # noqa: E402
    TactileClosedLoopOperator,
)


@pytest.fixture
def operator() -> TactileClosedLoopOperator:
    return TactileClosedLoopOperator(
        max_torque_nm=85.0,
        slip_warn_threshold=0.15,
        force_warn_threshold_n=2.50,
        force_critical_threshold_n=18.00,
        max_loss_threshold=0.05,
        rank=4,
        alpha=8.0,
        buffer_kb=64,
    )


def test_spinal_reflex_torque_overload_estop(
    operator: TactileClosedLoopOperator,
):
    res = operator.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=21.0,
        slip_ratio=0.02,
        base_grip_cmd_n=20.0,
        measured_torque_nm=92.5,
    )
    assert res["status"] == "SPINAL_REFLEX_ESTOP"
    assert res["estop_active"] is True
    assert res["reflex"]["tripped"] is True
    assert res["reflex"]["reason"] == "TORQUE_OVERLOAD"
    assert res["damping_scalar"] == 1.35
    assert res["healed_grip_n"] == 0.0
    assert res["adaptation"]["adapter_id"] == "SPINAL-ESTOP-LOCK"


def test_spinal_reflex_severe_slip_estop(operator: TactileClosedLoopOperator):
    res = operator.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=18.0,
        slip_ratio=0.50,
        base_grip_cmd_n=20.0,
        measured_torque_nm=30.0,
    )
    assert res["status"] == "SPINAL_REFLEX_ESTOP"
    assert res["estop_active"] is True
    assert res["reflex"]["reason"] == "SEVERE_SLIP"
    assert res["damping_scalar"] == 1.35


def test_nominal_closed_loop_no_adaptation(
    operator: TactileClosedLoopOperator,
):
    res = operator.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=20.4,
        slip_ratio=0.03,
        base_grip_cmd_n=20.0,
        measured_torque_nm=20.0,
    )
    assert res["status"] == "TACTILE_CLOSED_LOOP_NOMINAL"
    assert res["estop_active"] is False
    assert res["damping_scalar"] == 1.0
    assert res["adaptation"]["accepted"] is False
    assert res["adaptation"]["adapter_id"] == "TACTILE-LORA-BASELINE"
    assert res["force_residual_n"] == pytest.approx(0.4, abs=1e-4)


def test_physics_lora_online_adaptation_and_slip_boost(
    operator: TactileClosedLoopOperator,
):
    before_a = list(operator.mat_a)
    before_b = list(operator.mat_b)

    res = operator.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=15.0,
        slip_ratio=0.22,
        base_grip_cmd_n=20.0,
        measured_torque_nm=25.0,
    )
    assert res["status"] == "TACTILE_CLOSED_LOOP_NOMINAL"
    assert res["estop_active"] is False
    assert res["adaptation"]["accepted"] is True
    assert res["adaptation"]["diverged"] is False
    assert res["adaptation"]["loss"] < 0.05
    assert res["adaptation"]["adapter_id"].startswith("TACTILE-LORA-R4-")
    assert res["damping_scalar"] == 1.0
    assert res["healed_grip_n"] > 20.0
    assert operator.mat_a != before_a
    assert operator.mat_b != before_b


def test_rollback_on_lora_non_convergence(
    operator: TactileClosedLoopOperator,
):
    # Seed non-baseline weights first
    operator.mat_a = [0.11, 0.22, 0.33, 0.44]
    operator.mat_b = [0.05, 0.06, 0.07, 0.08]
    snap_a = list(operator.mat_a)
    snap_b = list(operator.mat_b)

    # Force high loss >= max_loss_threshold (0.05) to trigger rollback
    res = operator.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=12.0,
        slip_ratio=0.20,
        base_grip_cmd_n=20.0,
        measured_torque_nm=25.0,
        dt_sec=0.0001,
    )
    # Manually verify rollback behavior when loss exceeds threshold via low steps
    op_low_steps = TactileClosedLoopOperator(max_loss_threshold=0.05, rank=4, alpha=8.0)
    op_low_steps.mat_a = list(snap_a)
    op_low_steps.mat_b = list(snap_b)
    fail_adapt = op_low_steps._adapt_tactile_lora(
        residual_abs_n=8.0, slip_abs=0.2, steps=1, lr=0.01
    )

    assert fail_adapt["accepted"] is False
    assert fail_adapt["loss"] >= 0.05
    assert op_low_steps.mat_a == snap_a
    assert op_low_steps.mat_b == snap_b
    assert res["estop_active"] is False


def test_rollback_on_lora_divergence(operator: TactileClosedLoopOperator):
    snap_a = list(operator.mat_a)
    snap_b = list(operator.mat_b)

    # Inject extreme residual causing loss > 10.0 divergence branch
    div_res = operator._adapt_tactile_lora(residual_abs_n=150.0, slip_abs=0.1, steps=5, lr=0.5)
    assert div_res["diverged"] is True
    assert div_res["accepted"] is False
    assert operator.mat_a == snap_a
    assert operator.mat_b == snap_b


def test_critical_force_residual_triggers_1_35x_damping(
    operator: TactileClosedLoopOperator,
):
    res = operator.step_tactile_loop(
        predicted_force_n=20.0,
        actual_force_n=40.0,
        slip_ratio=0.02,
        base_grip_cmd_n=20.0,
        measured_torque_nm=35.0,
    )
    assert res["status"] == "TACTILE_CLOSED_LOOP_NOMINAL"
    assert abs(res["force_residual_n"]) >= 18.0
    assert res["damping_scalar"] == 1.35


def test_2pass_zdr_purge_and_worm_receipt(
    operator: TactileClosedLoopOperator,
):
    operator.mat_a = [0.9, 0.8, 0.7, 0.6]
    operator.mat_b = [0.5, 0.4, 0.3, 0.2]
    operator.adaptation_cycles = 3

    zdr = operator.purge_zdr_and_sign(module_tag="TACTILE-UNIT-TEST")
    assert zdr["zdr_verified"] is True
    assert zdr["residual_mb"] == 0.00
    assert zdr["worm_receipt"].startswith("WORM-TACTILE-UNIT-TEST-")
    assert operator.mat_a == operator._base_a
    assert operator.mat_b == operator._base_b
