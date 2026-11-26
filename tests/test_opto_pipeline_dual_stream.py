# -*- coding: utf-8 -*-
"""
Tests for Step 1: Opto-Electro Coupling Pipeline Integration (Dual Stream)
"""

import sys
from pathlib import Path

import pytest
import torch

# Clean module cache for isolation
for m in list(sys.modules.keys()):
    if m == "src" or m.startswith("src."):
        del sys.modules[m]

mod_dir = Path(__file__).resolve().parent.parent / "04_功能模組庫_Level2_Modules"
module_root = mod_dir / "MOD_OPTO_ELECTRO_COUPLING"
if str(module_root) not in sys.path:
    sys.path.insert(0, str(module_root))

from src.bridge.pipeline_integration import OptoDualStreamBridge


@pytest.fixture
def opto_bridge():
    return OptoDualStreamBridge(device="cpu")


def test_dual_stream_initialization(opto_bridge):
    assert opto_bridge.runner is not None
    assert opto_bridge.device_str == "cpu"


def test_nominal_clear_atmosphere_dispatch(opto_bridge):
    ray_angles = torch.linspace(0.65, 0.75, 16)
    droplet_density = torch.full((16,), 500.0)
    plasma_dist = torch.full((16,), 100.0)

    res = opto_bridge.dispatch_non_blocking(
        ray_angles_rad=ray_angles,
        droplet_density_m3=droplet_density,
        plasma_dist=plasma_dist,
        sun_elevation_rad=0.5,
        peak_current_ka=10.0,
    )
    assert res["telemetry"]["phase"] == "PHASE_4_GOVERNANCE"
    assert res["telemetry"]["damping_factor"] == 1.0
    assert res["telemetry"]["zdr_residual_mb"] == 0.0


def test_droplet_mie_scattering_damping(opto_bridge):
    ray_angles = torch.linspace(0.65, 0.75, 16)
    droplet_density = torch.full((16,), 12000.0)  # Dense water mist!
    plasma_dist = torch.full((16,), 100.0)

    res = opto_bridge.dispatch_non_blocking(
        ray_angles_rad=ray_angles,
        droplet_density_m3=droplet_density,
        plasma_dist=plasma_dist,
        sun_elevation_rad=0.5,
        peak_current_ka=15.0,
    )
    assert res["telemetry"]["phase"] == "PHASE_4_GOVERNANCE"
    assert res["telemetry"]["zdr_residual_mb"] == 0.0


def test_plasma_lightning_current_coupling(opto_bridge):
    ray_angles = torch.linspace(0.65, 0.75, 16)
    droplet_density = torch.full((16,), 2000.0)
    plasma_dist = torch.full((16,), 50.0)

    res = opto_bridge.dispatch_non_blocking(
        ray_angles_rad=ray_angles,
        droplet_density_m3=droplet_density,
        plasma_dist=plasma_dist,
        sun_elevation_rad=0.4,
        peak_current_ka=95.0,  # Intense arc!
    )
    assert res["telemetry"]["phase"] == "PHASE_4_GOVERNANCE"
    assert res["telemetry"]["worm_receipt"].startswith("WORM-")


def test_zdr_zero_residual_audit(opto_bridge):
    ray_angles = torch.linspace(0.65, 0.75, 16)
    droplet_density = torch.full((16,), 800.0)
    plasma_dist = torch.full((16,), 100.0)

    res = opto_bridge.dispatch_non_blocking(
        ray_angles_rad=ray_angles,
        droplet_density_m3=droplet_density,
        plasma_dist=plasma_dist,
    )
    assert res["telemetry"]["zdr_residual_mb"] == 0.0
    assert res["telemetry"]["worm_receipt"] != ""
