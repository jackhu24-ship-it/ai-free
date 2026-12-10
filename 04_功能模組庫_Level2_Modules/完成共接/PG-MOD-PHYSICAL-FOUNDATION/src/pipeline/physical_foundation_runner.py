import time
import numpy as np
from ..contracts.physical_state_vector import PhysicalStateVectorStruct
from ..engine.ptp_jitter_guard import PTPJitterGuard
from ..engine.harness_routing_guard import HarnessRoutingGuard
from ..engine.hil_foc_actuator_guard import HilFocActuatorGuard
from ..engine.physical_governance_zdr import PhysicalGovernanceZDR


class PhysicalFoundationRunner:
    """Unified Level 2 Pipeline Runner for Physical Foundation Subsystem."""

    def __init__(self, buffer_size: int = 1024):
        self.buffer_size = buffer_size
        self.scratchpad = np.zeros(buffer_size, dtype=np.float64)

    def execute_physical_frame(
        self,
        ptp_interval_us: float,
        current_a: float,
        resistance_ohm: float,
        requested_torque_nm: float,
        imu_accel=(0.0, 0.0, 9.81),
        imu_gyro=(0.0, 0.0, 0.0),
        temp_c=45.0,
    ) -> PhysicalStateVectorStruct:
        # Staging into scratchpad
        self.scratchpad[0] = ptp_interval_us
        self.scratchpad[1] = current_a
        self.scratchpad[2] = resistance_ohm
        self.scratchpad[3] = requested_torque_nm

        # Phase 1: PTP Jitter
        jitter, jitter_damped = PTPJitterGuard.verify_and_dampen(ptp_interval_us)

        # Phase 2: Harness Voltage Drop
        v_drop, v_drop_damped = HarnessRoutingGuard.audit_voltage_drop(current_a, resistance_ohm)

        # Phase 3: Actuator FOC Torque
        safe_torque, torque_damped, trigger_estop = HilFocActuatorGuard.guard_torque(requested_torque_nm)

        any_damping = jitter_damped or v_drop_damped or torque_damped
        safe_state = trigger_estop

        if trigger_estop:
            # Phase 4: Immediate 2-Pass ZDR memory purge
            PhysicalGovernanceZDR.purge_buffer(self.scratchpad)

        state_dict = {
            "jitter": jitter,
            "v_drop": v_drop,
            "torque": safe_torque,
            "estop": safe_state,
            "damped": any_damping,
        }
        audit_hash = PhysicalGovernanceZDR.generate_worm_receipt(state_dict)

        return PhysicalStateVectorStruct(
            timestamp_ptp_ns=time.time_ns(),
            jitter_us=jitter,
            imu_6dof_accel=imu_accel,
            imu_6dof_gyro=imu_gyro,
            harness_voltage_drop_v=v_drop,
            motor_torque_nm=safe_torque,
            motor_temp_c=temp_c,
            safe_state_engaged=safe_state,
            damping_active=any_damping,
            audit_hash_sha256=audit_hash,
        )
