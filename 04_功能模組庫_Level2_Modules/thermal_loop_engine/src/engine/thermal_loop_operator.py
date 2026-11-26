import hashlib
from typing import Tuple


class ThermalLoopOperator:
    """Foster RC Thermal Network Engine."""

    def __init__(self, r_th: float = 0.15, c_th: float = 120.0, max_tj: float = 105.0):
        self.r_th = r_th
        self.c_th = c_th
        self.max_tj = max_tj
        self.junction_temp_c = 40.0

    def evaluate_thermal_step(self, power_loss_w: float, ambient_c: float = 30.0, dt_s: float = 0.01) -> Tuple[float, int, bool]:
        temp_diff = self.junction_temp_c - ambient_c
        heat_dissipated = temp_diff / self.r_th
        d_temp = (power_loss_w - heat_dissipated) / self.c_th * dt_s
        self.junction_temp_c += d_temp

        if self.junction_temp_c > self.max_tj:
            pump_pwm = 100
            over_temp = True
        elif self.junction_temp_c > 75.0:
            pump_pwm = 75
            over_temp = False
        else:
            pump_pwm = 30
            over_temp = False

        return round(self.junction_temp_c, 2), pump_pwm, over_temp

    def purge_zdr(self, size_kb: int = 32) -> bool:
        buf = bytearray(b'\xAA' * (size_kb * 1024))
        for i in range(len(buf)):
            buf[i] = 0x00
        del buf
        return True
