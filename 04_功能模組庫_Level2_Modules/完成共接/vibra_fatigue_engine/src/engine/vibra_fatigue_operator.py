from typing import Tuple


class VibraFatigueOperator:
    """Multi-Axis Vibration Notch & Fatigue Tracker."""

    def __init__(self, resonant_freq_hz: float = 125.0, window_hz: float = 5.0):
        self.resonant_freq = resonant_freq_hz
        self.window = window_hz
        self.accumulated_damage = 0.0

    def evaluate_vibration(self, current_freq_hz: float, raw_accel_g: float) -> Tuple[float, bool, float]:
        in_resonance = abs(current_freq_hz - self.resonant_freq) <= self.window
        if in_resonance:
            effective_accel = raw_accel_g * 0.25  # 75% attenuation
            # Accelerated fatigue accumulation during resonance
            self.accumulated_damage += (raw_accel_g ** 2) * 1.0e-5
        else:
            effective_accel = raw_accel_g
            self.accumulated_damage += (raw_accel_g ** 2) * 1.0e-6

        return round(effective_accel, 2), in_resonance, round(self.accumulated_damage, 6)

    def purge_zdr(self, size_kb: int = 32) -> bool:
        buf = bytearray(b'\xAA' * (size_kb * 1024))
        for i in range(len(buf)):
            buf[i] = 0x00
        del buf
        return True
