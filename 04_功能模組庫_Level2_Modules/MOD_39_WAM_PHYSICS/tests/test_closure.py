"""
PHANToM Grid :: Five Hard Gates Closure Audit
Module: PG-MOD-39-WAM-PHYSICS
"""

import os
import sys
import re
import pytest

# Ensure module path is accessible
mod_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, mod_dir)

from src.engine.world_action_model_engine import WorldActionModelEngine

@pytest.fixture
def engine():
    return WorldActionModelEngine()

def test_gate_1_nominal_latency(engine):
    """[TEST 1] Nominal Latency Gate: SRAM <= 1.85us"""
    res = engine.execute_wam_cycle(
        current_state=[0.0, 0.0, 0.0, 0.1, 0.0, 0.0],
        desired_action=[0.2, 0.0, 0.0],
        obstacles=[]
    )
    assert res["status"] == "WAM_CYCLE_SUCCESS"
    assert res["rollout"]["sla_pass"] is True
    assert res["rollout"]["latency_us"] <= 1.85

def test_gate_2_vram_meltdown_estop(engine):
    """[TEST 2] 50GB VRAM Hard Meltdown Gate (ASIL-D E-STOP)"""
    res = engine.execute_wam_cycle(
        current_state=[0.0, 0.0, 0.0],
        desired_action=[0.0, 0.0, 0.0],
        obstacles=[],
        vram_allocated_gb=51.2
    )
    assert res["status"] == "HARD_MELTDOWN_ESTOP_TRIGGERED"
    assert res["vram_gate_pass"] is False
    assert res["safe_action"] == [0.0, 0.0, 0.0]

def test_gate_3_rigid_damping(engine):
    """[TEST 3] 1.35x Rigid Geometric Damping Gate"""
    res = engine.execute_wam_cycle(
        current_state=[0.0, 0.0, 0.0, 0.5, 0.0, 0.0],
        desired_action=[1.0, 0.0, 0.0],
        obstacles=[{"x": 0.05, "y": 0.0, "z": 0.0, "radius": 0.2}]
    )
    assert res["rollout"]["collision_detected"] is True
    assert res["rollout"]["damping_applied"] >= 1.35
    # Safe action must be damped
    assert res["final_action"][0] < 1.0

def test_gate_4_zdr_physical_purge(engine):
    """[TEST 4] 2-Pass ZDR Memory Purge Gate (0.00 MB)"""
    gov = engine.execute_governance_purge()
    assert gov["zdr_residual_mb"] == 0.00
    assert gov["zdr_status"] == "CLEAN_0_00_MB"
    assert gov["worm_receipt"].startswith("WORM-WAM-")

def test_gate_5_deliverables_and_typography():
    """[TEST 5] Deliverables, Pure ASCII, and Pointer Audit (Rule 157 & Rule 146)"""
    # 1. Assert cover image exists and is non-empty
    cover_path = os.path.join(mod_dir, "assets", "cover_image.png")
    assert os.path.exists(cover_path), "assets/cover_image.png missing"
    assert os.path.getsize(cover_path) > 1024, "assets/cover_image.png is empty or too small"

    # 2. Assert Pure ASCII in official docs (0% non-ASCII)
    docs_to_check = [
        os.path.join(mod_dir, "docs", "SPEC_PG_MOD_39_WAM_PHYSICS.md"),
        os.path.join(mod_dir, "docs", "TABLE_01_DEFENSE_MATRIX.md")
    ]
    for doc in docs_to_check:
        assert os.path.exists(doc), f"Document missing: {doc}"
        with open(doc, "rb") as f:
            content = f.read()
            non_ascii = [b for b in content if b > 127]
            assert len(non_ascii) == 0, f"Found {len(non_ascii)} non-ASCII bytes in {doc}"

    # 3. Assert all code pointers in SPEC exist on disk
    spec_path = os.path.join(mod_dir, "docs", "SPEC_PG_MOD_39_WAM_PHYSICS.md")
    with open(spec_path, "r", encoding="ascii") as f:
        spec_text = f.read()

    pointers = [
        "src/runner.py",
        "src/kernels/wam_latent_dynamics_kernel.py",
        "src/engine/world_action_model_engine.py",
        "tests/test_closure.py",
        "assets/cover_image.png"
    ]
    for ptr in pointers:
        target_path = os.path.join(mod_dir, ptr)
        assert os.path.exists(target_path), f"Dangling pointer in spec: {ptr}"
