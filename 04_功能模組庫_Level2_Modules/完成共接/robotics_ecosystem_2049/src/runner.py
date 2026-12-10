"""
PHANToM Grid - PG-MOD-62-ROBOTICS-ECOSYSTEM-2049: Track A Runner
Orchestrates Phase 1 to Phase 4 for the 2049 Robotics Aftermarket & Factory Shift.
Supports both RoboticsEcosystemRunner.run_pipeline() and RoboticsEcosystem2049Runner.execute_ecosystem_cycle()
with Pre-ZDR Reusable Skill Cartridge Distillation & In-Place 2-Pass ZDR (0.00MB).
Pure ASCII Compliant per Section 3.4.24.
"""
import time
from typing import Any, Dict, List, Optional

from src.engine.ecosystem_roi_synthesizer import EcosystemROISynthesizer
from src.kernels.factory_transition_kernel import FactoryTransitionKernel

SENSITIVE_KEYS = {
    "client_factory_name",
    "proprietary_floor_map",
    "secret_process_recipe",
    "api_key",
    "private_token",
    "operator_ssn",
}


class RoboticsEcosystemRunner:
    def __init__(self, vram_estop_gb: float = 50.0) -> None:
        self.vram_estop_gb = vram_estop_gb
        self.roi_engine = EcosystemROISynthesizer()
        self.factory_kernel = FactoryTransitionKernel()
        self.cognitive_memory_vault: Dict[str, Dict[str, Any]] = {}

    def _phase1_ingress(self, payload: Dict[str, Any], reused_cartridge: bool = False) -> Dict[str, Any]:
        econ = self.roi_engine.evaluate_service_economics(
            fleet_size=int(payload.get("fleet_size", payload.get("robot_fleet_size", 50))),
            unit_hardware_cost_usd=float(payload.get("unit_hardware_cost_usd", 1400.0)),
            monthly_raas_fee_usd=float(payload.get("monthly_raas_fee_usd", 280.0)),
            deployment_fee_per_unit_usd=float(payload.get("deployment_fee_per_unit_usd", 450.0)),
            annual_maintenance_fee_usd=float(payload.get("annual_maintenance_fee_usd", 360.0)),
            skill_training_fee_usd=float(payload.get("skill_training_fee_usd", 520.0)),
            reused_skill_cartridge=reused_cartridge,
        )
        if not econ["payback_compliant"]:
            return {
                "status": "PAYBACK_GATE_REJECTED",
                "econ": econ,
                "damping_scalar": 1.35,
                "estop_active": True,
            }
        return {
            "status": "INGRESS_ECON_OK",
            "econ": econ,
            "damping_scalar": 1.0,
            "estop_active": False,
        }

    def _phase2_staging(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        protocol_mismatch = bool(
            payload.get("legacy_protocol_mismatch", payload.get("legacy_line_protocol_mismatch", False))
        )
        return {
            "status": "STAGING_ADAPTER_DAMPED" if protocol_mismatch else "STAGING_ENVELOPE_LOCKED",
            "edge_adapter_engaged": protocol_mismatch,
            "damping_scalar": 1.35 if protocol_mismatch else 1.0,
        }

    def _phase3_compute(
        self,
        payload: Dict[str, Any],
        staging_damping: float,
        has_prior_cartridge: bool = False,
    ) -> Dict[str, Any]:
        wear_idx = float(payload.get("joint_wear_index", 0.04))
        joint_drift = bool(payload.get("joint_drift_detected", False)) or (wear_idx > 0.15)
        unauth = bool(
            payload.get("unauthorized_remote_cmd", payload.get("unauthorized_remote_control", False))
        ) or bool(payload.get("collision_envelope_breach", False))
        raw_yield = float(
            payload.get("measured_task_yield_pct", payload.get("initial_task_yield_pct", 99.4))
        )

        sim = self.factory_kernel.simulate_factory_shift(
            legacy_workers_count=int(payload.get("legacy_workers_count", 200)),
            deployed_robots_count=int(payload.get("fleet_size", payload.get("robot_fleet_size", 50))),
            replacement_ratio=float(payload.get("replacement_ratio", 3.2)),
            measured_task_yield_pct=raw_yield,
            joint_drift_detected=joint_drift,
            unauthorized_remote_cmd=unauth,
            has_prior_cartridge=has_prior_cartridge,
        )
        sim["damping_scalar"] = max(staging_damping, sim["damping_scalar"])
        sim["edge_adapter_engaged"] = staging_damping > 1.0
        sim["skill_fine_tuned"] = raw_yield < 99.0
        sim["joint_wear_index"] = wear_idx
        return sim

    def _phase4_governance(
        self,
        status: str,
        damping: float,
        estop: bool,
        extra: Dict[str, Any],
        payload: Dict[str, Any],
        transient_buffer: Optional[bytearray] = None,
    ) -> Dict[str, Any]:
        achieved_yield = float(extra.get("factory_metrics", {}).get("effective_yield_pct", 99.4))
        sanitized_keys = self._stage_skill_cartridge(
            task_id=str(payload.get("task_id", "PIPELINE")),
            status=status,
            payload=payload,
            recommended_damping=damping,
            achieved_yield=achieved_yield,
        )
        zdr = self.factory_kernel.purge_client_ip_zdr(transient_buffer=transient_buffer)
        result: Dict[str, Any] = {
            "status": status,
            "damping_scalar": damping,
            "damping": damping,
            "estop_active": estop,
            "zdr_verified": zdr["zdr_verified"],
            "zdr": zdr["zdr_verified"],
            "residual_mb": zdr["residual_mb"],
            "sanitized_keys": sanitized_keys,
            "skill_cartridge_vault_size": len(self.cognitive_memory_vault),
            "dvp_receipt_id": zdr["worm_receipt"],
            "receipt": zdr["worm_receipt"],
            "worm_receipt": zdr["worm_receipt"],
        }
        result.update(extra)
        return result

    def run_pipeline(
        self, payload: Dict[str, Any], transient_buffer: Optional[bytearray] = None
    ) -> Dict[str, Any]:
        craft = str(payload.get("craft_domain", "WIRE_HARNESS_INSERTION"))
        has_cartridge = craft in self.cognitive_memory_vault

        p1 = self._phase1_ingress(payload, reused_cartridge=has_cartridge)
        if p1["estop_active"]:
            return self._phase4_governance(
                p1["status"], p1["damping_scalar"], True, {"economics": p1["econ"]}, payload, transient_buffer
            )

        p2 = self._phase2_staging(payload)
        p3 = self._phase3_compute(payload, p2["damping_scalar"], has_prior_cartridge=has_cartridge)
        return self._phase4_governance(
            status=p3["status"],
            damping=p3["damping_scalar"],
            estop=p3["estop_active"],
            extra={"economics": p1["econ"], "factory_metrics": p3},
            payload=payload,
            transient_buffer=transient_buffer,
        )

    def execute_ecosystem_cycle(
        self,
        task_id: str,
        payload: Dict[str, Any],
        transient_buffer: Optional[bytearray] = None,
    ) -> Dict[str, Any]:
        buf = transient_buffer if transient_buffer is not None else bytearray(b"CLIENT_FACTORY_FLOOR_TELEMETRY")
        vram_gb = float(payload.get("vram_used_gb", 14.0))
        if vram_gb >= self.vram_estop_gb:
            self._stage_skill_cartridge(task_id, "VRAM_ESTOP", payload, 1.35, 0.0)
            self.factory_kernel.purge_client_ip_zdr(transient_buffer=buf)
            return {
                "task_id": task_id,
                "status": "ESTOP_VRAM_50GB_TRIPPED",
                "damping_scalar": 1.35,
                "zdr_verified": True,
                "residual_mb": 0.00,
            }

        craft = str(payload.get("craft_domain", "WIRE_HARNESS_INSERTION"))
        has_cartridge = craft in self.cognitive_memory_vault

        roi_res = self.roi_engine.evaluate_economics(payload, reused_skill_cartridge=has_cartridge)
        if not roi_res["approved"]:
            sanitized = self._stage_skill_cartridge(task_id, roi_res["roi_status"], payload, 1.35, 0.0)
            self.factory_kernel.purge_client_ip_zdr(transient_buffer=buf)
            return {
                "task_id": task_id,
                "module_id": "PG-MOD-62-ROBOTICS-ECOSYSTEM-2049",
                "status": roi_res["roi_status"],
                "roi_economics": roi_res,
                "damping_scalar": 1.35,
                "sanitized_keys": sanitized,
                "zdr_verified": True,
                "residual_mb": 0.00,
            }

        p2 = self._phase2_staging(payload)
        p3 = self._phase3_compute(payload, p2["damping_scalar"], has_prior_cartridge=has_cartridge)
        damping = max(roi_res["damping_scalar"], p3["damping_scalar"])

        if p3["kernel_status"] == "SAFETY_MELTDOWN_POWER_CUTOFF":
            status = "SAFETY_MELTDOWN_POWER_CUTOFF"
        elif not p3["yield_compliant"]:
            status = "YIELD_OR_SLA_BELOW_THRESHOLD"
        else:
            status = "ROBOTICS_ECOSYSTEM_2049_SEALED"

        gov = self._phase4_governance(
            status=status,
            damping=damping,
            estop=p3["estop_active"],
            extra={"roi_economics": roi_res, "factory_transition": p3},
            payload={**payload, "task_id": task_id},
            transient_buffer=buf,
        )
        gov["task_id"] = task_id
        gov["module_id"] = "PG-MOD-62-ROBOTICS-ECOSYSTEM-2049"
        return gov

    def _stage_skill_cartridge(
        self,
        task_id: str,
        status: str,
        payload: Dict[str, Any],
        recommended_damping: float,
        achieved_yield: float,
    ) -> List[str]:
        clean = {k: v for k, v in payload.items() if k not in SENSITIVE_KEYS}
        craft_domain = str(clean.get("craft_domain", "WIRE_HARNESS_INSERTION"))
        entry = self.cognitive_memory_vault.get(craft_domain)
        if entry is None:
            self.cognitive_memory_vault[craft_domain] = {
                "craft_domain": craft_domain,
                "last_task_id": task_id,
                "status": status,
                "recommended_damping": recommended_damping,
                "best_yield_pct": achieved_yield,
                "factories_deployed": 1,
                "updated_at": time.time(),
            }
        else:
            entry["factories_deployed"] = int(entry["factories_deployed"]) + 1
            entry["best_yield_pct"] = max(float(entry["best_yield_pct"]), achieved_yield)
            entry["recommended_damping"] = recommended_damping
            entry["last_task_id"] = task_id
            entry["updated_at"] = time.time()
        return sorted(clean.keys())

    def recall_skill_cartridge(self, craft_domain: str) -> Optional[Dict[str, Any]]:
        return self.cognitive_memory_vault.get(craft_domain)


RoboticsEcosystem2049Runner = RoboticsEcosystemRunner
