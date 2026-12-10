# -*- coding: utf-8 -*-
"""Track B1: Local-First Compute Router, 33%/66% Cross-CLI Critic & Anti-Spin Guard."""
from typing import Dict

VRAM_HARD_LIMIT_GB = 50.0
MAX_RETRIES = 3


class VRAMCircuitBreakerError(RuntimeError):
    pass


class AntiSpinLimitError(RuntimeError):
    pass


class SwarmRouter:
    def route_and_audit(
        self, vram_gb: float, complexity: float, retry_count: int, checkpoint_pct: int
    ) -> Dict[str, object]:
        if vram_gb < 0.0:
            raise ValueError("NEGATIVE_VRAM_SPOOF_DETECTED")
        if vram_gb >= VRAM_HARD_LIMIT_GB:
            raise VRAMCircuitBreakerError(f"VRAM_TRIP: {vram_gb:.2f} GB >= 50.00 GB")
        if retry_count > MAX_RETRIES:
            raise AntiSpinLimitError(f"ANTI_SPIN_TRIP: retries {retry_count} > {MAX_RETRIES}")

        target = "CLOUD_ARCHITECT_ESCALATION" if complexity >= 0.75 else "LOCAL_RUST_OLLAMA_WORKER"
        critic_triggered = checkpoint_pct in (33, 66)
        return {
            "route_target": target,
            "critic_33_66_triggered": critic_triggered,
            "vram_gb": vram_gb,
        }
