"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
Unit Test Suite for AtmosPhysicsFieldRunner
Compliance: ASIL-D Hard Gate | 2-Pass ZDR Purge | 1.35x Damping
"""

import sys
from pathlib import Path

import pytest
import torch

# Add src/engine to sys.path
ENGINE_DIR = Path(__file__).resolve().parent.parent / "src" / "engine"
sys.path.insert(0, str(ENGINE_DIR))

from atmos_physics_runner import AtmosPhysicsFieldRunner  # noqa: E402


def test_phase1_ingress_validation():
    runner = AtmosPhysicsFieldRunner(device="cpu")
    B, H, W = 1, 8, 8

    # 1. Negative rainfall check
    rain_neg = torch.full((B, 1, H, W), -5.0)
    wind = torch.zeros((B, 3, H, W))
    sigma = torch.full((B, 1, H, W), 0.01)
    water = torch.full((B, 1, H, W), 0.01)
    dist = torch.full((B, 1, H, W), 10.0)

    with pytest.raises(ValueError, match="Physical boundary violation"):
        runner.execute(rain_neg, wind, sigma, water, dist)

    # 2. NaN check
    rain_nan = torch.full((B, 1, H, W), float("nan"))
    with pytest.raises(ValueError, match="NaN or Inf detected"):
        runner.execute(rain_nan, wind, sigma, water, dist)


def test_phase3_compute_physical_coupling():
    runner = AtmosPhysicsFieldRunner(device="cpu")
    B, H, W = 1, 16, 16

    rain = torch.full((B, 1, H, W), 30.0)
    wind = torch.zeros((B, 3, H, W))
    wind[:, 0, :, :] = 15.0  # 15 m/s wind
    sigma = torch.full((B, 1, H, W), 0.02)
    water = torch.full((B, 1, H, W), 0.05)  # 50mm water
    dist = torch.full((B, 1, H, W), 20.0)

    res = runner.execute(rain, wind, sigma, water, dist)

    # Assertions on physical outputs
    assert res["max_wind_ms"] == 15.0
    assert res["damping_applied"] == 1.0  # Under 55 m/s, damping is 1.0
    assert 0.18 <= res["surface_friction_mu"].mean().item() <= 0.85
    assert 0.0 <= res["optical_transmittance"].mean().item() <= 1.0
    assert res["zdr_residual_mb"] == 0.0
    assert res["worm_receipt"].startswith("WORM-ATMOS38-")


def test_hard_wind_limit_damping():
    runner = AtmosPhysicsFieldRunner(device="cpu")
    B, H, W = 1, 8, 8

    rain = torch.full((B, 1, H, W), 50.0)
    wind = torch.zeros((B, 3, H, W))
    wind[:, 0, :, :] = 65.0  # 65 m/s hurricane force wind > 55 m/s limit
    sigma = torch.full((B, 1, H, W), 0.03)
    water = torch.full((B, 1, H, W), 0.02)
    dist = torch.full((B, 1, H, W), 30.0)

    res = runner.execute(rain, wind, sigma, water, dist)

    # Assert that 1.35x damping was strictly engaged
    assert res["max_wind_ms"] == 65.0
    assert res["damping_applied"] == 1.35
    assert res["zdr_residual_mb"] == 0.0


def test_2pass_zdr_physical_wipe():
    runner = AtmosPhysicsFieldRunner(device="cpu")
    B, H, W = 1, 4, 4

    rain = torch.full((B, 1, H, W), 10.0)
    wind = torch.zeros((B, 3, H, W))
    sigma = torch.full((B, 1, H, W), 0.01)
    water = torch.full((B, 1, H, W), 0.005)
    dist = torch.full((B, 1, H, W), 15.0)

    res = runner.execute(rain, wind, sigma, water, dist)
    assert res["zdr_residual_mb"] == 0.0


if __name__ == "__main__":
    print(">>> Running test_atmos_physics_runner...")
    test_phase1_ingress_validation()
    print("  [1/4] Phase 1 Ingress Validation: PASS")
    test_phase3_compute_physical_coupling()
    print("  [2/4] Phase 3 Physical Coupling: PASS")
    test_hard_wind_limit_damping()
    print("  [3/4] 1.35x Wind Shear Damping: PASS")
    test_2pass_zdr_physical_wipe()
    print("  [4/4] 2-Pass ZDR Memory Purge: PASS")
    print("=" * 60)
    print("🎉 [100% ALL GREEN] PG-MOD-38-ATMOS-PHYS-FIELD Unit Tests Passed!")
    print("=" * 60)
