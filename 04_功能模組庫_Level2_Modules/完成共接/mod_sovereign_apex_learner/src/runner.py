# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-103-SOVEREIGN-APEX-LEARNER
Track A: Four-Phase Deterministic State Machine Orchestrator (_phase1 through _phase4).
Pure ASCII compliant (Section 3.4.24).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from src.engine.apex_learning_orchestrator import ApexLearningOrchestrator
from src.engine.hysteresis_fatigue_controller import HysteresisFatigueController
from src.kernels.apex_damping_zdr_kernel import (
    ApexDampingZDRKernel,
    SovereignIngressError,
    VRAMCircuitBreakerError,
)

MODULE_ID = "PG-MOD-103-SOVEREIGN-APEX-LEARNER"


class SovereignApexLearnerRunner:
    """Four-phase deterministic runner integrating learning, fatigue damping and ZDR governance."""

    def __init__(self, audit_dir: Path) -> None:
        self.audit_dir = Path(audit_dir)
        self.audit_dir.mkdir(parents=True, exist_ok=True)
        self.kernel = ApexDampingZDRKernel(slab_bytes=4096)
        self.fatigue = HysteresisFatigueController()
        self.orchestrator = ApexLearningOrchestrator(audit_dir=self.audit_dir)
        self.state = "IDLE"

    def _phase1_ingress(self, payload: Dict[str, Any]) -> float:
        self.state = "INGRESS_CHECK"
        signal = payload.get("signal_vector", [])
        axioms = payload.get("axioms", ["PHANTOM_SPEC_OK"])
        raw_text = str(payload.get("raw_text", ""))
        return self.kernel.validate_ingress(signal, axioms, raw_text)

    def _phase2_staging(self, payload: Dict[str, Any]) -> bytearray:
        self.state = "STAGED_READY"
        vram_gb = float(payload.get("vram_gb", 16.0))
        secret = payload.get("secret_bytes", b"APEX_TRANSIENT_CONTEXT")
        if not isinstance(secret, (bytes, bytearray)):
            secret = str(secret).encode("ascii", errors="ignore")
        return self.kernel.stage_static_slab(vram_gb=vram_gb, secret_payload=bytes(secret))

    def _phase3_compute(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        channel = str(payload.get("channel", "EXTERNAL_INGESTION"))
        confidence = float(payload.get("confidence", 0.99))
        loop_depth = int(payload.get("loop_depth", 2))
        core_mutation = bool(payload.get("core_spec_mutation", False))

        gate = self.orchestrator.evaluate_sovereign_gate(
            channel=channel,
            confidence=confidence,
            loop_depth=loop_depth,
            core_spec_mutation=core_mutation,
        )
        if gate["route"] != "AUTONOMOUS_92PCT":
            self.state = "SOVEREIGN_8PCT_LOCK"
            return {
                "passed": False,
                "route": gate["route"],
                "reason": gate["reason"],
                "output": [],
                "damping_scalar": 1.35,
                "fatigue": self.fatigue.damage,
                "regime": "SOVEREIGN_8PCT_LOCK",
                "distilled_skill": None,
            }

        load_ratio = float(payload.get("load_ratio", 0.45))
        recovery_tick = bool(payload.get("recovery_tick", False))
        telemetry = self.fatigue.update_and_evaluate(load_ratio=load_ratio, recovery_tick=recovery_tick)

        step_ratio = float(payload.get("step_ratio", 0.50))
        projected, damping_factor = self.kernel.compute_damped_projection(
            signal_vector=payload["signal_vector"],
            step_ratio=step_ratio,
            engage_damping=telemetry.require_damping,
        )
        self.state = "DAMPED_1_35X" if damping_factor > 1.0 else "NOMINAL_92PCT"

        skill = self.orchestrator.distill_pre_zdr_skill(
            channel=channel,
            signature=str(payload.get("skill_signature", "NOMINAL_LEARNING_CYCLE")),
            damping_factor=damping_factor,
            regime=telemetry.regime,
        )
        return {
            "passed": True,
            "route": "AUTONOMOUS_92PCT",
            "reason": "EXECUTED_NOMINAL",
            "output": projected,
            "damping_scalar": damping_factor,
            "fatigue": telemetry.cumulative_damage,
            "regime": telemetry.regime,
            "distilled_skill": skill,
        }

    def _phase4_governance(
        self,
        buf: bytearray,
        task_id: str,
        persist_receipt: bool = False,
    ) -> Dict[str, Any]:
        self.state = "ZDR_PURGE"
        zdr = self.kernel.execute_3pass_zdr_wipe(buf=buf, task_id=task_id)
        if persist_receipt:
            receipt_file = self.audit_dir / (zdr["worm_receipt_id"] + ".json")
            receipt_file.write_text(json.dumps(zdr, indent=2, ensure_ascii=True), encoding="utf-8")
        self.state = "COMPLETED"
        return zdr

    def run(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        task_id = str(payload.get("task_id", "APEX_TASK_001"))
        persist_receipt = bool(payload.get("persist_receipt", False))
        buf = self.kernel._static_slab
        try:
            ingress_us = self._phase1_ingress(payload)
            buf = self._phase2_staging(payload)
            comp = self._phase3_compute(payload)
            zdr = self._phase4_governance(
                buf=buf,
                task_id=task_id,
                persist_receipt=persist_receipt,
            )
            return {
                "module_id": MODULE_ID,
                "task_id": task_id,
                "ingress_latency_us": ingress_us,
                "passed": comp["passed"],
                "route": comp["route"],
                "reason": comp["reason"],
                "output": comp["output"],
                "damping_scalar": comp["damping_scalar"],
                "damping": comp["damping_scalar"],
                "fatigue_damage": comp["fatigue"],
                "regime": comp["regime"],
                "distilled_skill": comp["distilled_skill"],
                "zdr_passes": zdr["zdr_passes"],
                "zdr_verified": zdr["zdr_verified"],
                "residual_mb": zdr["residual_mb"],
                "residue_mb": zdr["residue_mb"],
                "worm_receipt_id": zdr["worm_receipt_id"],
                "receipt": zdr["worm_receipt_id"],
                "state": self.state,
            }
        except (SovereignIngressError, VRAMCircuitBreakerError):
            self.state = "FAULT_LOCKED"
            self._phase4_governance(
                buf=buf,
                task_id=task_id + "_FAULT_PURGE",
                persist_receipt=False,
            )
            raise
