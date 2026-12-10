"""
PHANToM Grid - PG-MOD-EMBODIED-SYNAPSE: Track A 4-Phase Deterministic Runner
Orchestrates:
  - _phase1_ingress: Sensory contract check & <= 1.85us Spinal Nociceptive Reflex
  - _phase2_staging: System 2 World Model prediction & System 1 Diffusion Action Chunking
  - _phase3_compute: Prediction residual evaluation & In-SRAM Physics-LoRA self-healing
  - _phase4_governance: 2-Pass ZDR memory wipe (0.00MB) & WORM cryptographic receipt
Pure ASCII Compliant.
"""
import sys
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from typing import Dict, Any, List
from src.kernels.spinal_reflex_guard import SpinalReflexGuard
from src.engine.dual_brain_planner import DualBrainPlanner
from src.engine.physics_lora_healer import PhysicsLoRAHealer


class EmbodiedSynapseRunner:
    def __init__(self, dof: int = 7):
        self.dof = dof
        self.guard = SpinalReflexGuard()
        self.planner = DualBrainPlanner(dof=dof)
        self.healer = PhysicsLoRAHealer()

    def _phase1_ingress(self, telemetry: Dict[str, Any]) -> Dict[str, Any]:
        joints = telemetry.get("current_joints", [0.0] * self.dof)
        if len(joints) != self.dof:
            raise ValueError(f"Joint DOF mismatch: expected {self.dof}, got {len(joints)}")

        reflex = self.guard.evaluate_reflex(
            measured_current_a=float(telemetry.get("measured_current_a", 45.0)),
            measured_torque_nm=float(telemetry.get("actual_torque_nm", 20.0)),
            body_tilt_deg=float(telemetry.get("body_tilt_deg", 2.0)),
        )
        return {"joints": joints, "reflex": reflex}

    def _phase2_staging(self, telemetry: Dict[str, Any], joints: List[float]) -> Dict[str, Any]:
        s2 = self.planner.run_system2_world_model(
            task_instruction=str(telemetry.get("instruction", "Pick up cup safely")),
            current_joints=joints,
            simulated_vlm_latency_ms=float(telemetry.get("vlm_latency_ms", 42.0)),
        )
        s1 = self.planner.run_system1_diffusion_policy(
            current_joints=joints,
            subgoal_embedding=s2["subgoal_embedding"],
        )
        return {"system2": s2, "system1": s1}

    def _phase3_compute(
        self,
        telemetry: Dict[str, Any],
        staging: Dict[str, Any],
    ) -> Dict[str, Any]:
        predicted_torque = staging["system2"]["predicted_torque_nm"]
        actual_torque = float(telemetry.get("actual_torque_nm", predicted_torque))
        base_cmd_torque = float(telemetry.get("base_command_torque_nm", predicted_torque))

        heal_res = self.healer.evaluate_and_heal(
            predicted_torque_nm=predicted_torque,
            actual_torque_nm=actual_torque,
            base_command_torque_nm=base_cmd_torque,
        )
        return heal_res

    def _phase4_governance(self, status_tag: str, damping_scalar: float, metrics_sig: str) -> Dict[str, Any]:
        zdr_res = self.guard.execute_2pass_zdr_purge(scratchpad_kb=64)
        receipt = self.guard.sign_worm_receipt(f"{status_tag}:{damping_scalar}:{metrics_sig}")
        return {
            "zdr": zdr_res,
            "dvp_receipt_id": receipt,
            "receipt": receipt,
        }

    def execute_cycle(self, telemetry: Dict[str, Any]) -> Dict[str, Any]:
        # Phase 1: Ingress & Spinal Reflex
        p1 = self._phase1_ingress(telemetry)
        reflex = p1["reflex"]

        if reflex["tripped"]:
            gov = self._phase4_governance(
                status_tag="SPINAL_REFLEX_ESTOP",
                damping_scalar=1.35,
                metrics_sig=reflex["fault_reason"],
            )
            return {
                "status": "SPINAL_REFLEX_ESTOP",
                "fault_reason": reflex["fault_reason"],
                "sto_engaged": True,
                "reflex_latency_us": reflex["reflex_latency_us"],
                "damping_scalar": 1.35,
                "damping": 1.35,
                "zdr_verified": gov["zdr"]["zdr_verified"],
                "residual_mb": gov["zdr"]["residual_mb"],
                "dvp_receipt_id": gov["dvp_receipt_id"],
                "receipt": gov["receipt"],
            }

        # Phase 2: Dual-Brain Staging
        p2 = self._phase2_staging(telemetry, p1["joints"])

        # Phase 3: Residual & Edge Physics-LoRA Self-Healing Compute
        p3 = self._phase3_compute(telemetry, p2)

        # Phase 4: ZDR Purge & WORM Audit
        gov = self._phase4_governance(
            status_tag="CLOSED_LOOP_NOMINAL",
            damping_scalar=p3["damping_scalar"],
            metrics_sig=f"{p3['final_actuation_torque_nm']}:{p3['prediction_residual_nm']}",
        )

        return {
            "status": "CLOSED_LOOP_NOMINAL",
            "sto_engaged": False,
            "reflex_latency_us": reflex["reflex_latency_us"],
            "system2": p2["system2"],
            "system1": p2["system1"],
            "healing": p3,
            "damping_scalar": p3["damping_scalar"],
            "damping": p3["damping_scalar"],
            "zdr_verified": gov["zdr"]["zdr_verified"],
            "residual_mb": gov["zdr"]["residual_mb"],
            "dvp_receipt_id": gov["dvp_receipt_id"],
            "receipt": gov["receipt"],
        }


if __name__ == "__main__":
    cli_path = MODULE_ROOT / "cli.py"
    if cli_path.exists():
        import subprocess
        subprocess.run([sys.executable, str(cli_path)] + sys.argv[1:])
    else:
        runner = EmbodiedSynapseRunner()
        telemetry = {
            "current_joints": [0.0] * 7,
            "measured_current_a": 40.0,
            "actual_torque_nm": 21.0,
            "base_command_torque_nm": 20.0,
            "instruction": "Test default nominal cycle",
        }
        res = runner.execute_cycle(telemetry)
        print(f"Status: {res['status']}, Reflex: {res['reflex_latency_us']:.2f}us, Damping: {res['damping_scalar']}x, ZDR Residual: {res['residual_mb']}MB")

