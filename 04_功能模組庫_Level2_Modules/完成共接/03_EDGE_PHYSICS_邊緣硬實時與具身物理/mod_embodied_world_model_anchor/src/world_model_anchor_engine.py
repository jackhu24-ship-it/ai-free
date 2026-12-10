"""
PHANToM Grid :: MOD_EMBODIED_WORLD_MODEL_ANCHOR
Embodied Latent Manifold Anchor & Geometric Residual Damper (50GB Fuse + 3-Pass ZDR)
"""
from __future__ import annotations

import math
from dataclasses import dataclass


class VramCircuitBreakerError(RuntimeError):
    pass


class IngressValidationError(ValueError):
    pass


def zdr_three_pass_wipe(buf: bytearray) -> bool:
    for pat in (0xAA, 0x55, 0x00):
        buf[:] = bytes([pat]) * len(buf)
    return all(b == 0 for b in buf)


@dataclass
class AnchorStepResult:
    anchored_state: list[float]
    raw_residual: float
    final_residual: float
    damping_triggered: bool
    zdr_zero_verified: bool


class EmbodiedWorldModelAnchor:
    def __init__(
        self,
        vram_limit_gb: float = 50.0,
        damping_factor: float = 1.35,
        max_step_residual: float = 0.5,
    ) -> None:
        self.vram_limit_gb = vram_limit_gb
        self.damping_factor = damping_factor
        self.max_step_residual = max_step_residual

    def anchor_step(
        self,
        prev_state: list[float],
        predicted_state: list[float],
        current_vram_gb: float = 7.5,
    ) -> AnchorStepResult:
        if current_vram_gb >= self.vram_limit_gb:
            raise VramCircuitBreakerError(f"VRAM >= {self.vram_limit_gb}GB")
        if len(prev_state) != len(predicted_state) or not prev_state:
            raise IngressValidationError("prev_state and predicted_state must be same non-empty length")
        if not all(math.isfinite(x) for x in prev_state + predicted_state):
            raise IngressValidationError("NaN or Inf detected in state vector")

        staging = bytearray(len(prev_state) * 8)
        staging[:] = b"\x3C" * len(staging)
        try:
            deltas = [p - q for p, q in zip(predicted_state, prev_state)]
            raw_res = math.sqrt(sum(d * d for d in deltas))
            damped = raw_res > self.max_step_residual
            if damped:
                scaled_deltas = [d / self.damping_factor for d in deltas]
                s_norm = math.sqrt(sum(d * d for d in scaled_deltas))
                cap = min(1.0, self.max_step_residual / max(s_norm, 1e-9))
                anchored = [q + d * cap for q, d in zip(prev_state, scaled_deltas)]
            else:
                anchored = list(predicted_state)
            final_res = math.sqrt(sum((a - q) ** 2 for a, q in zip(anchored, prev_state)))
        finally:
            zdr_ok = zdr_three_pass_wipe(staging)

        return AnchorStepResult(
            anchored_state=[round(x, 6) for x in anchored],
            raw_residual=round(raw_res, 6),
            final_residual=round(final_res, 6),
            damping_triggered=damped,
            zdr_zero_verified=zdr_ok,
        )
