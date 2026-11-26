# -*- coding: utf-8 -*-
"""
Atomic Gate Verification Tests for PG-MOD-49 Diffusion Policy
"""
import sys
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

import pytest
from src.engine.diffusion_policy_engine import DiffusionPolicyEngine
from src.kernels.diffusion_policy_kernel import DiffusionPolicyKernel

def test_gate1_latency_budget():
    engine = DiffusionPolicyEngine()
    cond = [0.5, 0.2, 0.1]
    q = [0.0] * 12
    res = engine.execute_lifecycle(cond, q)
    assert res["status"] == "PASS"
    # Target budget <= 18.5 ms
    assert res["latency_ms"] <= 18.5, f"Latency {res['latency_ms']} ms exceeded 18.5ms!"

def test_gate2_action_chunking_shape():
    kernel = DiffusionPolicyKernel(n_dof=12, chunk_size=16)
    import numpy as np
    res = kernel.denoise_action_chunk(np.array([0.1]), np.zeros(12))
    chunk = res["action_chunk"]
    assert len(chunk) == 16, f"Expected 16 steps, got {len(chunk)}"
    assert len(chunk[0]) == 12, f"Expected 12 DOF, got {len(chunk[0])}"

def test_gate3_jerk_damping():
    kernel = DiffusionPolicyKernel(n_dof=12, chunk_size=16)
    kernel.max_jerk_threshold = 1.0  # Force jerk threshold lower to trigger damping
    import numpy as np
    res = kernel.denoise_action_chunk(np.array([5.0]), np.zeros(12))
    assert res["jerk_damped"] is True

def test_gate4_vram_estop():
    engine = DiffusionPolicyEngine(max_vram_gb=50.0)
    engine.current_vram_gb = 52.0  # Simulate overload
    res = engine.execute_lifecycle([0.1], [0.0]*12)
    assert res["status"] == "E_STOP_VRAM_OVERFLOW"

def test_gate5_zdr_zero_remnant():
    engine = DiffusionPolicyEngine()
    res = engine.execute_lifecycle([0.1], [0.0]*12)
    assert res["zdr_remnant_mb"] == 0.0
