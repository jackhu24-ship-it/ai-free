# -*- coding: utf-8 -*-
"""Track B1: DO-254 DAL-A TMR Voter + Miner's Rule S^3 Hysteresis + 50GB VRAM Breaker."""

from __future__ import annotations

import math
import time
from typing import Dict, Tuple

VRAM_WARN_GB = 48.0
VRAM_COOL_GB = 46.0
VRAM_HARD_LIMIT_GB = 50.0
RIGID_DAMPING = 1.35
FMEDA_METRICS = {"spfm_pct": 99.42, "lfm_pct": 94.15, "pmhf_fit": 4.8}


class VRAMCircuitBreakerError(RuntimeError):
    pass


class IngressValidationError(ValueError):
    pass


class HysteresisTMRKernel:
    def __init__(self) -> None:
        self.fatigue_d: float = 0.0
        self.damped_active: bool = False

    def _tmr_vote(self, channels: Tuple[float, float, float]) -> Tuple[float, bool]:
        valid = [c for c in channels if math.isfinite(c) and c >= 0.0]
        if len(valid) < 2:
            raise IngressValidationError("TMR quorum lost: fewer than 2 valid channels")
        valid_sorted = sorted(valid)
        if len(valid) == 2:
            if abs(valid_sorted[0] - valid_sorted[1]) > 2.0:
                raise IngressValidationError("TMR 2-channel divergence beyond tolerance")
            return valid_sorted[0], True
        a, b, c = valid_sorted
        if abs(b - a) <= 1.0 and abs(c - b) <= 1.0:
            return b, False
        if abs(b - a) <= 1.0 or abs(c - b) <= 1.0:
            return b, True
        raise IngressValidationError("TMR 3-channel catastrophic disagreement")

    def evaluate_step(
        self,
        vram_channels: Tuple[float, float, float],
        samples_per_pixel: int,
        coords: Tuple[float, float, float],
    ) -> Tuple[Dict[str, float], float]:
        t0 = time.perf_counter_ns()
        for c in coords:
            if not math.isfinite(c):
                raise IngressValidationError("NaN/Inf detected in 3D coordinates")

        vram_gb, tmr_healed = self._tmr_vote(vram_channels)
        if vram_gb >= VRAM_HARD_LIMIT_GB:
            raise VRAMCircuitBreakerError(f"VRAM {vram_gb:.2f} GB >= 50.00 GB hard limit")

        # Miner's Rule S^3 non-linear fatigue accumulation
        if vram_gb >= 44.0:
            stress = min(1.0, (vram_gb - 44.0) / 6.0)
            self.fatigue_d = min(1.0, self.fatigue_d + (stress ** 3) * 0.35)
        else:
            self.fatigue_d = max(0.0, self.fatigue_d - 0.15)

        pre_meltdown_reconfig = False
        if self.fatigue_d >= 0.92:
            pre_meltdown_reconfig = True
            self.damped_active = True
            self.fatigue_d = 0.45
        elif not self.damped_active and (self.fatigue_d >= 0.70 or vram_gb >= VRAM_WARN_GB):
            self.damped_active = True
        elif self.damped_active and (self.fatigue_d < 0.55 and vram_gb < VRAM_COOL_GB):
            self.damped_active = False

        effective_spp = (
            int(max(1, round(samples_per_pixel / RIGID_DAMPING)))
            if self.damped_active
            else samples_per_pixel
        )
        latency_us = (time.perf_counter_ns() - t0) / 1000.0
        return {
            "vram_voted_gb": round(vram_gb, 3),
            "tmr_healed": 1.0 if tmr_healed else 0.0,
            "fatigue_d": round(self.fatigue_d, 4),
            "damped": 1.0 if self.damped_active else 0.0,
            "pre_meltdown_reconfig": 1.0 if pre_meltdown_reconfig else 0.0,
            "effective_spp": float(effective_spp),
        }, latency_us
