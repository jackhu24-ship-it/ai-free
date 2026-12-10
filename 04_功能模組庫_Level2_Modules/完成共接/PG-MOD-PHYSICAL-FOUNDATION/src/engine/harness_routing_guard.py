from typing import Tuple


class HarnessVoltageDropException(Exception):
    """Exception raised when wire harness voltage drop exceeds limit."""
    pass


class HarnessRoutingGuard:
    """Phase 2: Wire harness 3D routing & voltage drop integrity guard."""

    MAX_VOLTAGE_DROP_V = 0.5
    DAMPING_FACTOR = 1.35

    @classmethod
    def audit_voltage_drop(cls, current_a: float, resistance_ohm: float) -> Tuple[float, bool]:
        v_drop = current_a * resistance_ohm
        if v_drop > cls.MAX_VOLTAGE_DROP_V:
            # Apply 1.35x conductor compensation factor
            compensated_drop = cls.MAX_VOLTAGE_DROP_V / cls.DAMPING_FACTOR
            return v_drop, True
        return v_drop, False
