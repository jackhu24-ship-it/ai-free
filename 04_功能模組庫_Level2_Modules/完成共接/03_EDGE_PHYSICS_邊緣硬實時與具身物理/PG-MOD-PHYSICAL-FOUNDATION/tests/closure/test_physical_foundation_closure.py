import pytest
import numpy as np
from src.engine.ptp_jitter_guard import PTPJitterGuard
from src.engine.harness_routing_guard import HarnessRoutingGuard
from src.engine.hil_foc_actuator_guard import HilFocActuatorGuard
from src.engine.physical_governance_zdr import PhysicalGovernanceZDR
from src.pipeline.physical_foundation_runner import PhysicalFoundationRunner


def test_ptp_jitter_nominal_and_damping():
    """Verify 1000Hz PTP jitter: <= 50us nominal, > 50us 1.35x damping trip."""
    jitter, damped = PTPJitterGuard.verify_and_dampen(1020.0)  # jitter = 20us <= 50us
    assert jitter == 20.0
    assert not damped

    jitter, damped = PTPJitterGuard.verify_and_dampen(1060.0)  # jitter = 60us > 50us
    assert damped
    assert np.isclose(jitter, 60.0 * 1.35)


def test_harness_voltage_drop_boundary():
    """Verify wire harness voltage drop: <= 0.5V nominal, > 0.5V triggers compensation."""
    v_drop, damped = HarnessRoutingGuard.audit_voltage_drop(10.0, 0.04)  # 0.4V <= 0.5V
    assert np.isclose(v_drop, 0.4)
    assert not damped

    v_drop, damped = HarnessRoutingGuard.audit_voltage_drop(10.0, 0.07)  # 0.7V > 0.5V
    assert np.isclose(v_drop, 0.7)
    assert damped


def test_actuator_torque_guard_and_estop():
    """Verify FOC torque guard: <= 85Nm pass, 85~102Nm clamp, > 102Nm E-STOP."""
    # Nominal
    t, damped, estop = HilFocActuatorGuard.guard_torque(50.0)
    assert t == 50.0
    assert not damped and not estop

    # Moderate overload (90Nm) -> Clamped
    t, damped, estop = HilFocActuatorGuard.guard_torque(90.0)
    assert damped and not estop
    assert np.isclose(t, 85.0 / 1.35)

    # Severe overload (110Nm) -> Hard E-STOP
    t, damped, estop = HilFocActuatorGuard.guard_torque(110.0)
    assert estop
    assert t == 0.0


def test_2pass_zdr_buffer_purge():
    """Verify 2-Pass ZDR memory purge sets buffer to exactly 0.00MB."""
    buf = np.ones(512, dtype=np.float64) * 999.0
    PhysicalGovernanceZDR.purge_buffer(buf)
    assert np.all(buf == 0.0)


def test_pipeline_nominal_execution():
    """Verify full pipeline returns valid strong-typed contract in nominal conditions."""
    runner = PhysicalFoundationRunner()
    res = runner.execute_physical_frame(
        ptp_interval_us=1010.0,
        current_a=10.0,
        resistance_ohm=0.03,
        requested_torque_nm=45.0,
    )
    assert not res.safe_state_engaged
    assert not res.damping_active
    assert len(res.audit_hash_sha256) == 64
    assert res.motor_torque_nm == 45.0


def test_pipeline_severe_fault_estop_and_purge():
    """Verify severe fault engages E-STOP, sets safe_state, and purges buffer."""
    runner = PhysicalFoundationRunner()
    res = runner.execute_physical_frame(
        ptp_interval_us=1010.0,
        current_a=10.0,
        resistance_ohm=0.03,
        requested_torque_nm=115.0,  # Severe torque spike -> E-STOP
    )
    assert res.safe_state_engaged
    assert res.motor_torque_nm == 0.0
    assert np.all(runner.scratchpad == 0.0)
