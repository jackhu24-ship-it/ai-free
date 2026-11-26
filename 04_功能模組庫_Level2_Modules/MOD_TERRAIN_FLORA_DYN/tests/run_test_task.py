# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-39-TERRAIN-FLORA-DYN
5-Gate Black-Box Stress, Evolution Loop & Closure Verification Suite
Compliance: Pure ASCII per Section 3.4.24.
"""

import os
import sys

import torch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.bridge.pipeline_integration import TerrainDualStreamBridge


def run_all_gates() -> None:
    bridge = TerrainDualStreamBridge(device="cpu")
    runner = bridge.runner
    B, H, W = 2, 16, 16

    # Gate 1: Ingress Physical Boundary Guard (Reject non-positive stiffness)
    try:
        bridge.dispatch_non_blocking(
            wind_ms=torch.zeros((B, 3, H, W)),
            water_depth_m=torch.zeros((B, 1, H, W)),
            canopy_stiffness_nm=torch.full((B, 1, H, W), -10.0),
            soil_porosity=torch.full((B, 1, H, W), 0.35),
        )
        raise AssertionError("Gate 1 failed: negative stiffness was not blocked")
    except ValueError:
        print("[GATE-1-PASS] Ingress rejected invalid negative canopy stiffness.")

    # Gate 2: Nominal Breeze + Shallow Puddle + Soil Friction Coupling
    wind_nom = torch.zeros((B, 3, H, W))
    wind_nom[:, 0, :, :] = 12.0
    water_nom = torch.full((B, 1, H, W), 0.02)
    stiff_nom = torch.full((B, 1, H, W), 450.0)
    porosity_nom = torch.full((B, 1, H, W), 0.40)

    res_nom = bridge.dispatch_non_blocking(wind_nom, water_nom, stiff_nom, porosity_nom)
    assert res_nom["damping_scalar"] == 1.0
    assert 0.14 < float(res_nom["terrain_friction_mu"].mean().item()) < 0.80
    assert float(res_nom["ripple_amplitude_m"].mean().item()) > 0.0
    print(f"[GATE-2-PASS] Nominal terrain/flora coupling converged | Mode={res_nom['stream_mode']}")

    # Gate 3: Gale Canopy Deflection (>0.7854 rad) 1.35x Damping Gate
    wind_gale = torch.zeros((B, 3, H, W))
    wind_gale[:, 0, :, :] = 45.0
    res_gale = bridge.dispatch_non_blocking(wind_gale, water_nom, stiff_nom, porosity_nom)
    assert res_gale["damping_scalar"] == 1.35, "Gate 3 failed: 1.35x damping not engaged"
    assert res_gale["evolution_telemetry"]["lora_sample_recorded"] is True
    print(
        "[GATE-3-PASS] Gale canopy bending (>45 deg) engaged 1.35x damping & recorded LoRA event."
    )

    # Gate 4: Evolution Stage Online Mud Friction Calibration (Evo-1)
    beta_before = runner.evolution.params["mud_decay_beta"]
    res_evo = bridge.dispatch_non_blocking(
        wind_nom, water_nom, stiff_nom, porosity_nom, observed_terrain_mu=0.22
    )
    beta_after = res_evo["evolution_telemetry"]["calibrated_mud_beta"]
    assert res_evo["evolution_telemetry"]["parameter_updated"] is True
    assert beta_after != beta_before, "Gate 4 failed: Evo-1 mud calibration did not update beta"
    assert 5.0 <= beta_after <= 45.0, "Gate 4 failed: Evo-1 beta escaped ASIL-D bounds"
    print(
        f"[GATE-4-PASS] Evolution loop calibrated mud beta ({beta_before} -> {beta_after}) & sealed LoRA buffer."
    )

    # Gate 5: 2-Pass ZDR 0.00MB Residual & WORM Audit Receipt Verification
    assert res_evo["zdr_verified"] is True
    assert res_evo["zdr_residual_mb"] == 0.0
    assert res_evo["worm_receipt"].startswith("WORM-TERRAIN39-EVO-")
    print(f"[GATE-5-PASS] 2-Pass ZDR 0.00MB residual verified | Receipt={res_evo['worm_receipt']}")
    print("[ ALL 5 TASKS PASSED - PG-MOD-39 EVOLUTION EDITION SEALED & PRODUCTION READY ]")


if __name__ == "__main__":
    run_all_gates()
