# -*- coding: utf-8 -*-
"""
Tests for Step 3: Opto-Electro Coupling Synaptic LoRA Closure Engine
"""

import os
import sys
from pathlib import Path

import pytest

# Clean module cache for isolation
for m in list(sys.modules.keys()):
    if m == "src" or m.startswith("src."):
        del sys.modules[m]

mod_dir = Path(__file__).resolve().parent.parent / "04_功能模組庫_Level2_Modules"
module_root = mod_dir / "MOD_OPTO_ELECTRO_COUPLING"
if str(module_root) not in sys.path:
    sys.path.insert(0, str(module_root))

from src.bridge.synaptic_lora_closure import OptoSynapticLoRAClosure


@pytest.fixture
def lora_engine(tmp_path):
    return OptoSynapticLoRAClosure(rank=8, lora_alpha=16, state_dir=str(tmp_path))


def test_harvest_trajectories_format(lora_engine):
    trajs = lora_engine.harvest_trajectories(24)
    assert len(trajs) == 24
    sample = trajs[0]
    assert "trajectory_id" in sample
    assert "input" in sample
    assert "output" in sample
    assert "droplet_density_m3" in sample["input"]


def test_dataset_export_jsonl(lora_engine, tmp_path):
    target_file = str(tmp_path / "synaptic_lora_dataset.jsonl")
    out_path = lora_engine.export_dataset_jsonl(target_file)
    assert os.path.exists(out_path)
    with open(out_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    assert len(lines) == 24


def test_synaptic_lora_weights_injection(lora_engine):
    norm_base, norm_delta = lora_engine.inject_synaptic_lora_weights()
    assert norm_base > 0.0
    assert norm_delta > 0.0
    assert lora_engine.weights_injected is True


def test_prompt_slimming_tokens_ratio(lora_engine):
    lora_engine.inject_synaptic_lora_weights()
    stats = lora_engine.get_slimming_stats()
    assert stats["slimming_ratio_percent"] >= 90.0
    assert stats["internalized"] is True


def test_intuitive_inference_and_zdr_audit(lora_engine):
    res = lora_engine.intuitive_inference(
        droplet_density_m3=7200.0,
        peak_current_ka=95.0,
    )
    assert res["status"] == "SYNAPTIC_INTUITIVE_INFERENCE_SEALED"
    assert res["is_sensor_blind"] is True
    assert res["lens_air_blast"] is True
    assert res["radar_handover"] is True
    assert res["damping_factor"] == 1.35
    assert res["max_speed_kmh"] == 25.0
    assert res["worm_audit_receipt"].startswith("SHA256:")
