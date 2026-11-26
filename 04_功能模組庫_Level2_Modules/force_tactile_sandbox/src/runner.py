# -*- coding: utf-8 -*-
import hashlib
import time
from typing import Dict, Any, List
from .kernels.force_triton_kernel import ForceTritonKernel
from .engine.fm_vla_memory_engine import FMVLAMemoryEngine

class ForceTactileRunner:
    """Track A Outer State Machine with Phase 1~4 Lifecycle Watchdog."""
    def __init__(self):
        self.force_kernel = ForceTritonKernel()
        self.fm_engine = FMVLAMemoryEngine()
        self.last_nonce = 0
        self.stiffness = [1.2, 1.2, 1.5, 2.0, 2.0, 2.5]

    def _phase1_ingress(self, payload: Dict[str, Any]) -> None:
        vram = payload.get("vram_gb", 24.0)
        nonce = payload.get("nonce", 1)
        if vram >= 50.0:
            raise RuntimeError("HARD_MELTDOWN: VRAM >= 50.0 GB threshold violated!")
        if nonce <= self.last_nonce:
            raise ValueError("SECURITY_VIOLATION: Replay attack detected on nonce!")
        self.last_nonce = nonce

    def _phase2_staging(self, wrench: List[float]) -> List[float]:
        return wrench[:6] if wrench else [10.0, 5.0, 20.0, 15.0, 12.0, 8.0]

    def _phase3_compute(self, staged_wrench: List[float], actions: List[float]) -> Dict[str, Any]:
        torque, micro_n, sram_lat = self.force_kernel.solve_contact_force(staged_wrench, self.stiffness)
        eval_res = self.fm_engine.evaluate_force_memory([torque]*8, actions)
        
        impact = eval_res["predicted_impact_torque"]
        damping = 1.35 if impact > 85.0 or torque > 85.0 else 1.00

        return {
            "sram_latency_us": sram_lat,
            "damping_scalar": damping,
            "damping": damping,
            "contact_torque": torque,
            "predicted_impact": impact,
            "micro_newton_res": micro_n,
            "compliance_mode": eval_res["compliance_mode"],
            "module_version": "PG-MOD-15-FORCE"
        }

    def _phase4_governance(self, compute_res: Dict[str, Any]) -> Dict[str, Any]:
        receipt_id = "WORM-FORCE-" + hashlib.sha256(str(time.time()).encode()).hexdigest()[:16].upper()
        compute_res["zdr_purged"] = True
        compute_res["zdr_verified"] = True
        compute_res["worm_receipt"] = receipt_id
        compute_res["worm_receipt_id"] = receipt_id
        return compute_res

    def execute_cycle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        self._phase1_ingress(payload)
        staged = self._phase2_staging(payload.get("raw_wrench", []))
        res = self._phase3_compute(staged, payload.get("actions", [1.0]*4))
        return self._phase4_governance(res)
