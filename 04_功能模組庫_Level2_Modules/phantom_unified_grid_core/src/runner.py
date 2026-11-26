# -*- coding: utf-8 -*-
"""
PHANToM Grid - Track A Four-Phase ASIL-D State Machine Runner
Module: PG-MOD-SOVEREIGN-UNIFIED-GRID
"""

from typing import Any, Dict, List

from src.engine.unified_orchestrator_engine import UnifiedOrchestratorEngine
from src.kernels.deterministic_gate_kernel import DeterministicGateKernel


class IngressSecurityError(Exception):
    pass


class VRAMMeltdownCircuitBreaker(Exception):
    pass


class SovereignUnifiedRunner:
    def __init__(self, scratchpad_bytes: int = 4096):
        self.scratchpad = bytearray(scratchpad_bytes)
        self.orchestrator = UnifiedOrchestratorEngine()

    def _phase1_ingress(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        vector: List[float] = payload.get("vector", [])
        raw_text: str = payload.get("raw_text", "")
        if not DeterministicGateKernel.validate_ingress_vector(vector, raw_text):
            raise IngressSecurityError(
                "E-STOP: Malformed NaN/Inf or Injection detected at Ingress."
            )
        return payload

    def _phase2_staging(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Write simulation into volatile scratchpad inside local SSOT sandbox
        sig_bytes = payload.get("task_id", "DEFAULT").encode("utf-8")[:64]
        for idx, b in enumerate(sig_bytes):
            self.scratchpad[idx] = b
        return payload

    def _phase3_compute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        vram_gb = float(payload.get("requested_vram_gb", 8.0))
        oscillation = float(payload.get("oscillation_index", 0.1))
        gate_res = DeterministicGateKernel.evaluate_vram_and_damping(vram_gb, oscillation)

        if gate_res["tripped"]:
            # Execute immediate ZDR purge before raising circuit breaker
            DeterministicGateKernel.execute_3pass_zdr_and_worm(
                self.scratchpad, payload.get("task_id", "ERR"), "MELTDOWN"
            )
            raise VRAMMeltdownCircuitBreaker(
                f"E-STOP: Requested {vram_gb}GB > 50.0GB limit. PPM 95ms rollback armed."
            )

        synthesis = self.orchestrator.route_and_synthesize(
            domain=payload.get("domain", "ORCHESTRATOR"),
            task_signature=payload.get("task_signature", "GENERIC_SIG"),
            vector=payload["vector"],
            damping_scalar=gate_res["damping_scalar"],
            confidence=float(payload.get("confidence", 0.99)),
        )
        synthesis["damping_scalar"] = gate_res["damping_scalar"]
        return synthesis

    def _phase4_governance(self, task_id: str, domain: str) -> Dict[str, Any]:
        return DeterministicGateKernel.execute_3pass_zdr_and_worm(self.scratchpad, task_id, domain)

    def execute_unified_pipeline(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        s1 = self._phase1_ingress(payload)
        s2 = self._phase2_staging(s1)
        s3 = self._phase3_compute(s2)
        s4 = self._phase4_governance(s2.get("task_id", "TASK_0"), s3["routed_domain"])
        return {
            "status": "SOVEREIGN_UNIFIED_SUCCESS",
            "compute": s3,
            "governance": s4,
        }
