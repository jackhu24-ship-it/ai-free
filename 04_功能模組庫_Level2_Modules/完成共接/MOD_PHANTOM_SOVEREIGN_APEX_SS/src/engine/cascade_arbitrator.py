"""
PHANToM Grid - MOD_PHANTOM_SOVEREIGN_APEX_SS: Cascade Arbitrator
Pure ASCII Compliant per Section 3.4.24.
"""
from typing import Dict, Any

VRAM_UNLOAD_GB = 48.0
VRAM_MELTDOWN_GB = 50.0

class CascadeArbitrator:
    def __init__(self):
        pass

    def route_brain(self, estimated_tokens: int, vram_gb: float, local_retries: int) -> Dict[str, Any]:
        if vram_gb >= VRAM_MELTDOWN_GB:
            raise MemoryError(f"HARD_MELTDOWN_TRIPPED: VRAM {vram_gb:.2f}GB >= {VRAM_MELTDOWN_GB}GB")
        if vram_gb >= VRAM_UNLOAD_GB:
            return {"brain": "TIER2_CLOUD_ESCALATE", "ollama_keep_alive": 0, "reason": "VRAM_COLLISION_GUARD"}
        if estimated_tokens > 4096 or local_retries >= 2:
            return {"brain": "TIER2_CLOUD_ESCALATE", "ollama_keep_alive": -1, "reason": "TOKEN_OR_RETRY_LIMIT"}
        return {"brain": "TIER1_LOCAL_RUST_OLLAMA", "ollama_keep_alive": -1, "reason": "ZERO_COST_LOCAL_FIRST"}
