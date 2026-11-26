# -*- coding: utf-8 -*-
"""
Tests for Step 2: Opto-Electro Coupling Actuation & Safety Reflex Bridge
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

from src.bridge.actuation_safety_reflex_bridge import OptoActuationSafetyReflexBridge


@pytest.fixture
def reflex_bridge():
    return OptoActuationSafetyReflexBridge(device="cpu")


def test_canfd_telemetry_encoding_64b(reflex_bridge):
    payload = reflex_bridge.encode_canfd_telemetry(
        mean_radiance=0.88,
        droplet_density=1200.0,
        plasma_peak_ka=25.0,
        damping_scalar=1.0,
        visibility_m=220.0,
        lens_wash_active=False,
    )
    assert len(payload) == 64
    assert isinstance(payload, bytes)


def test_someip_notification_packet(reflex_bridge):
    packet = reflex_bridge.encode_someip_notification("OPTICAL_CLEAR", 350.0)
    assert len(packet) >= 16
    assert b"OPTICAL_CLEAR" in packet


def test_normal_cruise_reflex_no_interrupt(reflex_bridge):
    ray_angles = torch.linspace(0.65, 0.75, 16)
    droplet_density = torch.full((16,), 800.0)
    plasma_dist = torch.full((16,), 100.0)

    res = reflex_bridge.execute_safety_reflex(
        ray_angles_rad=ray_angles,
        droplet_density_m3=droplet_density,
        plasma_dist=plasma_dist,
        peak_current_ka=10.0,
    )
    assert res["status"] == "OPTO_REFLEX_DISPATCHED"
    assert res["is_sensor_blind"] is False
    assert res["interrupt_frame"] is None
    assert res["pilot_actuation"]["mode"] == "CAMERA_LIDAR_FUSION_NOMINAL"


def test_heavy_mist_lens_wash_and_radar_handover(reflex_bridge):
    ray_angles = torch.linspace(0.65, 0.75, 16)
    droplet_density = torch.full((16,), 8500.0)  # Dense mist sensor occlusion!
    plasma_dist = torch.full((16,), 100.0)

    res = reflex_bridge.execute_safety_reflex(
        ray_angles_rad=ray_angles,
        droplet_density_m3=droplet_density,
        plasma_dist=plasma_dist,
        peak_current_ka=15.0,
    )
    assert res["is_sensor_blind"] is True
    assert res["interrupt_frame"] is not None
    assert res["interrupt_frame"]["priority"] == "ASIL_D_HARDWARE_INTERRUPT"
    assert res["pilot_actuation"]["mode"] == "RADAR_ULTRASONIC_PRIMARY_FALLBACK"
    assert res["pilot_actuation"]["lens_air_blast"] is True
    assert res["pilot_actuation"]["radar_handover"] is True
    assert res["pilot_actuation"]["damping_applied"] == 1.35
    assert res["pilot_actuation"]["max_speed_kmh"] == 25.0


def test_lightning_emp_blindness_crawl(reflex_bridge):
    ray_angles = torch.linspace(0.65, 0.75, 16)
    droplet_density = torch.full((16,), 1500.0)
    plasma_dist = torch.full((16,), 30.0)

    res = reflex_bridge.execute_safety_reflex(
        ray_angles_rad=ray_angles,
        droplet_density_m3=droplet_density,
        plasma_dist=plasma_dist,
        peak_current_ka=110.0,  # EMP Arc Blindness!
    )
    assert res["is_sensor_blind"] is True
    assert res["pilot_actuation"]["radar_handover"] is True
    assert res["worm_audit_receipt"].startswith("SHA256:")
