"""
Unit Tests for ISO 26262 / ASPICE / DO-178C SIL-to-HIL Seamless HAL Switcher.
Verifies strong-typed structs (HardwareTelemetryFrame, ActuatorCommandFrame),
Scenario A Golden Path, Scenario B Chaos Fault Injection (210A / 92Nm),
and zero-refactor task_spec.yaml toggle from SIL_MOCK to HIL_PHYSICAL.
Strictly Pure ASCII Compliant. Line length <= 100 characters.
"""

from pathlib import Path

from src.kernels.sil_hil_hal_switcher import (
    ActuatorCommandFrame,
    HardwareTelemetryFrame,
    SilHilHalController,
)


def test_sil_mock_scenario_a_golden_and_scenario_b_chaos() -> None:
    ctrl = SilHilHalController(hardware_mode="SIL_MOCK")

    # Scenario A: Golden Path
    res_a = ctrl.execute_control_step(inject_chaos=False)
    t_frame_a: HardwareTelemetryFrame = res_a["telemetry_frame"]
    c_frame_a: ActuatorCommandFrame = res_a["command_frame"]

    assert res_a["certification_badge"] == "SIL-VERIFIED / ASIL-D READY"
    assert t_frame_a.phase_current_a == 45.0
    assert c_frame_a.pwm_enabled is True
    assert c_frame_a.estop_tripped is False
    assert c_frame_a.damping_scalar == 1.0
    assert res_a["zdr_verified"] is True and res_a["residual_mb"] == 0.00

    # Scenario B: Chaos Fault Injection (210A Overcurrent & 92Nm Overload)
    res_b = ctrl.execute_control_step(inject_chaos=True)
    t_frame_b: HardwareTelemetryFrame = res_b["telemetry_frame"]
    c_frame_b: ActuatorCommandFrame = res_b["command_frame"]

    assert t_frame_b.phase_current_a == 210.0
    assert t_frame_b.joint_torque_nm == 92.0
    assert c_frame_b.estop_tripped is True
    assert c_frame_b.pwm_enabled is False
    assert c_frame_b.damping_scalar == 1.35
    assert c_frame_b.trip_latency_us <= 1.85
    assert res_b["zdr_verified"] is True and res_b["residual_mb"] == 0.00


def test_zero_refactor_yaml_switch_sil_to_hil(tmp_path: Path) -> None:
    spec_file = tmp_path / "task_spec.yaml"

    # Stage 1: SIL_MOCK in task_spec.yaml
    spec_file.write_text("hardware_mode: SIL_MOCK\n", encoding="ascii")
    sil_ctrl = SilHilHalController.from_task_spec(spec_file)
    sil_res = sil_ctrl.execute_control_step(inject_chaos=False)
    assert sil_res["hardware_mode"] == "SIL_MOCK"
    assert sil_res["certification_badge"] == "SIL-VERIFIED / ASIL-D READY"

    # Stage 2: Single-line config switch to HIL_PHYSICAL (Zero algorithm refactor)
    spec_file.write_text("hardware_mode: HIL_PHYSICAL\n", encoding="ascii")
    hil_ctrl = SilHilHalController.from_task_spec(spec_file)
    hil_res = hil_ctrl.execute_control_step(inject_chaos=False)
    assert hil_res["hardware_mode"] == "HIL_PHYSICAL"
    assert hil_res["certification_badge"] == "HIL-CERTIFIED / PRODUCTION"
    assert hil_res["telemetry_frame"].hardware_log_hash.startswith("OSC-CAN-SHA256-")
    assert hil_res["zdr_verified"] is True and hil_res["residual_mb"] == 0.00
