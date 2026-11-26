# -*- coding: utf-8 -*-
"""
PHANToM GRID - PG-MOD-40-ENV-CHASSIS-BUS
5-Gate Black-Box Arbitration & Closure Verification Suite
Compliance: Pure ASCII per Section 3.4.24.
"""

import os
import sys

import torch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.bridge.env_chassis_bus_router import EnvChassisDefenseBusRouter


def run_all_gates() -> None:
    router = EnvChassisDefenseBusRouter()

    # Gate 1: Reject Malformed / Missing Upstream Telemetry
    try:
        router.route_and_arbitrate({"optical_transmittance": torch.ones((1, 1, 4, 4))}, {})
        raise AssertionError("Gate 1 failed: malformed telemetry was not blocked")
    except ValueError:
        print("[GATE-1-PASS] Bus ingress rejected incomplete upstream telemetry.")

    # Gate 2: Route 01 Optical Degradation (T < 0.35 -> Radar Priority)
    atmos_fog = {
        "optical_transmittance": torch.full((1, 1, 4, 4), 0.18),
        "surface_friction_mu": torch.full((1, 1, 4, 4), 0.72),
        "max_wind_ms": 12.0,
    }
    terrain_dry = {
        "terrain_friction_mu": torch.full((1, 1, 4, 4), 0.75),
        "max_deflection_rad": 0.10,
    }
    res_r1 = router.route_and_arbitrate(atmos_fog, terrain_dry)
    assert "ROUTE-01-OPTICAL-DEGRADATION" in res_r1["active_routes"]
    assert res_r1["bus_commands"]["sensor_fusion_mode"] == "MIE_DECOUPLED_RADAR_PRIORITY"
    print("[GATE-2-PASS] Route 01 engaged MIE_DECOUPLED_RADAR_PRIORITY under dense fog/rain.")

    # Gate 3: Route 02 Hydroplaning & Mud Slip (Mu < 0.25 -> 85Nm Clamp & 1.35x Damping)
    terrain_mud = {
        "terrain_friction_mu": torch.full((1, 1, 4, 4), 0.19),
        "max_deflection_rad": 0.15,
    }
    res_r2 = router.route_and_arbitrate(atmos_fog, terrain_mud)
    assert "ROUTE-02-HYDROPLANING-AND-MUD-SLIP" in res_r2["active_routes"]
    assert res_r2["bus_commands"]["foc_torque_limit_nm"] == 85.0
    assert res_r2["bus_commands"]["chassis_damping_scalar"] == 1.35
    print("[GATE-3-PASS] Route 02 clamped FOC torque to 85Nm and engaged 1.35x damping.")

    # Gate 4: Route 03 Extreme Crosswind / Canopy Hazard (>55 m/s -> Lock PPM Vault)
    atmos_storm = {
        "optical_transmittance": torch.full((1, 1, 4, 4), 0.22),
        "surface_friction_mu": torch.full((1, 1, 4, 4), 0.21),
        "max_wind_ms": 61.5,
    }
    res_r3 = router.route_and_arbitrate(atmos_storm, terrain_mud)
    assert "ROUTE-03-EXTREME-CROSSWIND-SHEAR" in res_r3["active_routes"]
    assert res_r3["bus_commands"]["lock_ppm_vault_checkpoint"] is True
    print("[GATE-4-PASS] Route 03 locked PPM Vault checkpoint under 61.5m/s crosswind shear.")

    # Gate 5: 2-Pass ZDR 0.00MB Residual & WORM Audit Receipt Verification
    assert res_r3["zdr_verified"] is True
    assert res_r3["zdr_residual_mb"] == 0.0
    assert res_r3["worm_receipt"].startswith("WORM-ENVBUS40-")
    print(
        f"[GATE-5-PASS] 2-Pass ZDR 0.00MB verified | Latency={res_r3['arbitration_latency_us']}us | {res_r3['worm_receipt']}"
    )
    print("[ ALL 5 TASKS PASSED - PG-MOD-40 ENV-CHASSIS BUS SEALED & PRODUCTION READY ]")


if __name__ == "__main__":
    run_all_gates()
