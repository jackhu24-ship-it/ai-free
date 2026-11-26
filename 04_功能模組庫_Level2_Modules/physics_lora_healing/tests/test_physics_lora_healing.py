# -*- coding: utf-8 -*-
"""
Atomic Gate Verification Tests for PG-MOD-50 Physics-LoRA Self-Healing
"""
import sys
from pathlib import Path
MODULE_ROOT = Path(__file__).resolve().parent.parent
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

import pytest
import numpy as np
from src.engine.physics_lora_engine import PhysicsLoRAEngine
from src.kernels.physics_lora_kernel import PhysicsLoRAKernel

def test_gate1_10_step_convergence():
    kernel = PhysicsLoRAKernel(in_features=12, out_features=12, rank=4, alpha=8.0)
    state = np.ones(12, dtype=np.float32) * 0.5
    residual = np.ones(12, dtype=np.float32) * 0.18  # > 3-Sigma error
    res = kernel.online_self_heal_10_steps(residual, state)
    assert res["converged"] is True, f"Loss {res['final_loss']} did not converge < 0.05"
    assert res["final_loss"] < 0.05

def test_gate2_latency_budget():
    kernel = PhysicsLoRAKernel()
    state = np.ones(12, dtype=np.float32) * 0.5
    residual = np.ones(12, dtype=np.float32) * 0.18
    res = kernel.online_self_heal_10_steps(residual, state)
    # Budget <= 12.5 ms
    assert res["latency_ms"] <= 12.5, f"10-step latency {res['latency_ms']}ms exceeded 12.5ms!"

def test_gate3_sram_zero_alloc_footprint():
    kernel = PhysicsLoRAKernel()
    sram_mb = kernel.get_memory_footprint_mb()
    # Hard limit <= 2.0 MB
    assert sram_mb <= 2.0, f"SRAM footprint {sram_mb}MB exceeded 2.0MB!"

def test_gate4_vram_estop():
    engine = PhysicsLoRAEngine(max_vram_gb=50.0)
    engine.current_vram_gb = 53.5  # Simulate VRAM surge
    res = engine.execute_lifecycle([0.1]*12, [0.3]*12, [0.1]*12)
    assert res["status"] == "E_STOP_VRAM_OVERFLOW"

def test_gate5_zdr_zero_remnant():
    engine = PhysicsLoRAEngine()
    res = engine.execute_lifecycle([0.1]*12, [0.3]*12, [0.1]*12)
    assert res["zdr_remnant_mb"] == 0.0
