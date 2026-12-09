# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-103-SOVEREIGN-APEX-LEARNER
Track B2: Hysteresis Sub-Threshold Fatigue Accumulator and Pre-Meltdown Phase-Shift Controller.
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FatigueTelemetry:
    cumulative_damage: float
    regime: str
    require_damping: bool
    phase_shift_downshift: bool


class HysteresisFatigueController:
    """Tracks cumulative Miner-style S-cubed sub-threshold fatigue with a hysteresis band."""

    WARN_HIGH = 0.75
    RECOVER_LOW = 0.55
    DOWNSHIFT_LIMIT = 0.90

    def __init__(self) -> None:
        self.damage = 0.0
        self.in_hysteresis_damped = False

    def update_and_evaluate(self, load_ratio: float, recovery_tick: bool = False) -> FatigueTelemetry:
        clamped = max(0.0, min(1.5, load_ratio))
        if recovery_tick:
            self.damage = max(0.0, self.damage - 0.12)
        else:
            self.damage = min(1.0, self.damage + 0.05 * (clamped ** 3))

        if self.damage >= self.WARN_HIGH:
            self.in_hysteresis_damped = True
        elif self.damage <= self.RECOVER_LOW:
            self.in_hysteresis_damped = False

        downshift = self.damage >= self.DOWNSHIFT_LIMIT
        if downshift:
            regime = "PHASE_SHIFT_SAFE_DOWNSHIFT"
        elif self.in_hysteresis_damped:
            regime = "HYSTERESIS_DAMPED_1_35X"
        else:
            regime = "NOMINAL_92PCT"

        return FatigueTelemetry(
            cumulative_damage=round(self.damage, 4),
            regime=regime,
            require_damping=self.in_hysteresis_damped or downshift,
            phase_shift_downshift=downshift,
        )
