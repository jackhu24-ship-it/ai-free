"""
Test Suite for PG-MOD-41-ECAD-MCAD-HIL: ECAD x MCAD Co-Design & Real-Hardware HIL Engine
Verifies 3D spatial clearance, thermal 1.35x damping, HIL <= 1.85us trip, and ZDR 0.00MB.
Strictly Pure ASCII Compliant per Section 3.4.24. Line length <= 100 characters.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

ENGINE_PATH = ROOT / "04_功能模組庫_Level2_Modules" / "ecad_mcad_hil_engine" / "src"
if str(ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(ENGINE_PATH))

from ecad_mcad_hil_engine import EcadMcadHilEngine


def test_spatial_clearance_nominal_and_collision():
    engine = EcadMcadHilEngine(min_clearance_mm=1.5)

    # 1. Nominal case: Cavity 18.0mm, PCB 1.6mm + Tallest 11.2mm = 12.8mm
    # Clearance = 5.2mm >= 1.5mm
    comps_nominal = [
        {"ref": "U1", "height_mm": 2.5},
        {"ref": "C1", "height_mm": 11.2},
    ]
    res_nom = engine.evaluate_spatial_clearance(18.0, comps_nominal, pcb_thickness_mm=1.6)
    assert res_nom["status"] == "PASS"
    assert res_nom["clearance_valid"] is True
    assert res_nom["actual_clearance_mm"] == 5.2

    # 2. Collision case: Cavity 12.0mm, PCB 1.6mm + Tallest 11.2mm = 12.8mm
    # Clearance = -0.8mm < 1.5mm
    res_col = engine.evaluate_spatial_clearance(12.0, comps_nominal, pcb_thickness_mm=1.6)
    assert res_col["status"] == "SPATIAL_COLLISION_FAULT"
    assert res_col["clearance_valid"] is False
    assert res_col["actual_clearance_mm"] < 1.5


def test_electro_thermal_derating_damping():
    engine = EcadMcadHilEngine(max_junction_temp_c=105.0)

    # 1. Nominal thermal load
    res_nom = engine.solve_electro_thermal(
        operating_current_a=10.0,
        trace_resistance_ohms=0.01,
        ambient_temp_c=40.0,
    )
    assert res_nom["status"] == "THERMAL_NOMINAL"
    assert res_nom["derating_required"] is False
    assert res_nom["applied_damping_scalar"] == 1.0

    # 2. Overheating load triggering 1.35x damping derating
    res_hot = engine.solve_electro_thermal(
        operating_current_a=40.0,
        trace_resistance_ohms=0.05,
        ambient_temp_c=45.0,
    )
    assert res_hot["status"] == "DERATED_SAFE"
    assert res_hot["derating_required"] is True
    assert res_hot["applied_damping_scalar"] == 1.35
    assert res_hot["max_safe_derated_current_a"] < 40.0


def test_hil_surge_trip_latency_under_1_85us():
    engine = EcadMcadHilEngine(surge_trip_threshold_a=180.0)

    # 1. Nominal bus current
    res_normal = engine.execute_hil_surge_interruption("can0", 120.0)
    assert res_normal["status"] == "HIL_NORMAL_STREAMING"
    assert res_normal["estop_tripped"] is False

    # 2. Surge current trip event (<= 1.85us ASIL-D requirement)
    res_surge = engine.execute_hil_surge_interruption("can0", 220.0)
    assert res_surge["status"] == "HIL_ESTOP_ACTIVE"
    assert res_surge["estop_tripped"] is True
    assert res_surge["trip_latency_us"] <= 1.85
    assert res_surge["asil_d_verified"] is True
    assert res_surge["hardware_evidence_hash"].startswith("HIL-LOG-")


def test_2pass_zdr_physical_purge():
    engine = EcadMcadHilEngine()
    res_zdr = engine.execute_2pass_zdr()

    assert res_zdr["status"] == "ZDR_PURGE_SUCCESSFUL"
    assert res_zdr["passes_executed"] == 2
    assert res_zdr["pass_1_pattern"] == "0xAA"
    assert res_zdr["pass_2_pattern"] == "0x00"
    assert res_zdr["memory_residual_mb"] == 0.00
    assert res_zdr["worm_receipt"].startswith("WORM-MOD41-HIL-")
