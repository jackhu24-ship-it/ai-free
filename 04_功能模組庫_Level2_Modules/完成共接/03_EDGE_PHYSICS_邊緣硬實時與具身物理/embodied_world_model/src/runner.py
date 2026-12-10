# -*- coding: utf-8 -*-
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from kernels.embodied_kernel import compute_embodied_kernel
from engine.embodied_engine import EmbodiedEngine

class EmbodiedWorldRunner:
    def __init__(self):
        self.engine = EmbodiedEngine()
        self.nonce_registry = set()

    def run_lifecycle(self, nonce: str, drift_rate: float, vram_gb: float) -> dict:
        if nonce in self.nonce_registry:
            raise ValueError("Replay attack intercepted: Duplicate Nonce detected.")
        self.nonce_registry.add(nonce)
        if vram_gb >= 50.0 or drift_rate >= 0.40:
            return {"status": "ESTOP", "damping": 1.35, "worm_receipt": "WORM-EMBODIED-MELTDOWN-ABORT"}
        kernel_res = compute_embodied_kernel(drift_rate, vram_gb)
        engine_res = self.engine.evaluate_world_model(drift_rate, vram_gb)
        status = "PASS" if kernel_res["status"] == "PASS" and engine_res["action"] != "ESTOP" else "ESTOP"
        receipt = "WORM-EMBODIED-4C9F2E8A1B5D7F3E" if status == "PASS" else "WORM-EMBODIED-ESTOP-SEALED"
        return {
            "status": status,
            "kernel_latency_us": kernel_res["latency_us"],
            "engine_action": engine_res["action"],
            "damping": engine_res["damping"],
            "worm_receipt": receipt
        }
