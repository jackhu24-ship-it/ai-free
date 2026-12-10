# -*- coding: utf-8 -*-
"""
Tests for Step 2: Env Chassis Defense Bus Actuation & Safety Reflex Bridge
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

from src.bridge.actuation_safety_reflex_bridge import EnvChassisActuationSafetyReflexBridge


@pytest.fixture
def reflex_bridge():
    return EnvChassisActuationSafetyReflexBridge(device="cpu")


def test_canfd_telemetry_encoding_64b(reflex_bridge):
    payload = reflex_bridge.encode_canfd_telemetry(
        min_transmittance=0.88,
        effective_mu=0.75,
        max_wind_ms=20.0,
        damping_scalar=1.0,
        foc_torque_nm=120.0,
        lock_ppm=False,
    )
    assert len(payload) == 64
    assert isinstance(payload, bytes)


def test_someip_notification_packet(reflex_bridge):
    packet = reflex_bridge.encode_someip_notification("ROUTE-02-HYDROPLANING", 0.18)
    assert len(packet) >= 16
    assert b"ROUTE-02" in packet


def test_normal_cruise_reflex_no_interrupt(reflex_bridge):
    atmos_out = {
        "optical_transmittance": torch.tensor([0.90]),
        "surface_friction_mu": torch.tensor([0.80]),
        "max_wind_ms": 10.0,
    }
    terrain_out = {
        "terrain_friction_mu": torch.tensor([0.78]),
        "max_deflection_rad": 0.05,
    }
    res = reflex_bridge.execute_safety_reflex(atmos_out, terrain_out)
    assert res["status"] == "CHASSIS_REFLEX_DISPATCHED"
    assert res["is_critical_hazard"] is False
    assert res["interrupt_frame"] is None
    assert res["pilot_actuation"]["mode"] == "CRUISE_FOLLOW"


def test_hydroplaning_emergency_crawl_interrupt(reflex_bridge):
    atmos_out = {
        "optical_transmittance": torch.tensor([0.85]),
        "surface_friction_mu": torch.tensor([0.12]),  # Hydroplaning hazard!
        "max_wind_ms": 15.0,
    }
    terrain_out = {
        "terrain_friction_mu": torch.tensor([0.15]),
        "max_deflection_rad": 0.1,
    }
    res = reflex_bridge.execute_safety_reflex(atmos_out, terrain_out)
    assert res["is_critical_hazard"] is True
    assert res["interrupt_frame"] is not None
    assert res["interrupt_frame"]["priority"] == "ASIL_D_HARDWARE_INTERRUPT"
    assert res["pilot_actuation"]["mode"] == "EMERGENCY_LOW_TRACTION_CRAWL"
    assert res["pilot_actuation"]["differential_lock"] is True
    assert res["pilot_actuation"]["max_speed_kmh"] == 25.0


def test_extreme_crosswind_steering_compensation(reflex_bridge):
    atmos_out = {
        "optical_transmittance": torch.tensor([0.70]),
        "surface_friction_mu": torch.tensor([0.50]),
        "max_wind_ms": 58.0,  # Extreme crosswind!
    }
    terrain_out = {
        "terrain_friction_mu": torch.tensor([0.50]),
        "max_deflection_rad": 0.80,
    }
    res = reflex_bridge.execute_safety_reflex(atmos_out, terrain_out)
    assert res["is_critical_hazard"] is True
    assert res["pilot_actuation"]["mode"] == "CROSSWIND_SHEAR_COMPENSATION"
    assert res["pilot_actuation"]["steering_compensation_deg"] == -7.5
    assert res["worm_audit_receipt"].startswith("SHA256:")
