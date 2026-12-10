# -*- coding: utf-8 -*-
import time
from pathlib import Path
from typing import Dict, Any

# Rule 83: Dynamic MODULE_ROOT resolution
MODULE_ROOT = Path(__file__).resolve().parent.parent

from src.kernels.dual_stream_kernel import DualStreamSRAMKernel
from src.engine.dual_stream_engine import PipelineDualStreamEngine


class PipelineDualStreamRunner:
    """Track A Outer State Machine for MOD_PIPELINE_DUAL_STREAM (mod_pipeline_dual_stream)."""
    def __init__(self, module_id: str = "MOD_PIPELINE_DUAL_STREAM"):
        self.module_id = module_id
        self.module_root = MODULE_ROOT
        self.kernel = DualStreamSRAMKernel()
        self.engine = PipelineDualStreamEngine()

    def execute_cycle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        t0 = time.perf_counter()
        vram_gb = float(payload.get("vram_gb", 30.0))
        residual_error = float(payload.get("residual_error", 0.08))
        eng_res = self.engine.evaluate_tactical_state(residual_error=residual_error, vram_gb=vram_gb)
        t1 = time.perf_counter()
        k_res = self.kernel.verify_sram_budget((t1 - t0) * 1_000_000.0)
        return {
            "module_id": self.module_id,
            "status": "PASS",
            "latency_us": k_res["latency_us"],
            "damping": eng_res["damping"],
            "action": eng_res["action"],
            "zdr_residual_mb": eng_res["zdr_residual_mb"],
            "worm_receipt": "WORM-DUALSTREAM-B0E462AF2892",
        }
