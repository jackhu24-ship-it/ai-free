"""
PHANToM Grid - PG-MOD-SS-NEXUS-GENESIS: Track A 4-Phase Orchestrator
Pure ASCII Compliant & Dual-Key Safe per Section 3.4.31.
"""
from typing import Dict, Any
from src.engine.nexus_genesis_engine import UnifiedNexusGenesisEngine
from src.kernels.ss_hard_gate_kernel import SSHardGateKernel

class SSNexusGenesisRunner:
    def __init__(self):
        self.engine = UnifiedNexusGenesisEngine()
        self.kernel = SSHardGateKernel()

    def execute_pipeline(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        # Phase 1: Ingress Routing & Autonomous Tool Genesis
        p1 = self.engine.route_and_genesis(
            capability=str(payload.get("capability", "vram_guard")),
            loop_count=int(payload.get("loop_count", 0)),
            lock_session=bool(payload.get("lock_session", True)),
        )
        if p1["estop_active"]:
            zdr = self.kernel.execute_2pass_zdr_and_sign("P1_TRIP")
            return self._format_out("LOOP_BREAKER_TRIPPED", 1.35, True, zdr)

        # Phase 2: Staging 2049 Aftermarket ROI Gate
        roi = self.engine.evaluate_2049_aftermarket_roi(
            fleet_size=int(payload.get("fleet_size", 50)),
            unit_cost_usd=float(payload.get("unit_cost_usd", 1400.0)),
        )
        if not roi["payback_compliant"]:
            zdr = self.kernel.execute_2pass_zdr_and_sign("P2_ROI_TRIP")
            return self._format_out("PAYBACK_GATE_REJECTED", 1.35, True, zdr)

        # Phase 3: Compute Hard-Gate Microkernel (SIL_MOCK / HIL_PHYSICAL)
        k_res = self.kernel.evaluate_reflex_and_lora(
            target_torque_nm=float(payload.get("target_torque_nm", 45.0)),
            actual_torque_nm=float(payload.get("actual_torque_nm", 45.8)),
            measured_current_a=float(payload.get("measured_current_a", 75.0)),
            current_vram_gb=float(payload.get("current_vram_gb", 22.0)),
        )

        # Phase 4: Governance Pre-ZDR Distillation & 2-Pass ZDR Seal
        fault_sig = "DRIFT_HEALED" if k_res["lora_healed"] else "NONE"
        learned_cnt = self.engine.distill_sanitized_experience(fault_sig, k_res["damping_scalar"])
        zdr = self.kernel.execute_2pass_zdr_and_sign(k_res["status"])

        out = self._format_out(k_res["status"], k_res["damping_scalar"], k_res["estop_active"], zdr)
        out["module_id"] = p1["module_id"]
        out["brain"] = p1["brain"]
        out["reflex_latency_us"] = k_res["reflex_latency_us"]
        out["lora_healed"] = k_res["lora_healed"]
        out["learned_skills_count"] = learned_cnt
        return out

    @staticmethod
    def _format_out(status: str, damping: float, estop: bool, zdr: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "status": status,
            "damping_scalar": damping,
            "damping": damping,
            "estop_active": estop,
            "zdr_verified": zdr["zdr_verified"],
            "zdr": zdr["zdr_verified"],
            "residual_mb": zdr["residual_mb"],
            "dvp_receipt_id": zdr["worm_receipt"],
            "receipt": zdr["worm_receipt"],
        }
