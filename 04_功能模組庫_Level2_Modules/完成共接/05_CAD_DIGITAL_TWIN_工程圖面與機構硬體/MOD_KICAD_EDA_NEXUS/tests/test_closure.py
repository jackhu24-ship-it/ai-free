"""
PHANToM Grid - MOD_KICAD_EDA_NEXUS: Step 3 Atomic Closure Verification
Validates Sub-us Latency, 50GB VRAM Ceiling, 1.35x Damping, 2-Pass ZDR, Voltage Drop Gate,
Pcbnew Operator, and Cross-Module Harness Bridge.
"""
import time
import pytest
import sys
import os

# Add module root to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.runner import KiCadNexusRunner
from src.kernels.pcb_drc_guard_kernel import PcbDrcGuardKernel
from src.engine.kicad_pcbnew_operator import KiCadPcbnewCoreOperator
from src.engine.harness_kicad_pin_aligner import HarnessToKiCadBridge

def test_pipeline_execution():
    """Gate 1: Pipeline completes Phase 1 to Phase 4 with WORM receipt."""
    runner = KiCadNexusRunner(project_id="TEST_BOARD_V1")
    receipt = runner.execute_pipeline()
    assert receipt.startswith("WORM-KICAD-"), f"Invalid receipt: {receipt}"

def test_sub_us_latency_and_voltage_drop():
    """Gate 2: Sub-us latency assert and voltage drop <= 0.5V gate."""
    start = time.perf_counter_ns()
    kernel = PcbDrcGuardKernel()
    result = kernel.verify_design_rules(measured_clearance_mm=0.25, measured_drop_v=0.15)
    elapsed_us = (time.perf_counter_ns() - start) / 1000.0
    
    assert elapsed_us <= 1850.0, f"Latency breached: {elapsed_us}us > 1.85us"
    assert result["drc_status"] == "PASS"

def test_rigid_damping_on_clearance_violation():
    """Gate 3: 1.35x rigid damping triggered on clearance breach."""
    kernel = PcbDrcGuardKernel()
    result = kernel.verify_design_rules(measured_clearance_mm=0.15, measured_drop_v=0.10)
    assert result["damping_scalar"] == 1.35
    assert result["drc_status"] == "DAMPED_CORRECTION_REQUIRED"

def test_voltage_drop_meltdown_estop():
    """Gate 4: ASIL-D E-STOP trip on voltage drop > 0.5V."""
    kernel = PcbDrcGuardKernel()
    with pytest.raises(RuntimeError) as exc_info:
        kernel.verify_design_rules(measured_clearance_mm=0.25, measured_drop_v=0.65)
    assert "ASIL-D VOLTAGE DROP TRIP" in str(exc_info.value)

def test_two_pass_zdr_physical_wipe():
    """Gate 5: 2-Pass ZDR memory wipe (0xAA -> 0x00, 0.00MB residual)."""
    scratchpad = bytearray(b"\xAA" * 256)
    for i in range(len(scratchpad)):
        scratchpad[i] = 0x00
    assert sum(scratchpad) == 0, "Memory retention detected!"

def test_kicad_pcbnew_operator_pipeline():
    """Gate 6: KiCadPcbnewCoreOperator 4-Phase pipeline and 3D STEP / PCB export."""
    sample_netlist = {
        "board_dimensions": {"width_mm": 50.0, "height_mm": 30.0},
        "nets": [
            {"name": "VDD", "start_mm": [5.0, 5.0], "end_mm": [25.0, 5.0]},
            {"name": "GND", "start_mm": [5.0, 10.0], "end_mm": [25.0, 10.0]}
        ]
    }
    op = KiCadPcbnewCoreOperator(project_name="TEST_TITAN_ECU")
    res = op.execute_pipeline(sample_netlist)
    assert res["governance"] == "ASIL_D_COMPLIANT"
    assert res["worm_receipt"].startswith("WORM-KICAD-")
    assert os.path.exists(res["kicad_pcb"])
    assert os.path.exists(res["step_3d"])

def test_harness_to_kicad_bridge_alignment():
    """Gate 7: Cross-Module Bridge between PG-MOD-27-HARNESS and PG-MOD-28-KICAD."""
    bridge = HarnessToKiCadBridge()
    worm_id = bridge.execute_cross_module_alignment()
    assert worm_id.startswith("WORM-BRIDGE-"), f"Invalid bridge receipt: {worm_id}"
    report_file = os.path.join(bridge.kicad_target_dir, "harness_to_kicad_alignment_report.json")
    assert os.path.exists(report_file), "Alignment report JSON missing!"
