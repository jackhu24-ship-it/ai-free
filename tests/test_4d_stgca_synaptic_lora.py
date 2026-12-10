# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD-01 4D STGCA ✕ Synaptic LoRA 升級閉環測試
Gate-Before-Ship SOP Compliance (五大門禁 100% 驗收)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "04_功能模組庫_Level2_Modules" / "4d_spatiotemporal_anchor"
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from synaptic_lora_closure import (
    RIGID_DAMPING_SCALAR,
    SynapticLoRAClosureEngine,
)


def test_harvest_trajectories_format():
    """[門禁 1/5] 軌跡採集與 Alpaca 格式微調數據結構測試"""
    engine = SynapticLoRAClosureEngine(enable_telemetry=False)
    trajs = engine.harvest_trajectories(count=15)

    assert len(trajs) == 15
    for t in trajs:
        alpaca = t.to_alpaca_format()
        assert "instruction" in alpaca
        assert "input" in alpaca
        assert "output" in alpaca
        assert "<thought>" in alpaca["output"]
        assert "</thought>" in alpaca["output"]


def test_dataset_export_jsonl(tmp_path: Path):
    """[門禁 2/5] JSONL 資料集落盤導出與無損性測試"""
    engine = SynapticLoRAClosureEngine(enable_telemetry=False)
    trajs = engine.harvest_trajectories(count=10)
    out_file = tmp_path / "test_synaptic_lora.jsonl"
    count = engine.export_dataset_jsonl(trajs, str(out_file))

    assert count == 10
    assert out_file.exists()
    lines = out_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 10


def test_synaptic_lora_weights_injection():
    """[門禁 3/5] LoRA 權重注入微調 (W_lora = scaling * B * A) 與範數偏移測試"""
    engine = SynapticLoRAClosureEngine(enable_telemetry=False)
    trajs = engine.harvest_trajectories(count=12)
    norm_delta = engine.train_synaptic_weights(trajs)

    assert norm_delta > 0.0
    assert engine.config.r == 8
    assert engine.config.scaling == 2.0  # alpha=16, r=8 -> scaling=2.0


def test_prompt_slimming_tokens_ratio():
    """[門禁 4/5] 提示詞極限瘦身率 (Tokens Saved Ratio > 95%) 測試"""
    engine = SynapticLoRAClosureEngine(enable_telemetry=False)
    out = engine.intuitive_inference(residual=0.045)

    assert out.status == "PASS"
    assert out.original_prompt_tokens > 1200
    assert out.slid_prompt_tokens < 60
    assert out.prompt_tokens_saved_ratio >= 0.95  # 節省超過 95% Tokens！


def test_intuitive_inference_and_zdr_audit():
    """[門禁 5/5] 直覺神經決策 (殘差發散觸發 1.35x 阻尼) ✕ 2-Pass ZDR (0.00MB) 清零"""
    engine = SynapticLoRAClosureEngine(enable_telemetry=False)

    # 常態測試
    out_normal = engine.intuitive_inference(residual=0.045)
    assert out_normal.is_damped is False
    assert out_normal.damping_scalar == 1.0
    assert out_normal.intuitive_action == "CRUISE_FOLLOW"

    # 發散異常測試
    out_divergent = engine.intuitive_inference(residual=0.428)
    assert out_divergent.is_damped is True
    assert out_divergent.damping_scalar == RIGID_DAMPING_SCALAR
    assert out_divergent.intuitive_action == "EMERGENCY_HARD_BRAKE"

    # ZDR 物理清零與 SHA-256 WORM 憑證
    assert out_divergent.zdr_residual_mb == 0.00
    assert out_divergent.worm_receipt.startswith("WORM-LORA-SYNAPTIC-")
