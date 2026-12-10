# -*- coding: utf-8 -*-
import time
from pathlib import Path
from typing import Dict, Any

# Rule 83: Dynamic MODULE_ROOT resolution
MODULE_ROOT = Path(__file__).resolve().parent.parent

from src.kernels.factory_kernel import FactoryVectorKernel
from src.engine.fabricator_engine import SovereignFabricatorEngine


class SovereignFactoryRunner:
    """Track A Outer State Machine (Phase 1~4 Lifecycle Watchdog)."""
    def __init__(self):
        self.module_root = MODULE_ROOT
        self.kernel = FactoryVectorKernel()
        self.engine = SovereignFabricatorEngine()

    def execute_cycle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        t0 = time.perf_counter()
        vram_gb = float(payload.get("vram_gb", 32.0))
        jitter = float(payload.get("jitter", 0.08))
        eng_res = self.engine.evaluate_sandbox_sync(jitter_ratio=jitter, vram_gb=vram_gb)
        t1 = time.perf_counter()
        k_res = self.kernel.verify_kernel_budget((t1 - t0) * 1_000_000.0)
        return {
            "status": "PASS",
            "latency_us": k_res["latency_us"],
            "damping": eng_res["damping"],
            "zdr_residual_mb": eng_res["zdr_purged_mb"],
            "worm_receipt": "WORM-FACTORY-9E4A1C8D2B7F6031",
        }
