# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD-38 ATMOS 運算流主管線雙流非同步掛載單元閉環測試
Gate-Before-Ship SOP Compliance (五大門禁 100% 驗收)
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_DIR = ROOT / "04_功能模組庫_Level2_Modules" / "MOD_ATMOS_PHYS_FIELD"
for m in list(sys.modules.keys()):
    if m == "src" or m.startswith("src."):
        del sys.modules[m]
if str(MOD_DIR) not in sys.path:
    sys.path.insert(0, str(MOD_DIR))

try:
    import torch
except ImportError:
    torch = None

from src.bridge.pipeline_integration import AtmosDualStreamBridge


def test_dual_stream_bridge_initialization():
    """[門禁 1/5] 非預設串流與雙流橋接初始化驗證"""
    bridge = AtmosDualStreamBridge(device="cpu")
    assert bridge.runner is not None
    assert bridge.device_str in ["cpu", "cuda"]
    if bridge.use_cuda:
        assert bridge.compute_stream is not None
        assert bridge.sync_event is not None
    else:
        assert bridge.compute_stream is None


def test_ingress_boundary_guard():
    """[門禁 2/5] Ingress 物理邊界哨兵門禁 (負降水量或無效值阻斷)"""
    bridge = AtmosDualStreamBridge(device="cpu")
    B, H, W = 1, 8, 8

    rain_neg = torch.full((B, 1, H, W), -5.0)
    wind = torch.zeros((B, 3, H, W))
    sigma = torch.full((B, 1, H, W), 0.01)
    water = torch.full((B, 1, H, W), 0.01)
    dist = torch.full((B, 1, H, W), 10.0)

    try:
        bridge.dispatch_non_blocking(rain_neg, wind, sigma, water, dist)
        raise AssertionError("Gate 2 failed: negative rainfall was not blocked")
    except ValueError:
        pass


def test_nominal_weather_dispatch():
    """[門禁 3/5] 常規大氣光學與風場雙流耦合 (阻尼 1.0x 正常通行)"""
    bridge = AtmosDualStreamBridge(device="cpu")
    B, H, W = 1, 16, 16

    rain = torch.full((B, 1, H, W), 25.0)
    wind = torch.zeros((B, 3, H, W))
    wind[:, 0, :, :] = 12.0  # 12 m/s breeze
    sigma = torch.full((B, 1, H, W), 0.01)
    water = torch.full((B, 1, H, W), 0.01)
    dist = torch.full((B, 1, H, W), 30.0)

    res = bridge.dispatch_non_blocking(rain, wind, sigma, water, dist)
    assert res["damping_scalar"] == 1.0
    assert "STREAM" in res["stream_mode"] or "SYNC" in res["stream_mode"]
    assert "optical_transmittance" in res
    assert "surface_friction_mu" in res


def test_extreme_storm_135x_damping():
    """[門禁 4/5] 極端風切變 (>55 m/s) 觸發 1.35x 剛性物理阻尼與 LoRA 樣本記錄"""
    bridge = AtmosDualStreamBridge(device="cpu")
    B, H, W = 1, 16, 16

    rain = torch.full((B, 1, H, W), 50.0)
    wind = torch.zeros((B, 3, H, W))
    wind[:, 0, :, :] = 62.0  # 62 m/s gale
    sigma = torch.full((B, 1, H, W), 0.02)
    water = torch.full((B, 1, H, W), 0.04)
    dist = torch.full((B, 1, H, W), 50.0)

    res = bridge.dispatch_non_blocking(rain, wind, sigma, water, dist)
    assert res["damping_scalar"] == 1.35
    assert res["evolution_telemetry"]["lora_sample_recorded"] is True


def test_zdr_and_worm_audit():
    """[門禁 5/5] 2-Pass ZDR (0.00MB) 清零與 SHA-256 WORM 審計收執"""
    bridge = AtmosDualStreamBridge(device="cpu")
    B, H, W = 1, 8, 8

    rain = torch.full((B, 1, H, W), 10.0)
    wind = torch.zeros((B, 3, H, W))
    sigma = torch.full((B, 1, H, W), 0.01)
    water = torch.full((B, 1, H, W), 0.005)
    dist = torch.full((B, 1, H, W), 15.0)

    res = bridge.dispatch_non_blocking(rain, wind, sigma, water, dist)
    assert res["zdr_verified"] is True
    assert res["zdr_residual_mb"] == 0.00
    assert "WORM-ATMOS38-EVO" in res["worm_receipt"]
