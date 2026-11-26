from dataclasses import dataclass
from typing import Tuple
import numpy as np


@dataclass(frozen=True)
class PhysicalStateVectorStruct:
    """Strong-typed immutable physical contract struct passed to upper brains."""
    timestamp_ptp_ns: int
    jitter_us: float
    imu_6dof_accel: Tuple[float, float, float]
    imu_6dof_gyro: Tuple[float, float, float]
    harness_voltage_drop_v: float
    motor_torque_nm: float
    motor_temp_c: float
    safe_state_engaged: bool
    damping_active: bool
    audit_hash_sha256: str
