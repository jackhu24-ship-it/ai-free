# -*- coding: utf-8 -*-
"""
Tests for Step 1: Env Chassis Defense Bus Pipeline Integration (Dual Stream)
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
module_root = mod_dir / "MOD_ENV_CHASSIS_BUS"
if str(module_root) not in sys.path:
    sys.path.insert(0, str(module_root))

from src.bridge.pipeline_integration import EnvChassisBusDualStreamBridge


@pytest.fixture
def bridge():
    return EnvChassisBusDualStreamBridge(device="cpu")


def test_dual_stream_initialization(bridge):
    assert bridge.router is not None
    assert bridge.device_str == "cpu"


def test_nominal_cruise_arbitration(bridge):
    atmos_out = {
        "optical_transmittance": torch.tensor([0.95]),
        "surface_friction_mu": torch.tensor([0.85]),
        "max_wind_ms": 12.0,
    }
    terrain_out = {
        "terrain_friction_mu": torch.tensor([0.82]),
        "max_deflection_rad": 0.1,
    }
    res = bridge.dispatch_non_blocking(atmos_out, terrain_out)
    assert res["status"] == "BUS_ARBITRATION_SEALED"
    assert len(res["active_routes"]) == 0
    assert res["telemetry_summary"]["damping_scalar"] == 1.0


def test_hydroplaning_mud_slip_damping(bridge):
    atmos_out = {
        "optical_transmittance": torch.tensor([0.85]),
        "surface_friction_mu": torch.tensor([0.15]),  # Hydroplaning!
        "max_wind_ms": 15.0,
    }
    terrain_out = {
        "terrain_friction_mu": torch.tensor([0.18]),  # Mud slip!
        "max_deflection_rad": 0.1,
    }
    res = bridge.dispatch_non_blocking(atmos_out, terrain_out)
    assert "ROUTE-02-HYDROPLANING-AND-MUD-SLIP" in res["active_routes"]
    assert res["telemetry_summary"]["damping_scalar"] == 1.35
    assert res["telemetry_summary"]["foc_torque_nm"] == 85.0


def test_optical_whiteout_radar_switch(bridge):
    atmos_out = {
        "optical_transmittance": torch.tensor([0.18]),  # Whiteout fog!
        "surface_friction_mu": torch.tensor([0.80]),
        "max_wind_ms": 10.0,
    }
    terrain_out = {
        "terrain_friction_mu": torch.tensor([0.75]),
        "max_deflection_rad": 0.05,
    }
    res = bridge.dispatch_non_blocking(atmos_out, terrain_out)
    assert "ROUTE-01-OPTICAL-DEGRADATION" in res["active_routes"]
    assert res["bus_id"] == "PG-MOD-40-ENV-CHASSIS-BUS"


def test_crosswind_shear_and_ppm_lock(bridge):
    atmos_out = {
        "optical_transmittance": torch.tensor([0.80]),
        "surface_friction_mu": torch.tensor([0.65]),
        "max_wind_ms": 62.0,  # Extreme crosswind!
    }
    terrain_out = {
        "terrain_friction_mu": torch.tensor([0.60]),
        "max_deflection_rad": 0.85,  # Canopy bend!
    }
    res = bridge.dispatch_non_blocking(atmos_out, terrain_out)
    assert "ROUTE-03-EXTREME-CROSSWIND-SHEAR" in res["active_routes"]
    assert res["telemetry_summary"]["damping_scalar"] == 1.35
    assert res["telemetry_summary"]["lock_ppm_vault_checkpoint"] is True
