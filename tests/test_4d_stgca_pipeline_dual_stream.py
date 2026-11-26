# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD-01 4D STGCA 運算流主管線雙流非同步掛載單元閉環測試
Gate-Before-Ship SOP Compliance (五大門禁 100% 驗收)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "04_功能模組庫_Level2_Modules" / "4d_spatiotemporal_anchor"
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

from pipeline_integration import (
    GEOMETRIC_RESIDUAL_LIMIT,
    RIGID_DAMPING_SCALAR,
    DualStreamSTGCAPipeline,
)

try:
    import torch
except ImportError:
    torch = None


def test_dual_stream_initialization():
    """[門禁 1/5] 非預設串流與事件宣告測試"""
    pipeline = DualStreamSTGCAPipeline(enable_telemetry_broadcast=False)
    assert pipeline.residual_threshold == GEOMETRIC_RESIDUAL_LIMIT
    assert pipeline.damping_factor == RIGID_DAMPING_SCALAR
    if pipeline.use_cuda:
        assert pipeline.main_inference_stream is not None
        assert pipeline.stgca_defense_stream is not None
        assert pipeline.main_inference_stream != pipeline.stgca_defense_stream
    else:
        assert pipeline.thread_pool is not None


def test_critic_33_percent_window_detection():
    """[門禁 2/5] Critic 33% 窗口非同步掛載判定測試"""
    pipeline = DualStreamSTGCAPipeline(enable_telemetry_broadcast=False)
    latents = torch.randn((1, 4, 16, 16, 16)) if torch else [0.0] * 64

    # total_steps = 10, 33% 窗口 step = 3
    out_step0 = pipeline.execute_async_step(latents, step_index=0, total_steps=10)
    out_step1 = pipeline.execute_async_step(latents, step_index=1, total_steps=10)
    out_step3 = pipeline.execute_async_step(latents, step_index=3, total_steps=10)

    assert out_step0.critic_window_hit is True
    assert out_step1.critic_window_hit is False
    assert out_step3.critic_window_hit is True


def test_golden_baseline_no_damping():
    """[門禁 3/5] 黃金基準工況 (e <= 0.25 零阻尼通行)"""
    pipeline = DualStreamSTGCAPipeline(enable_telemetry_broadcast=False)
    latents = torch.randn((2, 4, 16, 16, 16)) if torch else [0.0] * 64
    out = pipeline.execute_async_step(latents, step_index=1, total_steps=5, inject_anomaly=False)

    assert out.status == "PASS"
    assert out.is_damped is False
    assert out.damping_scalar == 1.0
    assert out.epipolar_residual <= GEOMETRIC_RESIDUAL_LIMIT


def test_anomaly_divergence_135x_damping():
    """[門禁 4/5] 幾何發散異常注入 (e > 0.25 觸發 1.35x 剛性幾何阻尼)"""
    pipeline = DualStreamSTGCAPipeline(enable_telemetry_broadcast=False)
    latents = torch.randn((2, 4, 16, 16, 16)) if torch else [0.0] * 64
    out = pipeline.execute_async_step(latents, step_index=1, total_steps=5, inject_anomaly=True)

    assert out.status == "PASS"
    assert out.is_damped is True
    assert out.damping_scalar == RIGID_DAMPING_SCALAR
    assert out.epipolar_residual > GEOMETRIC_RESIDUAL_LIMIT


def test_zdr_and_worm_audit():
    """[門禁 5/5] 2-Pass ZDR (0.00MB) 清零與 SHA-256 WORM 審計憑證生成"""
    pipeline = DualStreamSTGCAPipeline(enable_telemetry_broadcast=False)
    latents = torch.randn((1, 4, 8, 8, 8)) if torch else [0.0] * 32
    out = pipeline.execute_async_step(latents, step_index=1, total_steps=5)

    assert out.zdr_residual_mb == 0.00
    assert out.worm_receipt.startswith("WORM-4D-STGCA-")
    assert len(out.worm_receipt) >= 20
