"""
PHANToM Grid :: MOD_PURE_RL_ADVERSARIAL_SWARM
Label-Free Group-Relative Policy Optimization (GRPO) Red/Blue Adversarial Trainer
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
class SwarmEpochReport:
    epochs: int
    initial_defense_rate: float
    final_defense_rate: float
    policy_weights: list[float]
    zdr_zero_verified: bool


class PureRlAdversarialSwarm:
    def __init__(
        self,
        vram_limit_gb: float = 50.0,
        damping_factor: float = 1.35,
        lr: float = 0.25,
        clip_eps: float = 0.2,
    ) -> None:
        self.vram_limit_gb = vram_limit_gb
        self.damping_factor = damping_factor
        self.lr = lr
        self.clip_eps = clip_eps

    def _defense_score(self, weights: list[float], attack: list[float]) -> float:
        margin = sum(w * a for w, a in zip(weights, attack))
        return 1.0 / (1.0 + math.exp(-margin))

    def train(
        self,
        attack_vectors: list[list[float]],
        epochs: int = 25,
        current_vram_gb: float = 8.0,
    ) -> SwarmEpochReport:
        if current_vram_gb >= self.vram_limit_gb:
            raise VramCircuitBreakerError(f"VRAM >= {self.vram_limit_gb}GB")
        if not attack_vectors or not attack_vectors[0]:
            raise ValueError("attack_vectors cannot be empty")

        dim = len(attack_vectors[0])
        weights = [0.05] * dim
        staging = bytearray(1024)
        staging[:] = b"\x5A" * len(staging)

        try:
            init_rate = sum(self._defense_score(weights, a) for a in attack_vectors) / len(attack_vectors)
            for _ in range(epochs):
                rewards = [self._defense_score(weights, a) for a in attack_vectors]
                mean_r = sum(rewards) / len(rewards)
                var_r = sum((r - mean_r) ** 2 for r in rewards) / len(rewards)
                std_r = math.sqrt(var_r) + 1e-6

                grad = [0.0] * dim
                for a, r in zip(attack_vectors, rewards):
                    # Positive push when under-defended + group-relative normalization
                    adv = (1.0 - r) + 0.25 * ((r - mean_r) / std_r)
                    for j in range(dim):
                        grad[j] += adv * a[j]
                for j in range(dim):
                    step = (self.lr / len(attack_vectors)) * grad[j] / self.damping_factor
                    step = max(-self.clip_eps, min(self.clip_eps, step))
                    weights[j] = max(-5.0, min(5.0, weights[j] + step))
            final_rate = sum(self._defense_score(weights, a) for a in attack_vectors) / len(attack_vectors)
        finally:
            zdr_ok = zdr_three_pass_wipe(staging)

        return SwarmEpochReport(
            epochs=epochs,
            initial_defense_rate=round(init_rate, 4),
            final_defense_rate=round(final_rate, 4),
            policy_weights=[round(w, 4) for w in weights],
            zdr_zero_verified=zdr_ok,
        )
