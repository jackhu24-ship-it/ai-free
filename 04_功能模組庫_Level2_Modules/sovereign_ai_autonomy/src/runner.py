"""
PHANToM Grid - PG-MOD-40-SOVEREIGN-AI-AUTONOMY
Track A: Four-Phase Autonomous Lifecycle Runner (Ingress -> Staging -> Compute -> Governance).
Pure ASCII Compliant per Section 3.4.24.
"""
from typing import Any, Dict, Optional

from .engine.skill_distiller import SanitizedSkillDistiller
from .engine.swarm_dispatcher import SwarmDispatcher
from .kernels.sovereign_gate_guard import SovereignAutonomyKernel


class SovereignAutonomyRunner:
    """Orchestrates 92% autonomous swarm execution and enforces the 8% Sovereign Hard Gate."""

    def __init__(self, confidence_floor: float = 0.95, max_loops: int = 5) -> None:
        self.dispatcher = SwarmDispatcher()
        self.distiller = SanitizedSkillDistiller()
        self.kernel = SovereignAutonomyKernel(
            confidence_floor=confidence_floor, max_loops=max_loops
        )

    def execute_lifecycle(
        self,
        task_id: str,
        payload: Dict[str, Any],
        transient_buffer: Optional[bytearray] = None,
    ) -> Dict[str, Any]:
        buf = transient_buffer if transient_buffer is not None else bytearray(b"EPHEMERAL")

        # Phase 1 & 2 & 3: Ingress, 26-Agent Relay, Dual-Agent Cross-Audit
        dispatch_info = self.dispatcher.dispatch_and_cross_audit(task_id, payload)
        if dispatch_info["cross_audit_verdict"] == "UNOBSERVABLE":
            payload = {**payload, "confidence": min(float(payload.get("confidence", 0.5)), 0.5)}

        # Phase 4: Pre-ZDR Skill Distillation + 8% Sovereign Hard Gate + 2-Pass ZDR Wipe
        distill_info = self.distiller.distill(payload)
        gate_verdict = self.kernel.evaluate_autonomy_gate(task_id, payload, buf)

        return {
            "task_id": task_id,
            "routing_tier": dispatch_info["routing_tier"],
            "cross_audit_verdict": dispatch_info["cross_audit_verdict"],
            "distilled_fault": distill_info["fault_signature"],
            **gate_verdict,
        }
