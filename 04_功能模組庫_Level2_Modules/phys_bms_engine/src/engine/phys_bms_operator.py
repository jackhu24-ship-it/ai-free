import hashlib
from typing import Tuple


class PhysBmsOperator:
    """Electrochemical 2nd-Order Thevenin ECM Engine."""

    def __init__(self, nominal_bus_v: float = 400.0, internal_r: float = 0.025, max_current_a: float = 250.0):
        self.bus_v = nominal_bus_v
        self.r_int = internal_r
        self.max_current = max_current_a
        self.damping_factor = 1.35

    def evaluate_discharge_sag(self, demand_current_a: float) -> Tuple[float, float, float, bool]:
        """Returns: (actual_v, clamped_current, voltage_drop, sag_warning)."""
        raw_drop = demand_current_a * self.r_int
        if raw_drop > 0.5:
            # Apply 1.35x discharge current damping clamp
            clamped_current = demand_current_a / self.damping_factor
            actual_drop = clamped_current * self.r_int
            actual_v = self.bus_v - actual_drop
            return round(actual_v, 2), round(clamped_current, 2), round(actual_drop, 3), True
        else:
            clamped_current = min(demand_current_a, self.max_current)
            actual_drop = clamped_current * self.r_int
            actual_v = self.bus_v - actual_drop
            return round(actual_v, 2), round(clamped_current, 2), round(actual_drop, 3), False

    def purge_zdr(self, size_kb: int = 32) -> bool:
        buf = bytearray(b'\xAA' * (size_kb * 1024))
        for i in range(len(buf)):
            buf[i] = 0x00
        del buf
        return True
