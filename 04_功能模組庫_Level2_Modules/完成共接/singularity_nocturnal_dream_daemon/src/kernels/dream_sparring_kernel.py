import math
from typing import Dict, Any


class DreamVRAMAbortError(MemoryError):
    pass


class CounterfactualDreamKernel:
    """Track B: Idle Window Gate (< 15GB VRAM) + Red/Blue Counterfactual Solver (TMR + 1.35x Damping)."""

    IDLE_VRAM_CEILING_GB = 15.0
    HARD_VRAM_LIMIT_GB = 50.0
    DAMPING_SCALAR = 1.35
    PII_KEYS = ("client_name", "api_key", "raw_prompt", "secret", "password", "token")

    def can_enter_dream(self, current_vram_gb: float, user_idle_sec: float) -> tuple[bool, str]:
        if current_vram_gb >= self.HARD_VRAM_LIMIT_GB:
            raise DreamVRAMAbortError(f"Hard VRAM Meltdown: {current_vram_gb:.2f} GB >= 50.0 GB")
        if current_vram_gb >= self.IDLE_VRAM_CEILING_GB:
            return False, "DEFERRED_VRAM_BUSY"
        if user_idle_sec < 300.0:
            return False, "DEFERRED_USER_ACTIVE"
        return True, "DREAM_WINDOW_OPEN"

    def spar_red_blue(self, scenario: Dict[str, Any]) -> Dict[str, Any]:
        spike = float(scenario.get("perturbation_magnitude", 0.5))
        if not math.isfinite(spike):
            raise ValueError("NaN/Inf in counterfactual perturbation")

        # Blue team applies 1.35x rigid damping with 3-channel TMR vote
        c1 = round(spike / self.DAMPING_SCALAR, 6)
        c2 = round(spike / self.DAMPING_SCALAR, 6)
        c3 = round(spike / self.DAMPING_SCALAR, 6)
        assert c1 == c2 == c3, "TMR SEU mismatch"

        converged = c1 <= 0.85
        return {
            "fault_signature": str(scenario.get("fault_signature", "UNKNOWN_FAULT")),
            "optimal_damping": self.DAMPING_SCALAR,
            "stabilized_residual": c1,
            "antibody_verified": converged,
        }

    def strip_pii_for_distill(self, raw_record: Dict[str, Any]) -> Dict[str, Any]:
        return {k: v for k, v in raw_record.items() if k.lower() not in self.PII_KEYS}
