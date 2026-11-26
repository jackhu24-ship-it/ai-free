# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
5-Gate Black-Box Stress, Three-Layer Evolution Loop & Closure Verification Suite
Compliance: Pure ASCII per Section 3.4.24.
"""

import os
import sys

import torch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.bridge.pipeline_integration import AtmosDualStreamBridge


def run_five_gates() -> None:
    bridge = AtmosDualStreamBridge(device="cpu")
    runner = bridge.runner
    B, H, W = 2, 16, 16

    # Gate 1: Ingress Physical Boundary Guard
    try:
        bridge.dispatch_non_blocking(
            rainfall_mmh=torch.full((B, 1, H, W), -5.0),
            wind_ms=torch.zeros((B, 3, H, W)),
            sigma_extinction=torch.full((B, 1, H, W), 0.01),
            water_depth_m=torch.zeros((B, 1, H, W)),
            distance_m=torch.full((B, 1, H, W), 20.0),
        )
        raise AssertionError("Gate 1 failed: negative rainfall was not blocked")
    except ValueError:
        print("[GATE-1-PASS] Ingress sentinel blocked negative physical boundary.")

    # Gate 2: Evo-2 Dual-Stream Nominal Benchmark
    rain_nom = torch.full((B, 1, H, W), 30.0)
    wind_nom = torch.zeros((B, 3, H, W))
    wind_nom[:, 0, :, :] = 18.0
    sigma_nom = torch.full((B, 1, H, W), 0.012)
    water_nom = torch.full((B, 1, H, W), 0.015)
    dist_nom = torch.full((B, 1, H, W), 40.0)

    res_nom = bridge.dispatch_non_blocking(rain_nom, wind_nom, sigma_nom, water_nom, dist_nom)
    assert res_nom["damping_scalar"] == 1.0
    assert "STREAM" in res_nom["stream_mode"] or "SYNC" in res_nom["stream_mode"]
    print(
        f"[GATE-2-PASS] Evo-2 Dual-Stream nominal dispatch converged | Mode={res_nom['stream_mode']}"
    )

    # Gate 3: Extreme Storm Wind Shear (>55 m/s) 1.35x Damping & Evo-3 LoRA Reflex Recording
    wind_storm = torch.zeros((B, 3, H, W))
    wind_storm[:, 0, :, :] = 62.0
    res_storm = bridge.dispatch_non_blocking(rain_nom, wind_storm, sigma_nom, water_nom, dist_nom)
    assert res_storm["damping_scalar"] == 1.35, "Gate 3 failed: 1.35x damping not engaged"
    assert res_storm["evolution_telemetry"]["lora_sample_recorded"] is True
    print("[GATE-3-PASS] Extreme storm 62.0m/s engaged 1.35x damping & logged Evo-3 LoRA reflex.")

    # Gate 4: Evo-1 Bounded Online Residual Calibration
    alpha_before = runner.evolution.params["rain_scatter_alpha"]
    res_evo = bridge.dispatch_non_blocking(
        rain_nom, wind_nom, sigma_nom, water_nom, dist_nom, observed_transmittance=0.12
    )
    alpha_after = res_evo["evolution_telemetry"]["calibrated_alpha"]
    assert res_evo["evolution_telemetry"]["parameter_updated"] is True
    assert alpha_after != alpha_before
    assert 0.0005 <= alpha_after <= 0.0100, "Gate 4 failed: alpha escaped ASIL-D bounds"
    assert os.path.exists(
        runner.evolution.lora_buffer_file
    ), "Gate 4 failed: LoRA JSONL buffer missing"
    print(
        f"[GATE-4-PASS] Evo-1 calibrated alpha ({alpha_before} -> {alpha_after}) & sealed LoRA buffer."
    )

    # Gate 5: 2-Pass ZDR 0.00MB Residual & WORM Audit Receipt Verification
    assert res_evo["zdr_verified"] is True
    assert res_evo["zdr_residual_mb"] == 0.0
    assert res_evo["worm_receipt"].startswith("WORM-ATMOS38-EVO-")
    print(f"[GATE-5-PASS] 2-Pass ZDR 0.00MB residual verified | Receipt={res_evo['worm_receipt']}")
    print("[ ALL 5 TASKS PASSED - PG-MOD-38 EVOLUTION EDITION SEALED & PRODUCTION READY ]")


if __name__ == "__main__":
    run_five_gates()
