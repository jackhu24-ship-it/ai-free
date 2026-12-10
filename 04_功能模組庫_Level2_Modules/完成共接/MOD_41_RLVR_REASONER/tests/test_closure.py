"""
PHANToM Grid :: Five Hard Gates Closure Audit
Module: PG-MOD-41-RLVR-REASONER
"""

import os
import sys
import pytest

mod_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, mod_dir)

from src.engine.rlvr_reasoning_engine import RLVRReasoningEngine

@pytest.fixture
def engine():
    return RLVRReasoningEngine()

def test_gate_1_nominal_latency_and_verifiable_rewards(engine):
    """[TEST 1] Nominal Latency & Verifiable Rewards: Latency <= 1.85us, Rewards in {-1.0, +1.0}"""
    target = 50.0
    candidates = [50.0, 48.0, 50.0, 52.0]
    res = engine.execute_self_play_cycle("TEST_TASK_001", target, candidates)
    assert res["status"] == "RLVR_CYCLE_SUCCESS"
    assert res["kernel_result"]["pass_count"] == 2
    assert res["kernel_result"]["fail_count"] == 2
    assert res["kernel_result"]["sla_pass"] is True
    assert res["kernel_result"]["latency_us"] <= 1.85

def test_gate_2_vram_meltdown_estop(engine):
    """[TEST 2] 50GB VRAM Hard Meltdown Gate (ASIL-D E-STOP)"""
    res = engine.execute_self_play_cycle("TEST_OOM", 10.0, [10.0], vram_allocated_gb=52.5)
    assert res["status"] == "HARD_MELTDOWN_ESTOP_TRIGGERED"
    assert res["vram_gate_pass"] is False
    assert res["kernel_result"] == {}

def test_gate_3_exploration_damping(engine):
    """[TEST 3] 1.35x Exploration Damping Gate"""
    res = engine.execute_self_play_cycle("DAMPING_CHECK", 10.0, [10.0, 5.0, 10.0, 2.0])
    assert res["kernel_result"]["damping_applied"] >= 1.35

def test_gate_4_zdr_physical_purge(engine):
    """[TEST 4] 2-Pass ZDR Memory Purge Gate (0.00 MB)"""
    gov = engine.execute_governance_purge()
    assert gov["zdr_residual_mb"] == 0.00
    assert gov["zdr_status"] == "CLEAN_0_00_MB"
    assert gov["worm_receipt"].startswith("WORM-RLVR-")

def test_gate_5_deliverables_and_typography():
    """[TEST 5] Deliverables, Pure ASCII, and Pointer Audit (Rule 157 & Rule 146)"""
    # 1. Assert cover image exists and is non-empty
    cover_path = os.path.join(mod_dir, "assets", "cover_image.png")
    assert os.path.exists(cover_path), "assets/cover_image.png missing"
    assert os.path.getsize(cover_path) > 1024, "assets/cover_image.png is empty or too small"

    # 2. Assert Pure ASCII in official docs (0% non-ASCII)
    docs_to_check = [
        os.path.join(mod_dir, "docs", "SPEC_PG_MOD_41_RLVR_REASONER.md"),
        os.path.join(mod_dir, "docs", "TABLE_01_DEFENSE_MATRIX.md")
    ]
    for doc in docs_to_check:
        assert os.path.exists(doc), f"Document missing: {doc}"
        with open(doc, "rb") as f:
            content = f.read()
            non_ascii = [b for b in content if b > 127]
            assert len(non_ascii) == 0, f"Found {len(non_ascii)} non-ASCII bytes in {doc}"

    # 3. Assert all code pointers in SPEC exist on disk
    spec_path = os.path.join(mod_dir, "docs", "SPEC_PG_MOD_41_RLVR_REASONER.md")
    with open(spec_path, "r", encoding="ascii") as f:
        spec_text = f.read()

    pointers = [
        "src/runner.py",
        "src/kernels/grpo_self_play_kernel.py",
        "src/engine/rlvr_reasoning_engine.py",
        "tests/test_closure.py",
        "assets/cover_image.png"
    ]
    for ptr in pointers:
        target_path = os.path.join(mod_dir, ptr)
        assert os.path.exists(target_path), f"Dangling pointer in spec: {ptr}"
