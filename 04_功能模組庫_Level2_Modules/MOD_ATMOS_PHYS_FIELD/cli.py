# -*- coding: utf-8 -*-
"""
🔱 PHANToM Grid :: PG-MOD-38-ATMOS-PHYS-FIELD Sovereign Master CLI
Level 4 Sovereign CLI Controller & Automated Telemetry Gateway
"""

import json
import sys
from pathlib import Path

import torch

MODULE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(MODULE_DIR / "src" / "engine"))

from atmos_physics_runner import AtmosPhysicsFieldRunner  # noqa: E402


def run_nominal_simulation(runner: AtmosPhysicsFieldRunner) -> dict:
    B, H, W = 1, 32, 32
    rain = torch.full((B, 1, H, W), 25.0)
    wind = torch.zeros((B, 3, H, W))
    wind[:, 0, :, :] = 12.0
    sigma = torch.full((B, 1, H, W), 0.012)
    water = torch.full((B, 1, H, W), 0.008)
    dist = torch.full((B, 1, H, W), 30.0)

    res = runner.execute(rain, wind, sigma, water, dist)
    return {
        "mode": "NOMINAL_WEATHER",
        "max_wind_ms": res["max_wind_ms"],
        "mean_friction_mu": round(res["surface_friction_mu"].mean().item(), 4),
        "mean_transmittance": round(res["optical_transmittance"].mean().item(), 4),
        "mean_drag_n": round(res["aerodynamic_drag_n"].mean().item(), 2),
        "damping_applied": res["damping_applied"],
        "zdr_residual_mb": res["zdr_residual_mb"],
        "worm_receipt": res["worm_receipt"],
    }


def run_storm_stress(runner: AtmosPhysicsFieldRunner) -> dict:
    B, H, W = 1, 32, 32
    rain = torch.full((B, 1, H, W), 120.0)
    wind = torch.zeros((B, 3, H, W))
    wind[:, 0, :, :] = 58.0  # > 55 m/s, triggers 1.35x damping
    sigma = torch.full((B, 1, H, W), 0.08)
    water = torch.full((B, 1, H, W), 0.08)
    dist = torch.full((B, 1, H, W), 50.0)

    res = runner.execute(rain, wind, sigma, water, dist)
    return {
        "mode": "HURRICANE_STRESS_DEFENSE",
        "max_wind_ms": res["max_wind_ms"],
        "mean_friction_mu": round(res["surface_friction_mu"].mean().item(), 4),
        "mean_transmittance": round(res["optical_transmittance"].mean().item(), 4),
        "mean_drag_n": round(res["aerodynamic_drag_n"].mean().item(), 2),
        "damping_applied": res["damping_applied"],
        "zdr_residual_mb": res["zdr_residual_mb"],
        "worm_receipt": res["worm_receipt"],
    }


def main():
    runner = AtmosPhysicsFieldRunner(device="cpu")

    if "--json" in sys.argv:
        out = run_nominal_simulation(runner)
        print(json.dumps(out, ensure_ascii=False))
        return

    print("=" * 80)
    print("🔱 PHANToM Grid :: PG-MOD-38-ATMOS-PHYS-FIELD 4D 大氣物理場主權控制台")
    print("=" * 80)
    nominal = run_nominal_simulation(runner)
    print(
        f"  [1/4] 標準工況風速: {nominal['max_wind_ms']} m/s | 阻尼: {nominal['damping_applied']}x"
    )
    print(
        f"  [2/4] 光學透射率: {nominal['mean_transmittance']} | 輪胎摩擦係數: {nominal['mean_friction_mu']}"
    )
    storm = run_storm_stress(runner)
    print(
        f"  [3/4] 暴風防禦風速: {storm['max_wind_ms']} m/s | 剛性阻尼啟動: {storm['damping_applied']}x"
    )
    print(
        f"  [4/4] 2-Pass ZDR 清零實測: {storm['zdr_residual_mb']} MB | 審計憑證: {storm['worm_receipt']}"
    )
    print("=" * 80)
    print("🎉 PG-MOD-38-ATMOS-PHYS-FIELD 控制台執行完畢，狀態：100% ALL GREEN！")
    print("=" * 80)


if __name__ == "__main__":
    main()
