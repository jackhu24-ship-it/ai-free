"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / BOB CORE REPO
 MODULE       : hybrid_governor.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-02 00:25:24 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:54f8d8e43d679038... [VERIFIED]
==============================================================================
"""

"""
hybrid_governor.py — Dynamic 4-Tier Thermal Annealing & P99 Backpressure Scheduler
PHANTOM GRID · Sovereign Core Dimension 2: Resilience
Pure Python standard library only. No third-party dependencies.
"""

from __future__ import annotations

import math
from collections import deque
from typing import Deque


# ---------------------------------------------------------------------------
# Tier constants
# ---------------------------------------------------------------------------

class Tier:
    TIER_0_CLOUD        = "TIER_0_CLOUD"        # Full frontier cloud inference
    TIER_1_LOCAL_SLM    = "TIER_1_LOCAL_SLM"    # Local Ollama / SLM 7B
    TIER_2_TINY_EDGE    = "TIER_2_TINY_EDGE"    # Edge mini-SLM 0.5B
    TIER_3_PURE_RULE    = "TIER_3_PURE_RULE"    # Deterministic FSM rules only


# ---------------------------------------------------------------------------
# Governor
# ---------------------------------------------------------------------------

class HybridTaskGovernor:
    """
    Dynamic 4-Tier Thermal Annealing & P99 Backpressure Scheduler.

    Parameters
    ----------
    sliding_window_size : int
        Number of recent samples kept for P99 latency calculation. Default 20.
    temp_threshold_c : float
        Base temperature threshold (°C) for tier evaluation. Default 75.0.
    latency_p99_limit_ms : float
        P99 latency limit (ms) at TIER_0. Default 500.0.
    """

    def __init__(
        self,
        sliding_window_size: int = 20,
        temp_threshold_c: float = 75.0,
        latency_p99_limit_ms: float = 500.0,
    ) -> None:
        if sliding_window_size < 1:
            raise ValueError("sliding_window_size must be >= 1")
        self._window_size = sliding_window_size
        self._temp_threshold_c = temp_threshold_c
        self._latency_p99_limit_ms = latency_p99_limit_ms

        self._latency_window: Deque[float] = deque(maxlen=sliding_window_size)
        self._last_soc_temp: float = 0.0
        self._current_tier: str = Tier.TIER_0_CLOUD

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def record_metric(self, latency_ms: float, soc_temp_c: float) -> None:
        """Push a new observation into the sliding window and store latest SoC temp."""
        self._latency_window.append(latency_ms)
        self._last_soc_temp = soc_temp_c

    def evaluate_tier(self) -> str:
        """
        Evaluate the current operating tier based on sliding-window P99 latency
        and the most recently recorded SoC temperature.

        Demotion ladder (highest priority first):
          • soc_temp >= 85°C  OR  P99 > 1500 ms  →  TIER_3_PURE_RULE
          • soc_temp >= 75°C  OR  P99 >  800 ms  →  TIER_2_TINY_EDGE
          • P99 > 500 ms                          →  TIER_1_LOCAL_SLM
          • otherwise                             →  TIER_0_CLOUD
        """
        p99 = self.get_p99_latency()
        temp = self._last_soc_temp

        if temp >= 85.0 or p99 > 1500.0:
            self._current_tier = Tier.TIER_3_PURE_RULE
        elif temp >= 75.0 or p99 > 800.0:
            self._current_tier = Tier.TIER_2_TINY_EDGE
        elif p99 > 500.0:
            self._current_tier = Tier.TIER_1_LOCAL_SLM
        else:
            self._current_tier = Tier.TIER_0_CLOUD

        return self._current_tier

    def get_p99_latency(self) -> float:
        """
        Compute the P99 latency (ms) from the current sliding window.
        Returns 0.0 if no samples have been recorded yet.
        """
        if not self._latency_window:
            return 0.0
        sorted_samples = sorted(self._latency_window)
        n = len(sorted_samples)
        # Nearest-rank method
        rank = math.ceil(0.99 * n) - 1
        rank = max(0, min(rank, n - 1))
        return sorted_samples[rank]

    def get_current_tier(self) -> str:
        """Return the tier determined by the most recent evaluate_tier() call."""
        return self._current_tier
