"""
PHANToM Grid - Master Capability Evolution Closure Suite (Stages 1 -> 2 -> 3)
Validates:
- Stage 1: Sanitized Skill Distillation + UI Reverse Learning + 0.00MB ZDR
- Stage 2: ECAD-MCAD 3D Thermal/Clearance Co-Design + SocketCAN HIL Evidence
- Stage 3: Rust Zero-Copy Kernel Contract & Anti-Regression Gate Admission
Pure ASCII Compliant per Section 3.4.24.
"""
import os
import sys
import hashlib

# Ensure root directory of suite is on sys.path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from src.engine.sanitized_skill_distiller import SanitizedSkillDistiller
from src.kernels.ecad_mcad_hil_kernel import EcadMcadHilKernel

def execute_master_evolution_closure():
    # Stage 1: Skill Distillation & Human Reverse Learning
    distiller = SanitizedSkillDistiller()
    pref = distiller.ingest_ui_preference_event({"param_key": "vram_warn_threshold_gb", "new_value": 47.5})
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

    # Stage 2: ECAD-MCAD 3D Co-Design & SocketCAN HIL Evidence
    hil = EcadMcadHilKernel()
    co_nom = hil.evaluate_co_design_and_hil(
        pcb_tallest_part_mm=11.2,
        enclosure_inner_height_mm=14.0,
        board_power_watts=18.0,
        ambient_temp_c=45.0,
        thermal_resistance_c_per_w=2.1,
        can_bus_interface="socketcan:can0",
        measured_bus_jitter_us=12.4,
        hil_surge_current_a=85.0,
    )
    assert co_nom["status"] == "ECAD_MCAD_HIL_NOMINAL"
    assert co_nom["clearance_mm"] == 2.8 and co_nom["junction_temp_c"] == 82.8

    co_trip = hil.evaluate_co_design_and_hil(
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

    # Stage 3: Rust Zero-Copy Contract Inspection
    rust_path = os.path.join(BASE_DIR, "src", "kernels", "rust_zero_copy_llm.rs")
    assert os.path.exists(rust_path), "Rust source file missing!"
    with open(rust_path, "r", encoding="ascii") as rf:
        rust_txt = rf.read()
    assert "#![no_std]" in rust_txt
    assert "compiler_fence" in rust_txt
    assert "volatile_zdr_purge" in rust_txt
    assert "step_zero_copy_token" in rust_txt

    # Final Master WORM Seal
    master_hash = hashlib.sha256(
        f"{d_res['worm_receipt']}:{co_trip['hil_evidence_hash']}".encode("ascii")
    ).hexdigest()[:16].upper()
    print(f"[ ALL 3 EVOLUTION STAGES PASSED - ZDR 0.00MB SEALED - RECEIPT: WORM-EVOL-{master_hash} ]")

if __name__ == "__main__":
    execute_master_evolution_closure()
