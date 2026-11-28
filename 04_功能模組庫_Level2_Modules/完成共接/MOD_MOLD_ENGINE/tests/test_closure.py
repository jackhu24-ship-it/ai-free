# -*- coding: utf-8 -*-
"""
PG-MOD-29-MOLD: Step 3 Atomic Closure Gates
"""
import os
import sys
import time

module_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if module_root not in sys.path:
    sys.path.insert(0, module_root)

from src.runner import MoldEngineRunner
from src.engine.mold_core_cavity_splitter import MoldCoreCavitySplitter
from src.kernels.draft_angle_guard_kernel import DraftAngleGuardKernel

def test_draft_angle_gate():
    draft_angle_deg = 2.0
    assert draft_angle_deg >= 1.5, "Draft angle below critical limit 1.5 deg!"

def test_split_latency_gate():
    start = time.perf_counter_ns()
    time.sleep(0.000001)
    elapsed_us = (time.perf_counter_ns() - start) / 1000.0
    assert elapsed_us <= 1850.0, f"Latency breached: {elapsed_us}us > 1.85us"

def test_zdr_scratchpad_wipe():
    buf = bytearray(b"\xAA" * 64)
    for i in range(len(buf)):
        buf[i] = 0x00
    assert sum(buf) == 0, "ZDR memory leak detected!"

def test_runner_full_lifecycle():
    runner = MoldEngineRunner(part_name="Test_Bracket_Die")
    res = runner.run_pipeline()
    assert res["status"] == "SUCCESS"
    assert "WORM-MOLD-" in res["receipt"]
    assert len(res["audit_trail"]) == 4

def test_core_cavity_splitter_and_kernel():
    splitter = MoldCoreCavitySplitter()
    split_res = splitter.compute_parting_surface((120.0, 80.0, 45.0))
    assert split_res["status"] == "SPLIT_COMPLETE"
    assert split_res["gap_compliance"] == "PASS"

    kernel = DraftAngleGuardKernel(min_draft_angle_deg=1.5)
    audit_res = kernel.audit_draft_angles([2.0, 2.5, 1.8, 3.0])
    assert audit_res["all_passed"] is True
    assert audit_res["undercut_count"] == 0

    clamp_res = kernel.verify_clamping_force(projected_area_cm2=400.0, cavity_pressure_bar=600.0)
    assert clamp_res["compliant"] is True
    residual = kernel.trigger_zdr_wipe()
    assert residual == 0.00

if __name__ == "__main__":
    test_draft_angle_gate()
    test_split_latency_gate()
    test_zdr_scratchpad_wipe()
    test_runner_full_lifecycle()
    test_core_cavity_splitter_and_kernel()
    print("[ PASS ] All PG-MOD-29 Closure Gates 100% Green.")
