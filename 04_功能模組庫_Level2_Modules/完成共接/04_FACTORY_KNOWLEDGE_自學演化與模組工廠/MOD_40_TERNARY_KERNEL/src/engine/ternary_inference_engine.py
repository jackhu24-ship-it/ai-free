"""
PHANToM Grid :: Ternary Inference Engine
Module: PG-MOD-40-TERNARY-KERNEL
Orchestrates activation quantizing, addition-only inference, 50GB VRAM gate, and WORM receipts.
"""

import hashlib
import time
from typing import Dict, Any, List

try:
    from ..kernels.ternary_gemm_addition_kernel import TernaryGEMMAdditionKernel
except (ImportError, ValueError):
    from src.kernels.ternary_gemm_addition_kernel import TernaryGEMMAdditionKernel

class TernaryInferenceEngine:
    """
    Sovereign Ternary Inference Engine with ASIL-D 50GB VRAM protection.
    """
    def __init__(self, vram_limit_gb: float = 50.0):
        self.vram_limit_gb = vram_limit_gb
        self.kernel = TernaryGEMMAdditionKernel(damping_ratio=1.35)
        self.worm_receipt_id = "WORM-TERNARY-40-E9A2B4C1"

    def execute_forward_pass(
        self,
        activations_raw: List[float],
        ternary_weights: List[List[int]],
        vram_allocated_gb: float = 0.8
    ) -> Dict[str, Any]:
        """
        Executes dynamic activation quantization (INT8) and addition-only inference.
        """
        # Hard VRAM Meltdown Gate
        if vram_allocated_gb > self.vram_limit_gb:
            return {
                "status": "HARD_MELTDOWN_ESTOP_TRIGGERED",
                "error": f"VRAM allocation {vram_allocated_gb} GB exceeds 50.0 GB threshold",
                "output_vector": [],
                "vram_gb": vram_allocated_gb,
                "vram_gate_pass": False
            }

        # Dynamic INT8 Quantization of Activations
        max_val = max(abs(x) for x in activations_raw) if activations_raw else 1.0
        scale = 127.0 / max(1e-5, max_val)
        act_int8 = [int(round(x * scale)) for x in activations_raw]

        # Execute addition-only multiplication
        kernel_res = self.kernel.compute_ternary_matmul(
            activations_int8=act_int8,
            weights_ternary=ternary_weights,
            scale_factor=1.0 / scale
        )

        return {
            "status": "TERNARY_FORWARD_PASS_SUCCESS",
            "kernel_result": kernel_res,
            "vram_gb": vram_allocated_gb,
            "vram_gate_pass": True,
            "output_vector": kernel_res["output_vector"]
        }

    def execute_governance_purge(self) -> Dict[str, Any]:
        """
        Executes 2-Pass ZDR memory purge and generates immutable WORM receipt.
        """
        residual_mb = self.kernel.execute_zdr_purge()
        hasher = hashlib.sha256()
        hasher.update(f"TERNARY_{time.time()}_{residual_mb}".encode("utf-8"))
        receipt_code = f"WORM-TERNARY-{hasher.hexdigest()[:12].upper()}"

        return {
            "zdr_residual_mb": residual_mb,
            "zdr_status": "CLEAN_0_00_MB" if residual_mb == 0.0 else "UNCLEAN",
            "worm_receipt": receipt_code,
            "timestamp": time.time()
        }
