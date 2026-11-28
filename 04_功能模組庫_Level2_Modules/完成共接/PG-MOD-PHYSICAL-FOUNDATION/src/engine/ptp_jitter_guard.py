from typing import Tuple
import numpy as np


class PhysicalPTPJitterException(Exception):
    """Exception raised when clock jitter exceeds ASIL-D boundaries."""
    pass


class PTPJitterGuard:
    """Phase 1: 1000Hz PTP stream clock jitter monitor & 1.35x temporal damping."""

    MAX_JITTER_US = 50.0
    DAMPING_FACTOR = 1.35

    @classmethod
    def verify_and_dampen(cls, sample_interval_us: float) -> Tuple[float, bool]:
        jitter = abs(sample_interval_us - 1000.0)  # Nominal 1000us (1000Hz)
        if jitter > cls.MAX_JITTER_US:
            damped_jitter = jitter * cls.DAMPING_FACTOR
            return damped_jitter, True
        return jitter, False
