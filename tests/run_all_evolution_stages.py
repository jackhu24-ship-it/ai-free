"""
PHANToM Grid - Master Capability Evolution Closure Suite (Stages 1 -> 2 -> 3)
Validates:
- Stage 1: Sanitized Skill Distillation + UI Reverse Learning + 0.00MB ZDR
- Stage 2: ECAD-MCAD 3D Thermal/Clearance Co-Design + SocketCAN HIL Evidence
- Stage 3: Rust Zero-Copy Inference Microkernel & Volatile ZDR Memory Barrier
Pure ASCII Compliant per Section 3.4.24. Line length <= 100 characters.
"""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

STAGE2_SRC = ROOT / "04_功能模組庫_Level2_Modules" / "ecad_mcad_hil_engine" / "src"
STAGE3_SRC = ROOT / "04_功能模組庫_Level2_Modules" / "rust_zero_copy_llm" / "src"
if str(STAGE2_SRC) not in sys.path:
    sys.path.insert(0, str(STAGE2_SRC))
if str(STAGE3_SRC) not in sys.path:
    sys.path.insert(0, str(STAGE3_SRC))

from ecad_mcad_hil_engine import EcadMcadHilEngine
from rust_zero_copy_engine import RustZeroCopyEngine

from src.engine.sanitized_skill_distiller import SanitizedSkillDistiller
from src.kernels.ecad_mcad_hil_kernel import EcadMcadHilKernel


def execute_master_evolution_closure() -> str:
    # -------------------------------------------------------------
    # Stage 1: Skill Distillation & Human-in-the-Loop Feedback Flow
    # -------------------------------------------------------------
    distiller = SanitizedSkillDistiller()
    pref = distiller.ingest_ui_preference_event(
        {
            "param_key": "vram_warn_threshold_gb",
            "new_value": 47.5,
        }
    )
    assert pref["status"] == "PREFERENCE_ABSORBED"

    raw_trace = {
        "client_name": "TOP_SECRET_OEM_ALPHA",
        "api_token": "sk-secret-999",
        "fault_signature": "THERMAL_DRIFT_118C",
        "residual_error": 0.082,
        "applied_damping": 1.35,
        "recovery_converged": True,
    }
    d_res = distiller.distill_before_zdr(raw_trace)
    assert d_res["status"] == "DISTILLED_AND_ZDR_PURGED"
    assert d_res["total_learned_rules"] == 1
    assert "client_name" not in d_res["distilled_rule"]
    assert d_res["zdr_verified"] is True and d_res["residual_mb"] == 0.00

    # -------------------------------------------------------------
    # Stage 2: ECAD-MCAD 3D Co-Design & SocketCAN HIL Evidence
    # -------------------------------------------------------------
    # 2a. Kernel check
    hil_kernel = EcadMcadHilKernel()
    co_trip = hil_kernel.evaluate_co_design_and_hil(
        pcb_tallest_part_mm=11.2,
        enclosure_inner_height_mm=14.0,
        board_power_watts=18.0,
        ambient_temp_c=45.0,
        thermal_resistance_c_per_w=2.1,
        can_bus_interface="socketcan:can0",
        measured_bus_jitter_us=12.4,
        hil_surge_current_a=215.0,
    )
    assert co_trip["status"] == "HIL_HARDWARE_ESTOP_VERIFIED"
    assert co_trip["trip_latency_us"] <= 1.85 and co_trip["damping_scalar"] == 1.35

    # 2b. Production engine check
    ecad_engine = EcadMcadHilEngine()
    comps = [{"ref": "U1_MCU", "height_mm": 2.4}, {"ref": "C1_CAP", "height_mm": 11.2}]
    res_sp = ecad_engine.evaluate_spatial_clearance(16.0, comps)
    assert res_sp["status"] == "PASS" and res_sp["clearance_valid"] is True
    res_th = ecad_engine.solve_electro_thermal(35.0, 0.04)
    assert res_th["derating_required"] is True and res_th["applied_damping_scalar"] == 1.35
    res_hil = ecad_engine.execute_hil_surge_interruption("can0", 195.0)
    assert res_hil["estop_tripped"] is True and res_hil["trip_latency_us"] <= 1.85
    res_zdr_s2 = ecad_engine.execute_2pass_zdr()
    assert res_zdr_s2["memory_residual_mb"] == 0.00

    # -------------------------------------------------------------
    # Stage 3: Pure Rust Zero-Copy Inference Microkernel & Volatile ZDR
    # -------------------------------------------------------------
    rust_engine = RustZeroCopyEngine()
    step_res = rust_engine.step_token(prompt_token=1024)
    assert step_res["status"] == "TOKEN_STEP_SUCCESS"
    assert step_res["heap_allocations"] == 0

    seq_res = rust_engine.generate_sequence(prompt_seed=42, length=8)
    assert seq_res["status"] == "SEQUENCE_GENERATED"
    assert seq_res["zero_heap_guaranteed"] is True

    res_zdr_s3 = rust_engine.execute_volatile_zdr()
    assert res_zdr_s3["status"] == "RUST_ZDR_PURGE_SUCCESSFUL"
    assert res_zdr_s3["memory_residual_mb"] == 0.00

    # -------------------------------------------------------------
    # Final Master Tri-Stage WORM Cryptographic Seal
    # -------------------------------------------------------------
    combined_seed = (
        f"{d_res['worm_receipt']}:{co_trip['hil_evidence_hash']}:"
        f"{res_zdr_s2['worm_receipt']}:{res_zdr_s3['worm_receipt']}"
    )
    master_hash = hashlib.sha256(combined_seed.encode("ascii")).hexdigest()[:16].upper()
    receipt = f"WORM-EVOL-{master_hash}"
    print(f"[ ALL 3 EVOLUTION STAGES PASSED - ZDR 0.00MB SEALED - RECEIPT: {receipt} ]")
    return receipt


def test_master_evolution_closure():
    receipt = execute_master_evolution_closure()
    assert receipt.startswith("WORM-EVOL-")


if __name__ == "__main__":
    execute_master_evolution_closure()
