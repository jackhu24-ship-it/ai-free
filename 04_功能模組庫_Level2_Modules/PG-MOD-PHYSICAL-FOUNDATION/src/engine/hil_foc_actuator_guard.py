from typing import Tuple


class MotorOverloadException(Exception):
    """Exception raised when motor torque violates ASIL-D mechanical limit."""
    pass


class HilFocActuatorGuard:
    """Phase 3: KiCad HIL loop & PMSM motor FOC torque safety gate."""

    MAX_TORQUE_NM = 85.0
    DAMPING_FACTOR = 1.35

    @classmethod
    def guard_torque(cls, requested_torque_nm: float) -> Tuple[float, bool, bool]:
        """Returns: (clamped_torque, is_damped, trigger_estop)."""
        if requested_torque_nm > cls.MAX_TORQUE_NM * 1.2:
            # Severe overload (> 102Nm) -> ASIL-D Hard E-STOP
            return 0.0, False, True
        elif requested_torque_nm > cls.MAX_TORQUE_NM:
            # Moderate overload -> 1.35x damping clamp
            clamped = cls.MAX_TORQUE_NM / cls.DAMPING_FACTOR
            return clamped, True, False
        return requested_torque_nm, False, False
