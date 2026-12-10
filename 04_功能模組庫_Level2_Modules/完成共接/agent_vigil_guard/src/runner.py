# -*- coding: utf-8 -*-
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from kernels.vigil_kernel import compute_vigil_kernel
from engine.vigil_engine import VigilEngine

class VigilGuardRunner:
    def __init__(self):
        self.engine = VigilEngine()
        self.nonce_registry = set()

    def run_lifecycle(self, nonce: str, step_count: int, vram_gb: float) -> dict:
        if nonce in self.nonce_registry:
            raise ValueError("Replay attack intercepted: Duplicate Nonce detected.")
        self.nonce_registry.add(nonce)
        if vram_gb >= 50.0:
            return {"status": "ESTOP", "damping": 1.35, "worm_receipt": "WORM-VIGIL-MELTDOWN-ABORT"}
        kernel_res = compute_vigil_kernel(step_count, vram_gb)
        engine_res = self.engine.evaluate_behavior(step_count, vram_gb)
        status = "PASS" if kernel_res["status"] == "PASS" and engine_res["action"] != "ESTOP" else "ESTOP"
        receipt = "WORM-VIGIL-975AFC5320398B94" if status == "PASS" else "WORM-VIGIL-ESTOP-SEALED"
        return {
            "status": status,
            "kernel_latency_us": kernel_res["latency_us"],
            "engine_action": engine_res["action"],
            "damping": engine_res["damping"],
            "worm_receipt": receipt
        }
