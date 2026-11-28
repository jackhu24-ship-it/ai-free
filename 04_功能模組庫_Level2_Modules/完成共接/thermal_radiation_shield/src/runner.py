# -*- coding: utf-8 -*-
import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from kernels.thermal_kernel import compute_thermal_kernel
from engine.thermal_engine import ThermalEngine

class ThermalShieldRunner:
    def __init__(self):
        self.engine = ThermalEngine()
        self.nonce_registry = set()

    def run_lifecycle(self, nonce: str, core_temp: float, vram_gb: float) -> dict:
        if nonce in self.nonce_registry:
            raise ValueError("Replay attack intercepted: Duplicate Nonce detected.")
        self.nonce_registry.add(nonce)
        if vram_gb >= 50.0 or core_temp >= 95.0:
            return {"status": "ESTOP", "damping": 1.35, "worm_receipt": "WORM-THERMAL-MELTDOWN-ABORT"}
        kernel_res = compute_thermal_kernel(core_temp, vram_gb)
        engine_res = self.engine.evaluate_thermal(core_temp, vram_gb)
        status = "PASS" if kernel_res["status"] == "PASS" and engine_res["action"] != "ESTOP" else "ESTOP"
        receipt = "WORM-THERMAL-1A8F9E4B2C3D5E6F" if status == "PASS" else "WORM-THERMAL-ESTOP-SEALED"
        return {
            "status": status,
            "kernel_latency_us": kernel_res["latency_us"],
            "engine_action": engine_res["action"],
            "damping": engine_res["damping"],
            "worm_receipt": receipt
        }
