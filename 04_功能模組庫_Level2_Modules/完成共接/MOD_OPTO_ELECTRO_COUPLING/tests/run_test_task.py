"""
PHANToM GRID - PG-MOD-37-OPTO-ELECTRO-COUPLING
Step 3 & 4: Closed-Loop Equivalence & Black-Box Scenario Verification
"""

import os
import sys
import torch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.engine.kernels.opto_electro_triton import (
    launch_opto_electro_kernel,
    pytorch_reference_coupling,
)
from src.engine.modules.runner import OptoElectroCouplingRunner


def build_synthetic_field(batch: int = 1, h: int = 64, w: int = 64):
    y = torch.linspace(0.663, 0.785, h).view(1, h, 1).expand(batch, h, w)
    x = torch.linspace(-1.0, 1.0, w).view(1, 1, w).expand(batch, h, w)
    ray_angles = y.clone()
    droplet_density = torch.full((batch, h, w), 2200.0, dtype=torch.float32)
    plasma_dist = torch.abs(x)
    return ray_angles, droplet_density, plasma_dist


def run_all_tasks():
    # Task 1: Kernel Equivalence Verification
    angles, drops, dist = build_synthetic_field(1, 32, 32)
    out_kernel = launch_opto_electro_kernel(angles, drops, dist, 0.35, 35.0, 1.0)
    out_ref = pytorch_reference_coupling(angles, drops, dist, 0.35, 35.0, 1.0)
    max_diff = float(torch.max(torch.abs(out_kernel - out_ref)).item())
    assert max_diff < 1e-5, f"Kernel equivalence failed: max_diff={max_diff}"
    print(f"[TASK 1 PASSED] Triton/PyTorch Equivalence Verified (max_diff={max_diff:.2e})")

    # Task 2: Scenario A - Golden Nominal Path (Lightning Piercing Rainbow)
    runner = OptoElectroCouplingRunner(device="cpu")
    res_a = runner.execute(angles, drops, dist, sun_elevation_rad=0.35, peak_current_ka=45.0)
    assert res_a["status"] == "PASS"
    assert res_a["damping_factor"] == 1.0
    assert res_a["zdr_residual_mb"] == 0.0
    assert res_a["worm_receipt"].startswith("WORM-OPTO37-0x")
    center_rgb = res_a["hdr_rgb"][0, 16, 16]
    assert center_rgb[2] >= center_rgb[0], "Expected short-wavelength blue/violet plasma-Mie dominance at arc core"
    print(f"[TASK 2 PASSED] Scenario A Golden Path Verified | Receipt={res_a['worm_receipt']}")

    # Task 3: Scenario B - Chaos Surge (150 kA Damping + 250 kA Hard Circuit Breaker)
    res_surge = runner.execute(angles, drops, dist, sun_elevation_rad=0.35, peak_current_ka=150.0)
    assert res_surge["damping_factor"] == 1.35, "Expected 1.35x damping engagement above 100 kA"

    tripped = False
    try:
        runner.execute(angles, drops, dist, sun_elevation_rad=0.35, peak_current_ka=250.0)
    except ValueError:
        tripped = True
    assert tripped and runner.telemetry.breaker_tripped, "ASIL-D circuit breaker failed to trip on 250 kA surge"
    print("[TASK 3 PASSED] Scenario B Chaos Surge (1.35x Damping & ASIL-D E-STOP) Verified")

    # Task 4: ZDR Zero-Residual Memory Audit
    assert len(runner._staging_buffers) == 0 and runner.telemetry.zdr_residual_mb == 0.0
    print("[TASK 4 PASSED] 2-Pass ZDR Physical Wipe (0.00 MB Residual) Verified")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_all_tasks()
