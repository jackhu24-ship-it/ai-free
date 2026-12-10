"""
PHANToM Grid :: MOD_TEST_TIME_COMPUTE_ROUTER
Adaptive Test-Time Compute Tree-Search Budget Router with 1.35x Damping & 3-Pass ZDR
"""
from __future__ import annotations

import math
from dataclasses import dataclass


class VramCircuitBreakerError(RuntimeError):
    pass


def zdr_three_pass_wipe(buf: bytearray) -> bool:
    for pat in (0xAA, 0x55, 0x00):
        buf[:] = bytes([pat]) * len(buf)
    return all(b == 0 for b in buf)


@dataclass
class RoutePlan:
    lane: str
    beam_width: int
    max_depth: int
    damped_budget_tokens: int
    entropy_score: float
    zdr_zero_verified: bool


class TestTimeComputeRouter:
    def __init__(
        self,
        vram_limit_gb: float = 50.0,
        damping_factor: float = 1.35,
        max_budget_tokens: int = 8192,
    ) -> None:
        self.vram_limit_gb = vram_limit_gb
        self.damping_factor = damping_factor
        self.max_budget_tokens = max_budget_tokens

    def estimate_entropy(self, task_text: str) -> float:
        if not task_text:
            return 0.0
        counts: dict[str, int] = {}
        for ch in task_text:
            counts[ch] = counts.get(ch, 0) + 1
        n = len(task_text)
        h = -sum((c / n) * math.log2(c / n) for c in counts.values())
        return min(1.0, h / 6.0)

    def route(
        self,
        task_text: str,
        complexity_hint: float,
        current_vram_gb: float = 6.0,
    ) -> RoutePlan:
        if current_vram_gb >= self.vram_limit_gb:
            raise VramCircuitBreakerError(f"VRAM >= {self.vram_limit_gb}GB")
        if not math.isfinite(complexity_hint):
            raise ValueError("complexity_hint must be finite")

        staging = bytearray(task_text.encode("utf-8"))
        try:
            ent = self.estimate_entropy(task_text)
            score = max(0.0, min(1.0, 0.5 * ent + 0.5 * max(0.0, min(1.0, complexity_hint))))
            if score < 0.35:
                lane, beam, depth, raw_budget = "FAST_PATH", 1, 1, 512
            elif score < 0.70:
                lane, beam, depth, raw_budget = "BALANCED_BEAM", 3, 3, 2048
            else:
                lane, beam, depth, raw_budget = "DEEP_MCTS", 6, 5, 6144
            # Apply 1.35x damping ceiling against runaway compute expansion
            damped = min(self.max_budget_tokens, int(round(raw_budget / self.damping_factor)))
        finally:
            zdr_ok = zdr_three_pass_wipe(staging)

        return RoutePlan(
            lane=lane,
            beam_width=beam,
            max_depth=depth,
            damped_budget_tokens=damped,
            entropy_score=round(ent, 4),
            zdr_zero_verified=zdr_ok,
        )
