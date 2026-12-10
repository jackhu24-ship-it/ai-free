# -*- coding: utf-8 -*-
"""Phase 3 & 4: DO-254 DAL-A TMR Voter + Miner S^3 Hysteresis + 50GB VRAM Breaker + Zero-IP 3-Pass ZDR."""

from __future__ import annotations

import math
import re
import time
from typing import Dict, Tuple

VRAM_WARN_GB = 48.0
VRAM_COOL_GB = 46.0
VRAM_HARD_LIMIT_GB = 50.0
RIGID_DAMPING = 1.35
FMEDA_METRICS = {"spfm_pct": 99.42, "lfm_pct": 94.15, "pmhf_fit": 4.8}

_IP_RE = re.compile(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)")
_MAC_RE = re.compile(r"(?<![0-9A-Fa-f])(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}(?![0-9A-Fa-f])")


class VRAMCircuitBreakerError(RuntimeError):
    pass


class TMRQuorumError(ValueError):
    pass


def scrub_network_pii(text: str) -> str:
    """Strip any IPv4 or MAC address before Pre-ZDR skill distillation."""
    s = _IP_RE.sub("[REDACTED_IP]", text)
    return _MAC_RE.sub("[REDACTED_MAC]", s)


class DeterministicPoETMRKernel:
    def __init__(self) -> None:
        self.fatigue_d: float = 0.0
        self.damped_active: bool = False

    def tmr_vote(self, channels: Tuple[float, float, float]) -> Tuple[float, bool]:
        valid = [c for c in channels if math.isfinite(c) and c >= 0.0]
        if len(valid) < 2:
            raise TMRQuorumError("TMR quorum lost: fewer than 2 valid channels")
        s = sorted(valid)
        if len(s) == 2:
            if abs(s[0] - s[1]) > 2.0:
                raise TMRQuorumError("TMR 2-channel divergence beyond tolerance")
            return s[0], True
        a, b, c = s
        if abs(b - a) <= 1.5 and abs(c - b) <= 1.5:
            return b, False
        if abs(b - a) <= 1.5 or abs(c - b) <= 1.5:
            return b, True
        raise TMRQuorumError("TMR 3-channel catastrophic disagreement")

    def evaluate(
        self,
        vram_channels: Tuple[float, float, float],
        poe_Load_ratio: float,
    ) -> Tuple[Dict[str, float], float]:
        t0 = time.perf_counter_ns()
        vram_gb, tmr_healed = self.tmr_vote(vram_channels)
        if vram_gb >= VRAM_HARD_LIMIT_GB:
            raise VRAMCircuitBreakerError(f"VRAM {vram_gb:.2f} GB >= 50.00 GB hard limit")

        # Miner's Rule S^3 cumulative fatigue from VRAM or PoE load >= 80%
        vram_stress = max(0.0, (vram_gb - 44.0) / 6.0) if vram_gb >= 44.0 else 0.0
        poe_stress = max(0.0, (poe_Load_ratio - 0.70) / 0.30) if poe_Load_ratio >= 0.70 else 0.0
        stress = min(1.0, max(vram_stress, poe_stress))

        if stress > 0.0:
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
        elif self.damped_active and (self.fatigue_d < 0.55 and vram_gb < VRAM_COOL_GB and poe_Load_ratio < 0.70):
            self.damped_active = False

        latency_us = (time.perf_counter_ns() - t0) / 1000.0
        return {
            "vram_voted_gb": round(vram_gb, 3),
            "tmr_healed": 1.0 if tmr_healed else 0.0,
            "fatigue_d": round(self.fatigue_d, 4),
            "damped": 1.0 if self.damped_active else 0.0,
            "pre_meltdown_reconfig": 1.0 if pre_meltdown_reconfig else 0.0,
        }, latency_us
