# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD-39 TERRAIN ✕ Synaptic LoRA 升級閉環單元測試
Gate-Before-Ship SOP Compliance (五大門禁 100% 驗收)
"""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "04_功能模組庫_Level2_Modules" / "MOD_TERRAIN_FLORA_DYN"
for m in list(sys.modules.keys()):
    if m == "src" or m.startswith("src."):
        del sys.modules[m]
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from src.bridge.synaptic_lora_closure import (
    SynapticLoRAEngine,
)


def test_harvest_trajectories_diversity():
    """[門禁 1/5] 地形與植被因果軌跡採集多樣性驗證 (24 筆全工況)"""
    engine = SynapticLoRAEngine()
    samples = engine.harvest_trajectories()

    assert len(samples) == 24
    nom_count = sum(
        1
        for s in samples
        if not s.is_canopy_critical and not s.is_mud_critical and s.soil_porosity < 0.40
    )
    wet_count = sum(
        1
        for s in samples
        if not s.is_canopy_critical and not s.is_mud_critical and s.soil_porosity >= 0.40
    )
    crit_count = sum(1 for s in samples if s.is_canopy_critical or s.is_mud_critical)

    assert nom_count == 8
    assert wet_count == 8
    assert crit_count == 8


def test_dataset_jsonl_export():
    """[門禁 2/5] Alpaca/ShareGPT 格式微調集導出與欄位完整性驗證"""
    engine = SynapticLoRAEngine()
    samples = engine.harvest_trajectories()
    dataset_file = engine.export_dataset_jsonl(samples)

    assert os.path.exists(dataset_file)
    with open(dataset_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    assert len(lines) == 24

    first_entry = json.loads(lines[0])
    assert "instruction" in first_entry
    assert "input" in first_entry
    assert "output" in first_entry


def test_lora_weights_injection():
    """[門禁 3/5] 核心大腦 LoRA 權重矩陣注入 (W + scale*B*A) 與 Frobenius Norm 偏移"""
    engine = SynapticLoRAEngine()
    res = engine.inject_synaptic_lora_weights(dim=64)

    assert res["status"] == "LORA_WEIGHTS_INJECTED"
    assert res["rank"] == 8
    assert res["scaling"] == 2.0
    assert res["frobenius_norm"] > 0.05
    assert "terrain_flora_gate" in res["target_modules"]


def test_prompt_slimming_ratio():
    """[門禁 4/5] 外部提示詞極限瘦身率 (>95%) 驗證"""
    engine = SynapticLoRAEngine()
    slimming = engine.evaluate_prompt_slimming()

    assert slimming["slimming_ratio_percent"] >= 95.0
    assert slimming["slid_tokens_approx"] < 50


def test_full_closure_and_zdr_receipt():
    """[門禁 5/5] Step 3 完整閉環、2-Pass ZDR (0.00MB) 清零與 WORM 審計收執"""
    engine = SynapticLoRAEngine()
    closure = engine.run_full_closure()

    assert closure["status"] == "PASS"
    assert closure["samples_harvested"] == 24
    assert closure["zdr_remaining_mb"] == 0.00
    assert "WORM-TERRAIN-LORA" in closure["worm_receipt"]
    assert len(closure["audit_hash"]) == 64
