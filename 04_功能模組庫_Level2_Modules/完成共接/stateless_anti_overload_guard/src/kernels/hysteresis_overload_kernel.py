import math
import time


class VRAMMeltdownError(MemoryError):
    """Raised when VRAM exceeds the ASIL-D 50.0 GB hard limit."""
    pass


class HysteresisOverloadKernel:
    """Track B2: TMR Anti-SEU Voter + Chronic Fatigue Accumulator + 1.35x Rigid Damping."""

    VRAM_WARN_GB = 46.0
    VRAM_HARD_LIMIT_GB = 50.0
    MAX_LOOP_BEFORE_REBIRTH = 3
    DAMPING_SCALAR = 1.35

    def __init__(self) -> None:
        self.fatigue_score = 0.0

    def evaluate_load_once(self, vram_gb: float, retry_loop: int, raw_pressure: float) -> dict:
        if not (math.isfinite(vram_gb) and math.isfinite(raw_pressure)):
            raise ValueError("NaN or Inf detected in overload telemetry")
        if vram_gb >= self.VRAM_HARD_LIMIT_GB:
            raise VRAMMeltdownError(f"VRAM {vram_gb:.2f} GB >= 50.0 GB Hard Limit")

        sub_threshold = vram_gb >= self.VRAM_WARN_GB
        loop_exhausted = retry_loop >= self.MAX_LOOP_BEFORE_REBIRTH
        self.fatigue_score = round(self.fatigue_score * 0.6 + (0.45 if sub_threshold else 0.05) + (0.25 * retry_loop), 4)

        needs_damping = sub_threshold or loop_exhausted or (self.fatigue_score >= 0.85)
        needs_rebirth = loop_exhausted or (self.fatigue_score >= 1.10)
        stabilized_pressure = round(raw_pressure / self.DAMPING_SCALAR, 6) if needs_damping else round(raw_pressure, 6)

        return {
            "damping_applied": needs_damping,
            "damping_scalar": self.DAMPING_SCALAR if needs_damping else 1.0,
            "rebirth_triggered": needs_rebirth,
            "fatigue_score": self.fatigue_score,
            "stabilized_pressure": stabilized_pressure,
        }

    def tmr_vote_evaluate(self, vram_gb: float, retry_loop: int, raw_pressure: float) -> dict:
        """DO-254 DAL-A Triple Modular Redundancy (TMR) majority vote."""
        snap = self.fatigue_score
        r1 = self.evaluate_load_once(vram_gb, retry_loop, raw_pressure)
        self.fatigue_score = snap
        r2 = self.evaluate_load_once(vram_gb, retry_loop, raw_pressure)
        self.fatigue_score = snap
        r3 = self.evaluate_load_once(vram_gb, retry_loop, raw_pressure)
        if r1 == r2 or r1 == r3:
            return r1
        if r2 == r3:
            return r2
        raise RuntimeError("[DO-254 TMR FAULT] Triple modular disagreement")
